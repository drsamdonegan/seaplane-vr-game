# Pass 2 work checkpoint — 6 September 2026

The project remains a development prototype. A current Unreal package contains
boarding, trim, teleport and manual recovery, but the complete PSVR2 flight journey
and the reference visual target are still unfinished. Unreal is the only runtime;
Blender is the asset tool. Reference images guide style and broad shape, with flexible
island scale.

The corrected full audit contains **47 PASS / 13 FAIL / 69 SKIP across 129 gates**.
All **27 editor/common tests and three legacy client tests pass**, with zero native
test warnings, complete source bindings and unchanged inputs. Five additional
current client campaigns remain separately required and unverified by the aggregate.
Thirty passing tests cannot establish all 35 identities or product acceptance.

The [complete report](full-suite/cycle-2/gates/pass2-full-20260906-c2/latest.json)
and [native producer archive](full-suite/cycle-2/manifest.json) preserve every row.
The run took 3 minutes 35 seconds, from 01:42:22 to 01:45:58 UTC, with an incremental
editor build and current provenance `aab4ca0a`. The wrapper exit was 3; the report,
rather than that exit code, determines each gate's status.

## Audit correction and remaining failures

Cycle 1 produced 19 PASS / 41 FAIL / 69 SKIP. Its native tests passed, but the editor
launcher omitted `SeaplaneRecoveryTest.cpp` from its explicit source-hash list. The
aggregate correctly rejected that incomplete evidence. Its [146-file archive](full-suite/cycle-1/manifest.json)
was retained before adding the missing row. The host control now compares every
launcher source path with the canonical inventory and rejects that omission;
23/23 controls pass. Cycle 2 repeated the suite with unchanged runtime and assets.

| Remaining gate | Meaning |
|---|---|
| LOOK.capture / LOOK.manifest | Graded capture pipeline refuses missing fresh production-map proof excluding `gen:perf`; no accepted current graded captures. The static MCP review below has a different scope. |
| PERF.run | No validated independent-aircraft production route and native workload proof; no current flight performance denominator. |
| VR.pair | Older emulated-stereo module/map/config bindings are stale; no current headset proof. |
| LOOP.packaged / BUILD.provenance | Legacy aggregate package/source receipts are stale. The separately verified recovery package below does not prove their broader loop contracts. |
| WORLD.build / WATER.mpc / AIRCRAFT.import | Old build/import/material receipts do not bind current assets. |
| LEVEL.audit / SURFACE.audit / FOLIAGE.audit | Legacy map/material/content inventory is stale. Its 8,086 instances are not the current 18,367-instance production placement. |
| TEST.journey_coverage | Bounded current-evidence adapter for five separate campaigns is still pending. No campaign was automatically retried. |

`G-JOURNEY` and `G-VISUAL` remain unverified in the runner. Manual visual review
below is **FAIL**. Older image-similarity diagnostics remain historical; no threshold
was changed to make this report pass.

Flight.Smoke now passes at 86.3 m/s maximum speed and 454.5 m maximum altitude,
with pitch spanning -79.9 to +69.4 degrees. This proves its limited climb/water-return
test, not a controlled flight envelope, realistic landing or populated lagoon journey.

## Seven-view visual review

[Native capture manifest](views/manifest.json): Unreal MCP, sole editor PID39616,
D3D11/SM5, saved production map `4549fc4516e0c5a985c608350e5bc3bce9c311fdcc060fd123c3ebabd33c7d9c`.
All seven images were opened and inspected. The scene stayed clean with 288 actors;
all 1,050 Content packages remained byte-identical. Camera and Game View were restored,
and the editor exited. No assets were authored or saved during this audit.

| Style row | Status | Observed defect / target gap |
|---|---|---|
| Landform and composition | FAIL | Enclosed lagoon and exit are readable, but broad bare terraces and a square ocean boundary dominate the exterior. Needs convincing continuous island/sea composition; exact reference dimensions are not required. |
| Rock and shore materials | FAIL | Repeated horizontal cliff bands, blank sand, abrupt dry/wet contact and orange slab pier. Needs irregular rock relief, shore detail and weathered timber at player distance. |
| Water | FAIL | Darker blue lagoon reads from above; shore water remains grey/beige with noisy detail and a visible outer boundary. Needs clear turquoise shallows, believable bed/reflection/contact and stable moving stereo detail. |
| Vegetation | FAIL | Canopy is now present but appears uniformly scattered and sparse, with bare pale ground between small crowns and a thin rim silhouette. Needs varied masses, proportions and rooted undergrowth, verified in motion. |
| Lighting and atmosphere | FAIL | Static daylight is readable, but harsh repetitive dark cliff bands and the sea/horizon discontinuity remain. Bake/exposure/continuous stereo review is unfinished. |
| Aircraft and cockpit | FAIL | Larger instrument labels are clearer; exterior, struts, cockpit shell and pier still look coarse. The static editor has no completed physics data, so DATA INOP/hidden needles here do not contradict the earlier live-instrument test. Real RPM, physical controls and stereo legibility remain open. |
| Integration in VR | UNVERIFIED | No current tracked-head/Sense flight route, stereo comfort review or native 90 Hz device evidence. |

Views: [beach](views/beach.png), [pier](views/pier.png), [cockpit](views/cockpit.png),
[taxi area](views/taxi-area.png), [departure](views/departure.png),
[exterior](views/exterior.png), [aerial lagoon](views/aerial.png).
Six use the previous checkpoint's poses. Departure uses the previously verified lane
centre x=0 cm; the earlier x=8,665 cm camera lay outside that lane. These are static
editor views, not a moving aircraft route, runtime needle test or stereo acceptance.

## Preserved package and headset checklist

Current Development archive:
`C:/Users/User/Desktop/seaplane-vr-game/gates/journey-package/build-p2-recovery-1/archive/Windows`

The [recovery checkpoint](../2026-09-06-recovery/README.md) retains BuildCookRun/host
PASS, 51 files / 1,607,929,485 bytes and exact launch/control instructions. From the
game repository, desktop launch is:

```powershell
& scripts/game/launch.ps1 -PackagedBuild "C:/Users/User/Desktop/seaplane-vr-game/gates/journey-package/build-p2-recovery-1/archive/Windows" -Flat
```

Focus the window, release controls and press F. WASD walks; hold T and press Enter
to teleport; F boards/calibrates. Seated: I engine, arrows throttle, WASD pitch/roll,
Q/E rudder, PageUp/PageDown trim. Escape opens the menu; hold R for 1.5 seconds to
return to shore. **Departure remains blocked by the gangway precision fault.**
This audit did not run another packaged startup or publish a new game package.

Headset acceptance remains open for current shore tracking and Sense mappings;
approach/boarding/calibration/reach; actual cockpit departure/circuit/landing/mooring/exit;
reset and focus restoration; approved moving stereo visuals; native 90 Hz route and
soak measurements. Do not request a completed-flight sign-off while departure is blocked.

## Pass boundary and next work

Pass 2 is an **unfinished work snapshot**, with every track addressed and its missing
work recorded. It does not pass L1/L2 product acceptance. Both repositories receive
the `pass-2` work tag after this audit is committed. The active goal continues.

Pass 3 starts with inherited gaps in track order, as recorded in GAME-STATE: current
evidence adapters, production world/capture proof, lighting prerequisites, the prepared
wood/material correction, water boundary/shallows, canopy integration, aircraft/controls,
controlled flight envelope, gangway precision and the complete journey, reliable package
startup, then valid route/device performance. Higher-level polish cannot displace these gaps.

The previous gangway and startup campaigns remain recorded as PARKED 3/3. A new
campaign cap starts only after this explicit pass boundary; neither received a fourth
attempt here. The known gangway theory is finite/unit-quaternion normalization plus
a regression for real pose error, preserving existing collision and pose tolerances.
