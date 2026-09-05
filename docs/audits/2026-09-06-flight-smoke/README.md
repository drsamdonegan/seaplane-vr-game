# Pass 2 flight smoke correction — 6 September 2026

**The isolated `SeaplaneVR.Flight.Smoke` test passes in cycle 2.** This is a flat-water
physics smoke result, not a populated-island flight, controlled landing, packaged
journey, PSVR2 or visual-quality acceptance.

Unreal MCP inspected `L_FlightTest`, started PIE, and read the actual extra
`DefaultPawn_0.CollisionComponent0`: a 35 cm sphere at the origin, using the Pawn
QueryAndPhysics profile. The test spawned its aircraft at (0, 0, 100) cm in this
nominally empty fixture. The sphere is consistent with the old aircraft resting
around 1.05 m and failing to move. The old test also drove controls with component
tick time while its deadlines used wall time; neither was tied to completed Chaos
time in the uncapped client.

The test now loads the existing `SeaplaneFlightChaosJourneyGameMode`, checks actual
Chaos simulation shapes before spawning, and drives its **unchanged four control
keys** from completed physics time. It rejects stale or invalid observations and
body resets, retains the 40 m/s + 100 m / 60 s and return / 170 s limits, requires
simultaneous speed and altitude plus wet contact on return, and detaches the managed
body before destruction. Production physics coefficients and production maps were
not changed by this correction.

| Cycle | Native result | Consequence |
|---|---|---|
| 1 | FAIL before aircraft spawn | An initial guard rejected the noncolliding spectator pawn. Retained source and failure show this was a fixture-check defect. |
| 2 | PASS, zero test errors/warnings | Actual-shape inspection permits the spectator and rejects simulation colliders. Max speed 86.3 m/s, max altitude 454.5 m; pitch range -79.9 to 69.4 degrees. |

The large pitch excursion and rapid descent in the CSV are **not** evidence of a
comfortable or controlled landing. The stricter circuit/stable-landing campaign
and actual lagoon journey remain required. The final wet-contact assertion passes;
the half-second CSV sampling ends just before that final observation.

Both sources, native logs/reports, build input snapshots and compiled provenance
are retained in `cycle-1/` and `cycle-2/`. Cycle 2 compiled successfully using the
appropriate SeaplaneVREditor Development target. The PASS is scoped to this exact
client test; no full-suite or current-package acceptance is inferred.
