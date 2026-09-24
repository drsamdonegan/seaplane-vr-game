# The continuation prompt

**New island continuation — 2026-09-13:** For the requested second island, use
[NEW-ISLAND-PROMPT.md](NEW-ISLAND-PROMPT.md) and the `NEW-ISLAND` queue at the top of
[GAME-STATE.md](GAME-STATE.md). That prompt preserves the one-minute flight, reference
direction, floating barrel jetty and accepted home island. The older whole-game prompt below
is historical context, not the next action for the new-island feature.

Revised 2026-09-05. This is the exact prompt from GAME-RUNBOOK.md §0.
The runbook owns commands/order; GAME-STATE owns live progress. Old stills queues are backlogs.

Build the PSVR2 seaplane game described in docs/goals/GAME-PLAN.md, following
docs/goals/GAME-RUNBOOK.md step by step, until every required L3 gate, G-JOURNEY and
G-VISUAL passes in the current package and I have approved the PSVR2 journey and visuals. Work docs/goals/GAME-STATE.md item by item, pass by pass. Don't
stop between items.

Before touching anything, read in this order: CLAUDE.md (this repo AND
../seaplane-vr-game/CLAUDE.md), docs/TRAPS.md (the bold rules, then the last ~20 entries),
docs/goals/GAME-PLAN.md, docs/goals/GAME-RUNBOOK.md, docs/goals/GAME-STATE.md. The audits in
docs/goals/audits/ already measured both repos; do not re-derive them. For any element you
touch, read its docs/look/ file; for any runtime system, read its section of
../seaplane-vr-game/docs/PSVR2_UNREAL_IMPLEMENTATION_PLAN.md — that is the spec, the runbook is
the order.

Claim the ACTIVE line in GAME-STATE.md first (one agent per working tree). Then execute the
runbook's current pass, step by step: one change per cycle, verified by consequence (pixels, a
test result, a profile number) never by a readback; at most three cycles per step, then PARK
with the numbers and take the next; null test after two failed theories; if a number won't
move, measure the gate against the references; update GAME-STATE.md after EVERY step; commit
per step with its gate; every tunable through config; deterministic only; keep the
best-known-good and revert rather than chase. Blocked on me? Write it in BLOCKED with your
recommendation and take the next step — never wait.

At the end of each pass: run scripts\game\run_gates.ps1, tag pass-N in both repos, deliver
the three captures, the packaged build path, the perf numbers and the headset checklist. Stop
only when the mandatory journey, visual, runtime, device and reproducibility gates pass.
The seven photos are style/rough-shape references; choose island scale for quality and playability.
Parking permits another work pass; it never passes a required product outcome.
