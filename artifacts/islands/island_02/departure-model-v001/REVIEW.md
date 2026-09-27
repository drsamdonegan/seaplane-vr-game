# AAA195 — moving prediction checked; approach still open

The production environment, package and controls are unchanged. This stage replaces
the inadequate fixed-radius departure assumption with a model that includes engine
wind-down, inertia and coasting. It finds two hypothetical close-berth departure poses
whose complete predicted paths clear native geometry. The proposed approach to one
of them hits padded jetty geometry and is rejected before gameplay.

Read `model-summary.json` and `model-review.png`. The image is a planning diagram,
not a game capture. No PIE journey was run in this stage.

## Model and limits

`build.py` compiles the unchanged production flight kernel, powerplant and buoyancy
geometry with `portable_probe.cpp`, an independent rigid-body integrator. Build exit0,
no warnings in the final build. The first narrowing-conversion warning and its original
log remain archived; the generated integer input was corrected. This is a diagnostic
DLL, not an Unreal code change or editor build.

The current aircraft DataAsset SHA256 is
`de89bb74a5e85ee022874fcd9751f89e24fd900828581c71882215a53e1dea95`.
Its cached native readback is tied to exactly matching package bytes. The current
editor independently returned the same design, angular damping0.05, linear damping0
and gyroscopic torque disabled. All inputs and the compiled DLL have recorded hashes.

Rejected variants are retained:

- From-rest prediction did not reproduce the native startup delay. Its cause is not
  established. Do not use that solver as a from-rest predictor.
- Interpolating sparse input readbacks through an abrupt rudder reversal created
  more than1m trajectory error in trial2. Using the exact engine-cut event alone
  did not repair it. `replay-summary.json` remains REJECTED.
- Replaying the actual feedback equations at30/60/120Hz from each observed8s moving
  state passes all six comparisons: worst position error0.047951m, heading0.192362deg,
  RPM2.51664, against unchanged1m/5deg/20RPM thresholds. Trial2 stops at46s, before
  its first sampled propeller-box contact. No physical parameters were fitted.

`replay-feedback.py` owns that successful comparison. Do not replace it with the
rejected interpolated-input script `replay.py`. This is evidence for moving prediction
in these cases, not a general error bound, a Chaos collision model, or a gameplay pass.
Candidate paths splice the first8s from an actual startup before integrating motion.
The two aligned actual startups differ by up to0.026471m; that is not a guaranteed bound.

## Read-only native geometry

Editor8504 loaded the saved production map. Every survey used hypothetical transforms;
no actor moved. Fresh625actor world observations match the existing baseline before
and after, normalizing only pointer addresses. No PIE was started.

Editor survey preparation initially failed because the body binds its collision mesh
in BeginPlay. The corrected survey reads the exact DataAsset binding. A second count
assumption also failed: earlier PIE surveys included an empty, noncolliding GunTracers
ISM's sphere. Its native extent is zero, and it is created during BeginPlay. The corrected
survey explicitly checks all remaining component names against the prior native record.

Each path now sweeps38 collision-hull boxes plus35 saved mesh-component boxes. All400
native float vertices remain. The world-anchored home gangway stays home. These73
boxes are not an exhaustive bound on animated or runtime procedural visual details.
Each interval adds50cm base padding plus a rotational displacement bound. Waves,
model error, startup pose and interpolation are not exhaustively bounded.

The90s departure policy is idle engine/yaw input+1; at113.00293deg turn, engine off
and yaw input-1 until speed<=0.15m/s, then centre rudder. Nominal final turn
179.98401deg. The entire path includes startup, wind-down and coast.

Two hypothetical starting poses meet both native swept-clearance and bounded50..200cm
float/fender separation:

| Native receipt | Island local centre(m) | Heading offset from inbound | Gap bound(cm) | Sweep |
|---|---|---|---|---|
| aaa195-sweep-6 | -4.8,216.8 | 90deg | 104.81..191.34 | 65,554 clear queries |
| aaa195-sweep-7, candidate1 | -4.65,216.8 | 88deg | 85.57..185.01 | 65,554 clear queries |

These are isolated candidates, not a proved robust neighbourhood. Other headings
intersect padded beach or jetty geometry. A nearby nominal pose and seven of its
eight perturbed neighbours failed. The failed receipts are preserved, not discarded.
The gap bounds use an X separating plane and native float/fender vertex pairs.

## Approach failure and next action

`plan-arrival.py` proposes a90deg turn from rest at local[19.27444,198.26020]m, inbound
heading, cutting engine at49.32129deg and counter-steering while coasting. It predicts
an endpoint[-4.8,216.8]m, final turn90.20894deg. Its endpoint gap is104.26..190.83cm,
but its crossing path is invalid:2,214 padded-box hits on the floating jetty, between
26.21457 and62.11457s. FloatL, supporting struts and collision-hull boxes are involved.
These are conservative query hits, not evidence of an actual collision. This approach
must not be executed or called a successful arrival.

Next: plan an approach that crosses the jetty centreline farther seaward, before moving
near its outer corner; consider a different final heading/side if that avoids an awkward
correction. Use the validated moving model and native full-path sweeps to check all
startup/braking/coast, then validate actual normal-input arrival,10s close gap, departure,
outward arch taxi and return. Recheck departure from the actual reached pose. Reaching
the hypothetical approach staging pose from the arch also remains unplanned.
Do not alter the accepted jetty, beach, controls or physics to accommodate a failed pilot.

## Preservation and reproduction

Editor8504 CLOSED normally, captured OSexit0. Temporary dispatcher restored byte-exact.
The stage helper is unregistered and guards the now-closed PID; rebind deliberately
only after inspecting a new owner. All52 protected files and external selector unchanged;
GAME-STATE is the separate intentional checkpoint edit. No C++ runtime, asset, art,
physics, configuration, package or launcher edits. Current new-island-velocity-1 still
includes softer/broader caustics, the home-island refresh, sky repair and foliage saving.

`evidence.zip` contains59 hash-verified members: all raw native receipts and failed
survey sources, editor logs, model trajectories/rejections, actual input trials, native
geometry, build outputs and before snapshots. `evidence-manifest.json` is its index.
Large/raw files remain onD through this stage junction; the ZIP is the portable copy.
On a fresh checkout, restore `models/*` and `native/*` to this directory, `build/*` to
its build directory, and restore archived prior-stage raw inputs to their documented
paths before rerunning analysis. The Python scripts expect this Windows workspace;
review paths and hashes before relocating. `build.py` rebuilds the diagnostic; run
`replay-feedback.py`, then `plan-turn.py`/`plan-arrival.py` for proposals. Native queries
need the real current editor and deliberate guard/dispatcher setup.

The diagram was visually inspected. Full NI-AAA remains ACTIVE. No actual departure,
return flight, packaged route, headset90Hz or final user visual acceptance is claimed.
PR/LFS billing work remains separate; this stage makes no publication claim.
