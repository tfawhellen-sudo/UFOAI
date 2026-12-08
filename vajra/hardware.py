"""Host-side control of the AD9833 firmware over USB serial.

Mirrors the line protocol in firmware/ad9833_vajra/ad9833_vajra.ino. pyserial
is an optional dependency: `MockGenerator` implements the identical interface
with no hardware, so the whole stack is testable and the test suite never
needs a board plugged in.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Protocol

#: Matches MCLK / 2^28 for the usual 25 MHz module crystal.
AD9833_MCLK_HZ = 25_000_000.0
AD9833_ACCUMULATOR_BITS = 28
AD9833_RESOLUTION_HZ = AD9833_MCLK_HZ / float(1 << AD9833_ACCUMULATOR_BITS)
AD9833_F_MAX_HZ = AD9833_MCLK_HZ / 2.0

WAVEFORMS = {"sine": 0, "triangle": 1, "square": 2, "square_half": 3}


class GeneratorTransport(Protocol):
    """Anything that can carry a command line to the device."""

    def send(self, line: str) -> str: ...
    def close(self) -> None: ...


def frequency_word(hz: float, mclk: float = AD9833_MCLK_HZ) -> int:
    """The 28-bit tuning word the AD9833 actually loads.

    FREQREG = round(f_out * 2^28 / f_MCLK). Identical arithmetic to the
    firmware, so the two can be cross-checked.
    """
    w = int(round(hz * float(1 << AD9833_ACCUMULATOR_BITS) / mclk))
    return max(0, min(w, (1 << AD9833_ACCUMULATOR_BITS) - 1))


def achievable_frequency(hz: float, mclk: float = AD9833_MCLK_HZ) -> float:
    """What the device will really output when asked for `hz`."""
    return frequency_word(hz, mclk) * mclk / float(1 << AD9833_ACCUMULATOR_BITS)


def quantisation_error(hz: float, mclk: float = AD9833_MCLK_HZ) -> float:
    """Signed error between request and achievable output, in Hz."""
    return achievable_frequency(hz, mclk) - hz


@dataclass
class MockGenerator:
    """In-memory stand-in for the hardware. Records every command sent.

    Used by the test suite and useful for developing the UI with no board
    attached. State transitions mirror the firmware's.
    """

    frequency: float = 1000.0
    waveform: str = "sine"
    output_on: bool = True
    sweeping: bool = False
    gating: bool = False
    log: list[str] = field(default_factory=list)

    def send(self, line: str) -> str:
        self.log.append(line)
        cmd = line[:1].upper()
        arg = line[1:].strip()
        if cmd == "F":
            v = float(arg)
            if not (0.0 <= v <= AD9833_F_MAX_HZ):
                return "ERR range"
            self.frequency = achievable_frequency(v)
            self.sweeping = False
        elif cmd == "W":
            idx = int(arg)
            if idx not in WAVEFORMS.values():
                return "ERR waveform"
            self.waveform = next(k for k, v in WAVEFORMS.items() if v == idx)
        elif cmd == "O":
            self.output_on = arg == "1"
        elif cmd == "S":
            parts = arg.split()
            if len(parts) != 4:
                return "ERR sweep args"
            self.sweeping = True
        elif cmd == "X":
            self.sweeping = False
        elif cmd == "G":
            if len(arg.split()) != 2:
                return "ERR gate args"
            self.gating = True
        elif cmd == "N":
            self.gating = False
        elif cmd == "?":
            return (
                f"F={self.frequency:.4f} W={WAVEFORMS[self.waveform]} "
                f"O={int(self.output_on)} SWEEP={int(self.sweeping)} "
                f"GATE={int(self.gating)} RES={AD9833_RESOLUTION_HZ:.6f}"
            )
        else:
            return "ERR unknown cmd"
        return "OK"

    def close(self) -> None:
        pass


class SerialGenerator:
    """Real transport over pyserial."""

    def __init__(self, port: str, baud: int = 115_200, timeout: float = 1.0) -> None:
        try:
            import serial  # type: ignore
        except ImportError as exc:
            raise ImportError(
                "pyserial is required for hardware control: pip install pyserial. "
                "Use MockGenerator to develop without a board."
            ) from exc
        self._ser = serial.Serial(port, baud, timeout=timeout)
        time.sleep(2.0)  # board resets on port open
        self._ser.reset_input_buffer()

    def send(self, line: str) -> str:
        self._ser.write((line + "\n").encode())
        return self._ser.readline().decode(errors="replace").strip()

    def close(self) -> None:
        self._ser.close()


class FunctionGenerator:
    """High-level instrument interface over any transport."""

    def __init__(self, transport: GeneratorTransport) -> None:
        self.t = transport

    # -- basics ----------------------------------------------------------
    def set_frequency(self, hz: float) -> str:
        if not 0.0 <= hz <= AD9833_F_MAX_HZ:
            raise ValueError(
                f"{hz} Hz is outside the AD9833 range 0..{AD9833_F_MAX_HZ:g} Hz "
                f"(MCLK/2 Nyquist limit)"
            )
        return self.t.send(f"F{hz:.4f}")

    def set_waveform(self, name: str) -> str:
        if name not in WAVEFORMS:
            raise ValueError(f"waveform must be one of {sorted(WAVEFORMS)}")
        return self.t.send(f"W{WAVEFORMS[name]}")

    def output(self, on: bool) -> str:
        return self.t.send(f"O{1 if on else 0}")

    def state(self) -> str:
        return self.t.send("?")

    # -- sweeps and gating ----------------------------------------------
    def sweep(self, lo: float, hi: float, ms: int, logarithmic: bool = True) -> str:
        if not 0 < lo < hi <= AD9833_F_MAX_HZ:
            raise ValueError("require 0 < lo < hi <= MCLK/2")
        if ms <= 0:
            raise ValueError("sweep duration must be positive")
        return self.t.send(f"S{lo:.4f} {hi:.4f} {int(ms)} {1 if logarithmic else 0}")

    def stop_sweep(self) -> str:
        return self.t.send("X")

    def gate(self, hz: float, duty: float = 0.5) -> str:
        """Gate the carrier at a low rate -- the Rife-style 'pulsing cycle'.

        Purely a gate. No claim attaches to any particular rate.
        """
        if not 0 < hz < 10_000:
            raise ValueError("gate rate must be in (0, 10000) Hz")
        if not 0.0 < duty < 1.0:
            raise ValueError("duty must be strictly between 0 and 1")
        return self.t.send(f"G{hz:.4f} {duty:.4f}")

    def gate_off(self) -> str:
        return self.t.send("N")

    def close(self) -> None:
        self.t.close()

    # -- convenience -----------------------------------------------------
    def play_sequence(
        self, frequencies, dwell_s: float = 1.0, *, sleep=time.sleep
    ) -> list[float]:
        """Step through a frequency list, dwelling on each.

        Returns the achievable frequencies actually produced, which will
        differ from the requested values by up to half the 0.0931 Hz
        resolution. `sleep` is injectable so tests run instantly.
        """
        out = []
        for f in frequencies:
            self.set_frequency(float(f))
            out.append(achievable_frequency(float(f)))
            sleep(dwell_s)
        return out


def connect(port: str | None = None) -> FunctionGenerator:
    """Open a real board, or a mock if `port` is None."""
    return FunctionGenerator(MockGenerator() if port is None else SerialGenerator(port))
