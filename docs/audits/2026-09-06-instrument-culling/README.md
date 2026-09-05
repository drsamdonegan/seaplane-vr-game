# Instrument needle culling correction — 6 September 2026

The five completed-physics needles now appear together in native Unreal captures. The
missing lower three were falsely discarded by hardware occlusion queries. Sharing the
instrument Panel's bounds fixes the observed failure with global culling enabled. This is
a scoped rendering repair; cockpit quality and the complete Unreal/PSVR2 journey remain
unaccepted.

![Corrected native cockpit in Game View](raw/gates/p2-instrument-render/game-close.png)

## Evidence and change

| Check | Result |
|---|---|
| Baseline | Only airspeed/altitude render; all five have valid data, correct relative/world transforms and visibility flags. |
| Hide Panel through native runtime setter | Presenter stays valid; lower three still missing. Explicitly restored. |
| Isolate needles from other aircraft meshes | All five render. Every other mesh's original hidden state explicitly restored. |
| Hide only CockpitWell | Sideslip appears; lower heading/climb remain missing. Explicitly restored. |
| Full aircraft, hardware queries temporarily disabled | All five render. Restoring queries reproduces the missing lower three. |
| Local fix, fresh editor15208 | All five render in close, nominal-eye and angled SIE views, queries enabled. |
| Fresh editor30088, explicit Game View | Native getter confirms false→true; all five remain visible in close and nominal-eye views. Culling enabled, no asset changes, final editor clean. |
| Build and tests | Editor build70.85s, eight actions PASS. Six Journey tests PASS,0warnings/0failures. |
| Preservation | Fresh full world matches the prior saved world. Production map1124ae75 and all seven mesh hashes unchanged. Final editor clean,287actors. |

The native component checks an analytic envelope covering each needle's entire360-degree
rotation against the Panel's own mesh bounds, plus the static DATA placard. Only after
these enclosure checks pass does BeginPlay share the Panel bounds across the six children
and update their render transforms. The observed shared sphere radius is53.46cm. The
five needle meshes continue to rotate independently and retain ordinary depth testing.
No global culling setting, scene transform, physics, input or Blender source was changed.

The math test checks known tilted-circle extents and actual Unreal quaternion-transformed
corners across360 angles with a nontrivial rest transform. Fresh runtime observations
confirm all six children use exactly their parent's bounds, valid completed telemetry and
the expected needle/DATA visibility. `scripts/game/instruments/verify_render_evidence.py`
verifies the retained observations and preservation, while its pixel-review entries record
the separately inspected images. These do not constitute a full flight test.

The first diagnostic images retain editor decorations. The later `game-eye.png` and
`game-close.png` explicitly use native `LevelEditorSubsystem.EditorSetGameView(true)` with
getter verification. All are SIE camera captures, not actual boarded-player or headset
images. The hardware-query control establishes the
failing render path; it does not establish a deeper engine-internal cause. Optional native
mesh-readback Python libraries were unavailable and no exact corner/tangent readback was
collected. Source normal/UV analysis is retained, with no claim to resolve tangent warnings.

## Packaging and remaining work

Package `p2-instruments-1` passed native build/cook/archive and host verification in352.56s:
51 files,1,607,180,158bytes,1263 cooked packages including all seven instrument meshes.
Archive: `G/gates/journey-package/build-p2-instruments-1/archive/Windows`. This Development
build includes current instruments, culling correction, trim, canopy and water-fog changes.
Its startup and full journey were not rerun. The previous packaged
shore campaign remains parked3/3 on foreground readiness; this repair does not authorize
relabelling it or taking a fourth attempt.

The nominal-eye lettering is still small and broken, the cockpit materials and exterior
remain coarse, and Panel/placard nearly-zero tangent warnings remain open. Engine RPM is
still labelled INOP because no solver-owned shaft state exists. Moving-range readings,
the whole shore/boarding/takeoff/circuit/landing/return journey, actual PSVR2/Sense operation,
stereo legibility, reference-level visuals and90Hz device performance are still required.
Continue the instrument lettering/tangent issue and moving-range proof; do not count this
repair as complete cockpit or game acceptance. Culling correction candidate1 passed;
earlier author/export/import and unrelated parked-campaign caps retain their prior counts.

For a manual desktop launch from PowerShell, use the public launcher:

```powershell
& 'C:/Users/User/Desktop/seaplane-vr-game/scripts/game/launch.ps1' -PackagedBuild 'C:/Users/User/Desktop/seaplane-vr-game/gates/journey-package/build-p2-instruments-1/archive/Windows' -Flat
```

This is a development test build with unresolved product gates. Actual headset launch and
Sense operation remain unverified; the desktop command does not establish either.

`manifest.json` inventories126 payloads (40,589,582bytes), all SHA256 verified. It retains
raw evidence and final source versions; the pre-fix C++ remains in commit ea3eec0. Earlier
failures remain in the separate live-instruments audit.
