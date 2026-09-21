# LagoonSurface01 — diagnostic only; not promotable

This study follows AAA92, parent checkpoint
`81810d4ed6232a5409f0f56c397bf03f2e63a21d`. Read RESUME.md for the current decision.
The production map and launchers remain at AAA92. No scene promotion is implemented.

## Authored change

`prepare.py`, executed once by serial Unreal MCP, duplicates CoastalEnvelope20 into
`/Game/SeaplaneVR/Islands/Island02/LagoonSurface_V1Trial`. It changes only the local
normal-wave hierarchy and lagoon roughness. The new roughness also feeds the two
existing baked-reflection BRDF/mip paths. Full graph equality with the declared
delta was verified, including every other node, connection, output and native
graph setting. Scalar/vector/texture instance parameters match the original.
Candidate packages and graph are recorded in candidate.json. No new external
assets, geometry, collision, gameplay code, Blueprint, physical waves or light edit.

Shelter uses the existing island centre and orientation, fading between ellipse
radii0.75 and1.15. Six bands change wavelengths190/137/91/64/43/29cm to
360/190/110/70/43/29cm in the inner shelter. Fine slopes and existing normal gain
decrease; matching local roughness ranges0.16–0.20. Outside the mask, original
formulas and values are retained. This does not repair the existing entrance
contrast/shelf issue. Runtime provider integration and package verification remain
required before delivery.

## Native workflow

Use official MCP at127.0.0.1:8000, discovery first, calls strictly serial.
Router scripts/game/new_island_rock_patch_native.py dispatches
`ART_ROCK_PATCH_LAGOON_SURFACE1_` modes to native-pilot.py. A fresh owned editor PID
must be recorded in gates/mcp/aaa93-lagoon-surface-1/editor-process.json. Do not
rerun setup.py, PREPARE, prepare-review.py or SAVE_RECOMPILED; their destinations
already exist. reopen-owned.ps1 accepts a new unique SessionName and refuses any
existing owner folder or running GPU owner. Prepare-review initially used an unsuitable aim height; the final
motion-config.json lowers the aim to0.4m to keep water visible throughout.

OPEN checks625actors against AAA92 and the original water graph. VERIFY_ASSETS
checks saved graph, parameters and package hashes. SELECT_CANDIDATE is a transient
sea material override. SELECT_ORIGINAL reverses it. VIEW_* captures asynchronously;
wait for each actual PNG before another capture. CLOSE restores the original
binding, reloads the unchanged production map, verifies the whole world and exits.

MOTION_START_WATERLINE/MOTION_STATUS/MOTION_CANCEL and TIMING_START/TIMING_STATUS
use finite callbacks with camera/settings restoration and watchdogs. Do not issue
mutations while a callback is active. capture-motion.py serially collects native
MCP frames; its HTTP202 session-termination message followed successful restoration
and exit0. Both active editors were subsequently closed normally.

## Evidence and limits

Actual before/after waterline/jetty stills, candidate aerial/entrance and home views,
two corrected motion sequences and fresh-editor waterline were inspected. The first
39frame move is retained as a rejected camera trial. Corrected sequences contain
43candidate/42original frames; only3samples per sequence were visually inspected,
so this is not a full temporal acceptance. No obstacle sweep or played trip occurred.

Fixed waterline ABAB used600frames per phase. Median GPU13.0232/13.0846/13.08605/
13.08925ms, paired increments0.0614/0.0032ms. Raw FrameTime hitch262.15ms retained.
Narrow mono editor timing does not certify the whole-scene/headset90Hz budget.
The material reports4240pixel instructions/15samplers; pipeline cost remains a
broader optimization concern. No new shader compile errors were returned.

Unreal15440 authored/reviewed. Fresh24548 and8936 verified graph/parameters/bytes but
rendered the candidate with flat, overly transparent water. Original rendered
normally in8936. Recompiling the candidate and updating its instance restored the
reviewed appearance without a graph change. SAVE_RECOMPILED archived exact original
bytes and manifest, then saved both packages again. The underlying cause is not
proven; cached compiled state is a possibility, not an established diagnosis.
Fresh23892 still rendered instance01 incorrectly after that save. Recreating the
instance as MI_LagoonSurface02, using the same parent and exact parameter values,
restored the intended appearance without recompiling the parent in that session.
The initial setter return-value assertion failed: UE5.8 returns false even after
writing. Read-back recovery checked all values before saving; it did not recreate
the already-created instance. Fresh11688 reproduces the bad flat water with instance02. Neither instance is
promotable. This rejects simple copied-instance replacement as a fix. The exact
cause remains unknown. All assets explicitly saved. Saved candidates
are retained only for NI-V93-WATER-LOAD-01 diagnosis; neither production map nor
playable package has this water revision yet. AAA92 includes the15coastal rocks.

## Next stage

Diagnose NI-V93-WATER-LOAD-01 first using compiled/native state evidence. Do not
repeat the same recompile/resave/recreate attempts. After an actual persistent fix,
review the shelter transition through the arch into the basin. Address the larger
remaining shallow/beach/light relationships using new evidence; do not repeat
rejected historical trials. If this revision is promoted, implement a separate
guarded in-place sea binding/save, retain exact map rollback and BuiltData, verify
reopen, then cook/package and inspect current runtime. Never SaveAs over canonical
map: AAA92 proved that can delete its BuiltData. Full NI-AAA stays active.
