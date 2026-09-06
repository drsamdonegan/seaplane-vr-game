# Working shaft tachometer — 7 September 2026

The Unreal cockpit now has a sixth working instrument: RPM reads the completed
powerplant shaft speed through startup, running and coast. Blender MCP authored
the scale and separate needle; Unreal MCP imported two new meshes and updated the
production, gangway and recovery maps. This is a functional cockpit improvement.
The game, reference graphics, current package and PSVR2 journey remain unaccepted.

![Fresh Unreal simulation, nominal seat-eye diagnostic camera](raw/gates/p3-tachometer/eye-1.png)

This is native D3D11 Game View with the moored engine off. All six needles are
visible, the DATA flag is hidden and the RPM pointer is at zero. The camera is the
same explicit nominal eye pose used for the earlier lettering comparison; it is
not an actual boarded player or HMD view. The environment and cockpit materials
still fall below the reference target. Moving rendered RPM/hub frames and stereo
legibility have not been accepted by this stationary capture.

## Authored and saved

Blender preflight/author/export/preview each succeeded on the first invocation.
The derivative preserves all 84 other source objects and 12,874 Panel polygons;
only 990 former RPM lettering polygons are removed. The new face has a 0–3,000 RPM
scale, `x1000` units and a red arc beginning at the versioned 2,100 RPM warning
threshold. Arial Bold remains mesh geometry; the font binary is not redistributed.

The saved/reopened Blender source is
`artifacts/aircraft/tachometer-v1/cycle-1/S21_Tachometer.blend`,
SHA `491bf41248f47881e28204bd1d48a7e4e1b2488daaa5095de7333ddcf749fe1e`.
Its predecessor remains unchanged. Export1 contains Panel and Needle_RPM,
23,180 triangles combined, at local centimetres with the existing material roles
and explicit metric UVs. No scale, actor pose, control or aircraft physics changed.

Unreal editor 8256 inspected all 12 saved game maps. Exactly three use the
instrument presenter; those were frozen as the migration allowlist. Import1 and
apply1 passed. Editor 36952 then reloaded and verified all three complete worlds,
the two new meshes and all 1,081 saved Content packages. Outside the new needle
component and Panel mesh/material reference, each complete world matches its
preflight snapshot. The original five needles, DATA flag and all other assets are
unchanged. No Blueprint asset was modified or required compilation.

| Map | New saved SHA-256 |
|---|---|
| L_IslandJourney_V1 | `11301bda483e4a72fbfc8ae42b1dc50757605fe6a34524db54ed9950b5748a7e` |
| L_JourneyGangwayFixture | `a4cfe51458622f38bdb2f3f4406f650241bcd3bb1cdf4756fc5121ff5451010d` |
| L_JourneyRecoveryFixture | `5c6bb6ece7beedcc9b1cfe21503c7b8c75ce651a94064a0c9509dcd25cdaec75` |

Import verification covers triangle/LOD/section counts, bounds, UV count, role
materials and disabled collision/Nanite. Exact native vertex/corner correspondence
is unverified. The existing Panel nearly-zero tangent/bi-normal messages remain;
this change does not claim to fix them. `baseline.json` and the retained fresh
worlds now feed the existing read-only binding/gangway audits, which both pass.
The previous canopy baseline remains historical evidence.

## Runtime verification

The presenter requires all six needles and shares their owning Panel bounds after
checking each complete rotation envelope. RPM uses completed `EngineRpm` directly;
negative/nonfinite values are rejected. The printed scale clamps only the display
angle. Disarmed controls retain valid gauges; stale or invalid physics hides all
needles and reveals DATA. No throttle/thrust reconstruction or visual spool is used.

Editor build1 passed in 15.08 seconds. Focused PresentationMath passed in 0.366432
seconds: all six real saved needle meshes follow 1,080 completed Chaos observations
at alternating 60/90/120 Hz, with independent units/angles/world-pose checks.
RPM spans 0–1,561.030822, moving the needle about 140.67 degrees. A real producer
stall hides the needles; a neutral reset restores them while preserving shaft coast.
Another 180 actual observations track shutdown from 1,547.524185 to 585.107522 RPM.
This dry zero-gravity, manually stepped fixture proves component coupling; its
large body rotations and sideslip are not flight-envelope acceptance.

The broader 27 editor/common tests pass with zero test warnings/errors, native
process 37592 exit 0 and bound inputs unchanged. Current compiled proof:
`ce788880123ea930fde5670b3f8c49af8c6d4c4ffbfae2fd3cea19209e20ca00`.
Fresh production simulation verifies the real world-scheduled presenter, six visible
needles, matching completed RPM and shared bounds at engine-off rest. All saved
Content remains unchanged after simulation. Both Unreal editors close normally;
the clean background Blender process required verified owned termination.

`scripts/game/instruments/verify_tachometer.py` verifies this scope, the six untouched
unrelated tracked files, all saved Content hashes and exact archived payload bytes
on disk and in the actual Git index, including LFS objects. Raw receipts, native
reports, source, Blender/FBX payloads and the image are retained in this audit.

## Remaining work

Keep this passing asset/component scope. Complete moving rendered hub/RPM and
actual stereo/control verification. Before populated flight, revalidate production
mass/COM/inertia, thrust-height pitch balance, trim, water and the new powerplant's
flight envelope. Old rendered flight results predate the changed force model.
All seven rendered campaigns remain unverified for current source; no current
all-37 coverage, new package, physical Sense, full return, AAA or native 90 Hz
acceptance is implied. Existing parked taxi/depth/water/foliage-detail/old startup
and gangway caps remain binding. The goal stays active.

The archive inventories146 payloads (218,872,132 bytes), including exact complete-world
snapshots before/after migration and fresh reopening. Passing asset/component/native
scopes used one cycle each; no parked campaign was repeated.
