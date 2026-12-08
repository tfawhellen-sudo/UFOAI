/*
 * VAJRA-QUANTUM  --  AD9833 DDS function generator firmware
 * -----------------------------------------------------------------------
 * Target : Arduino UNO R4 WiFi / UNO R3 / Nano / ESP32 (see PINS below)
 * Device : Analog Devices AD9833 programmable waveform generator
 *
 * Register map and timing per AD9833 datasheet Rev. E.
 *
 *   Frequency word:  FREQREG = f_out * 2^28 / f_MCLK
 *   With the usual 25 MHz module crystal:
 *     resolution = 25e6 / 2^28 = 0.0931 Hz
 *     usable range = 0.0931 Hz .. ~12.5 MHz (MCLK/2 Nyquist limit)
 *
 * SPI: mode 2 (CPOL=1, CPHA=0), MSB first. The AD9833 latches on the
 * FALLING edge of SCLK, which is why mode 2 and not mode 0. Getting this
 * wrong is the single most common reason a module appears dead.
 *
 * SAFETY
 *   Output is roughly 0.6 Vpp into high impedance -- harmless on the bench.
 *   Anything downstream of this (amplifier, electrodes, plasma driver, coil)
 *   is where the real hazards start. Read hardware/SAFETY.md before
 *   connecting this to an amplifier, and never to a person.
 *
 *   This is a laboratory signal source. It is not a medical device.
 *
 * SPDX-License-Identifier: MIT
 */

#include <SPI.h>

// ----------------------------------------------------------------- pins
#define PIN_FSYNC      10   // AD9833 FSYNC / CS  (any digital pin)
#define PIN_ENC_A       2   // rotary encoder A  (interrupt-capable)
#define PIN_ENC_B       3   // rotary encoder B  (interrupt-capable)
#define PIN_ENC_SW      4   // rotary encoder push switch
// SPI: SCK = 13, MOSI = 11 on UNO.  SDATA on the module goes to MOSI.

// --------------------------------------------------------------- config
static const float    MCLK_HZ      = 25000000.0f;  // module crystal
static const uint32_t TWO_POW_28   = 268435456UL;
static const float    F_MIN_HZ     = 0.1f;
static const float    F_MAX_HZ     = 12500000.0f;  // MCLK/2

// ------------------------------------------------ AD9833 register bits
#define REG_FREQ0      0x4000
#define REG_FREQ1      0x8000
#define REG_PHASE0     0xC000
#define REG_PHASE1     0xE000

#define CTRL_B28       (1 << 13)
#define CTRL_HLB       (1 << 12)
#define CTRL_FSELECT   (1 << 11)
#define CTRL_PSELECT   (1 << 10)
#define CTRL_RESET     (1 <<  8)
#define CTRL_SLEEP1    (1 <<  7)
#define CTRL_SLEEP12   (1 <<  6)
#define CTRL_OPBITEN   (1 <<  5)
#define CTRL_DIV2      (1 <<  3)
#define CTRL_MODE      (1 <<  1)

enum Waveform : uint8_t {
  WAVE_SINE     = 0,
  WAVE_TRIANGLE = 1,
  WAVE_SQUARE   = 2,   // square at f_out      (OPBITEN | DIV2)
  WAVE_SQUARE_2 = 3    // square at f_out / 2  (OPBITEN)
};

// ----------------------------------------------------------- live state
static float     g_frequency = 1000.0f;
static Waveform  g_waveform  = WAVE_SINE;
static bool      g_output_on = true;
static uint8_t   g_step_decade = 2;        // 10^2 = 100 Hz per encoder click

// sweep state
static bool      g_sweeping   = false;
static float     g_sweep_lo   = 100.0f;
static float     g_sweep_hi   = 10000.0f;
static uint32_t  g_sweep_ms   = 5000;
static uint32_t  g_sweep_t0   = 0;
static bool      g_sweep_log  = true;

// gate (the "pulsing cycle": gates the carrier on and off at a low rate)
static bool      g_gate_on    = false;
static float     g_gate_hz    = 14.0f;
static float     g_gate_duty  = 0.5f;

// encoder
static volatile int32_t g_enc_count = 0;
static volatile uint8_t g_enc_prev  = 0;

// ----------------------------------------------------------- SPI helper
static void ad9833_write(uint16_t value) {
  SPI.beginTransaction(SPISettings(8000000, MSBFIRST, SPI_MODE2));
  digitalWrite(PIN_FSYNC, LOW);
  SPI.transfer16(value);
  digitalWrite(PIN_FSYNC, HIGH);
  SPI.endTransaction();
}

static uint16_t waveform_control_bits(Waveform w) {
  switch (w) {
    case WAVE_TRIANGLE: return CTRL_MODE;
    case WAVE_SQUARE:   return CTRL_OPBITEN | CTRL_DIV2;
    case WAVE_SQUARE_2: return CTRL_OPBITEN;
    case WAVE_SINE:
    default:            return 0;
  }
}

/* Load the 28-bit frequency word as two 14-bit halves, LSB first.
 * B28 must be set in the control word first so the part expects a pair. */
static void ad9833_set_frequency(float hz) {
  if (hz < 0.0f) hz = 0.0f;
  if (hz > F_MAX_HZ) hz = F_MAX_HZ;

  uint32_t word = (uint32_t)((hz * (float)TWO_POW_28) / MCLK_HZ + 0.5f);
  uint16_t lsb = (uint16_t)( word        & 0x3FFF);
  uint16_t msb = (uint16_t)((word >> 14) & 0x3FFF);

  ad9833_write(CTRL_B28 | waveform_control_bits(g_waveform));
  ad9833_write(REG_FREQ0 | lsb);
  ad9833_write(REG_FREQ0 | msb);
}

static void ad9833_apply(void) {
  if (!g_output_on) {
    // DAC and internal clock both powered down: output parks at midscale.
    ad9833_write(CTRL_SLEEP1 | CTRL_SLEEP12);
    return;
  }
  ad9833_set_frequency(g_frequency);
  ad9833_write(CTRL_B28 | waveform_control_bits(g_waveform));
}

static void ad9833_reset(void) {
  ad9833_write(CTRL_RESET);
  delay(10);
  ad9833_write(REG_PHASE0 | 0x0000);
  ad9833_apply();
}

// ------------------------------------------------------------- encoder
/* Quadrature decode in the ISR. Both channels interrupt, and the 2-bit
 * state pair indexes a transition table -- immune to the double-counting
 * you get from naive edge counting on a mechanical encoder. */
static void encoder_isr(void) {
  static const int8_t table[16] = {
     0, -1,  1,  0,
     1,  0,  0, -1,
    -1,  0,  0,  1,
     0,  1, -1,  0
  };
  uint8_t curr = (uint8_t)((digitalRead(PIN_ENC_A) << 1) | digitalRead(PIN_ENC_B));
  g_enc_count += table[(g_enc_prev << 2) | curr];
  g_enc_prev = curr;
}

static float decade_step(void) {
  float s = 1.0f;
  for (uint8_t i = 0; i < g_step_decade; i++) s *= 10.0f;
  return s;
}

// ------------------------------------------------------- serial command
/* Line protocol, newline terminated. Deliberately plain text so it drives
 * cleanly from the host-side Python in vajra/hardware.py.
 *
 *   F <hz>              set frequency
 *   W <0..3>            waveform: 0 sine 1 tri 2 square 3 square/2
 *   O <0|1>             output off / on
 *   S <lo> <hi> <ms> <0|1>   sweep lo..hi over ms, 1 = logarithmic
 *   X                   stop sweep
 *   G <hz> <duty>       gate carrier at hz with duty 0..1
 *   N                   gate off
 *   D <0..6>            encoder step decade
 *   ?                   report state
 */
static void handle_line(char *line) {
  switch (line[0]) {
    case 'F': case 'f': {
      float v = atof(line + 1);
      if (v >= F_MIN_HZ && v <= F_MAX_HZ) { g_frequency = v; g_sweeping = false; ad9833_apply(); }
      else Serial.println(F("ERR range"));
      break;
    }
    case 'W': case 'w': {
      int v = atoi(line + 1);
      if (v >= 0 && v <= 3) { g_waveform = (Waveform)v; ad9833_apply(); }
      else Serial.println(F("ERR waveform"));
      break;
    }
    case 'O': case 'o':
      g_output_on = atoi(line + 1) != 0;
      ad9833_apply();
      break;
    case 'S': case 's': {
      float lo, hi; long ms; int lg;
      if (sscanf(line + 1, "%f %f %ld %d", &lo, &hi, &ms, &lg) == 4 &&
          lo >= F_MIN_HZ && hi <= F_MAX_HZ && lo < hi && ms > 0) {
        g_sweep_lo = lo; g_sweep_hi = hi; g_sweep_ms = (uint32_t)ms;
        g_sweep_log = lg != 0; g_sweep_t0 = millis(); g_sweeping = true;
      } else Serial.println(F("ERR sweep args"));
      break;
    }
    case 'X': case 'x':
      g_sweeping = false; ad9833_apply();
      break;
    case 'G': case 'g': {
      float hz, duty;
      if (sscanf(line + 1, "%f %f", &hz, &duty) == 2 &&
          hz > 0.0f && hz < 10000.0f && duty > 0.0f && duty < 1.0f) {
        g_gate_hz = hz; g_gate_duty = duty; g_gate_on = true;
      } else Serial.println(F("ERR gate args"));
      break;
    }
    case 'N': case 'n':
      g_gate_on = false; g_output_on = true; ad9833_apply();
      break;
    case 'D': case 'd': {
      int v = atoi(line + 1);
      if (v >= 0 && v <= 6) g_step_decade = (uint8_t)v;
      break;
    }
    case '?': {
      Serial.print(F("F=")); Serial.print(g_frequency, 4);
      Serial.print(F(" W=")); Serial.print((int)g_waveform);
      Serial.print(F(" O=")); Serial.print(g_output_on ? 1 : 0);
      Serial.print(F(" SWEEP=")); Serial.print(g_sweeping ? 1 : 0);
      Serial.print(F(" GATE=")); Serial.print(g_gate_on ? 1 : 0);
      Serial.print(F(" RES=")); Serial.print(MCLK_HZ / (float)TWO_POW_28, 6);
      Serial.println();
      break;
    }
    default:
      Serial.println(F("ERR unknown cmd"));
  }
}

// ------------------------------------------------------------ lifecycle
void setup() {
  Serial.begin(115200);

  pinMode(PIN_FSYNC, OUTPUT);
  digitalWrite(PIN_FSYNC, HIGH);
  pinMode(PIN_ENC_A, INPUT_PULLUP);
  pinMode(PIN_ENC_B, INPUT_PULLUP);
  pinMode(PIN_ENC_SW, INPUT_PULLUP);

  SPI.begin();
  delay(50);
  ad9833_reset();

  g_enc_prev = (uint8_t)((digitalRead(PIN_ENC_A) << 1) | digitalRead(PIN_ENC_B));
  attachInterrupt(digitalPinToInterrupt(PIN_ENC_A), encoder_isr, CHANGE);
  attachInterrupt(digitalPinToInterrupt(PIN_ENC_B), encoder_isr, CHANGE);

  Serial.println(F("VAJRA AD9833 ready. '?' for state. NOT A MEDICAL DEVICE."));
}

void loop() {
  // ---- serial ----
  static char buf[64];
  static uint8_t len = 0;
  while (Serial.available()) {
    char c = (char)Serial.read();
    if (c == '\n' || c == '\r') {
      if (len) { buf[len] = '\0'; handle_line(buf); len = 0; }
    } else if (len < sizeof(buf) - 1) {
      buf[len++] = c;
    }
  }

  // ---- encoder ----
  static int32_t last_enc = 0;
  int32_t enc;
  noInterrupts();
  enc = g_enc_count;
  interrupts();
  if (enc != last_enc) {
    int32_t detents = (enc - last_enc) / 4;      // 4 counts per mechanical detent
    if (detents != 0) {
      last_enc += detents * 4;
      float f = g_frequency + (float)detents * decade_step();
      if (f < F_MIN_HZ) f = F_MIN_HZ;
      if (f > F_MAX_HZ) f = F_MAX_HZ;
      g_frequency = f;
      g_sweeping = false;
      ad9833_apply();
    }
  }

  // ---- encoder button cycles the step decade ----
  static uint32_t last_press = 0;
  if (digitalRead(PIN_ENC_SW) == LOW && millis() - last_press > 250) {
    last_press = millis();
    g_step_decade = (uint8_t)((g_step_decade + 1) % 7);
  }

  // ---- sweep ----
  if (g_sweeping) {
    uint32_t el = millis() - g_sweep_t0;
    if (el >= g_sweep_ms) { g_sweep_t0 = millis(); el = 0; }
    float t = (float)el / (float)g_sweep_ms;
    float f = g_sweep_log
            ? g_sweep_lo * pow(g_sweep_hi / g_sweep_lo, t)
            : g_sweep_lo + (g_sweep_hi - g_sweep_lo) * t;
    g_frequency = f;
    ad9833_set_frequency(f);
  }

  // ---- low-frequency gate ----
  if (g_gate_on) {
    float period_ms = 1000.0f / g_gate_hz;
    float ph = fmod((float)millis(), period_ms) / period_ms;
    bool want = ph < g_gate_duty;
    if (want != g_output_on) { g_output_on = want; ad9833_apply(); }
  }
}
