# Setting up the claude.ai Project

## What goes where

1. Go to **claude.ai → Projects → Create Project**. Name it `VAJRA-QUANTUM`.
2. Open **Set project instructions** (sometimes "Custom instructions") and paste
   the entire contents of **`PROJECT_INSTRUCTIONS.md`**. It is 5.2 KB and fits
   the field.
3. Add to **Project knowledge**:
   - `01-verified-results.md`
   - `02-method-and-roles.md`

That is the whole setup. Two knowledge files on purpose — project knowledge is
retrieved, and many small files fragment retrieval worse than two dense ones.

## The thing to understand about this port

**claude.ai Projects have no subagents.** The `.claude/agents/` roster in the
repo works by dispatch: Claude Code spawns a separate `physics-auditor` process
with its own context and tool restrictions, and the coordinator routes to it.

None of that machinery exists in a claude.ai Project. There is one assistant
with one context.

So the coordinator is not copied across — it is **restructured**. The dispatch
logic becomes a routing protocol in the instructions, and the specialist briefs
become reference knowledge. The assistant announces which role it is in rather
than handing off to a separate process.

What this costs you honestly:

- **Veto is weaker.** In the repo, `physics-auditor` is a genuinely separate
  context that cannot see the pressure to please. In a Project it is the same
  assistant self-checking, which is softer. Compensate by asking for the audit
  as its own turn: "now audit that as physics-auditor" rather than expecting it
  to happen silently inside a build turn.
- **No test execution.** A Project cannot run `pytest` or the demo. It therefore
  cannot satisfy the verification gate on its own — it can design the
  measurement, but the numbers have to come from a Claude Code session or your
  own machine. The instructions tell it to say which parts are measured and
  which are not, instead of quietly asserting.
- **Knowledge files go stale.** `01-verified-results.md` was generated on
  2026-12-09 from a live run at 210 tests. Numbers quoted from it are from a
  past session. Regenerate when the code changes materially.

## Keeping the two in sync

The repo is the source of truth. `python -m vajra.demo` recomputes every
headline number live; if the knowledge file and the demo disagree, the demo is
right.

To refresh: run the demo, update `01-verified-results.md`, re-upload. Worth
doing whenever a headline number moves — which already happened once, when the
−6 dB coding gain went from 4.4× to 10.6× after an MFSK detector fix.

## Which tool for which job

- **This Project** — design, reasoning, physics arguments, provenance
  questions, planning a module, deciding whether a claim is admissible, writing
  up results you bring it.
- **Claude Code on the repo** — anything that must produce a number. Building,
  testing, measuring, committing. The agent roster and the real verification
  gate live there.

Use the Project to decide what to measure. Use Claude Code to measure it.
