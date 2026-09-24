# AAA153: orbit and arch-to-jetty visual review

The delivered lagoon light and rippled cliff caustics remain visible through the
approach from the shaded arch into the turquoise lagoon. The compact wooded ring,
giant outside rocks, pale beach, tent and short barrel jetty read together across
the sampled route. No scene or playable package changes were made in this turn.

## Evidence and failed capture status

Current package: `D:/SeaplaneVR-Builds/new-island-lagoon-light-1/archive/Windows`.
Capture: `runtime-aaa153-motion-1`, owned process15108, execution52677.
The wrapper reached its300-second deadline and stopped its matching process.
Its final status is failure, not a clean packaged run. There is no successful
result.json, clean-exit proof or camera-call log pass. The last log remains at
engine frame441 with long TickDeferredCommands warning dumps, approximately91MB.
No crash/root-cause claim follows solely from those warnings. No second run.

Before timeout, all302 native1600x900PNG captures and both finalized profiler
CSVs had been written. The separate verifier checks660 orbit frames and960
traverse frames without dropping slow rows. All121 planned orbit samples and
181 traverse samples are independently present, monotonically ordered, in the
native camera position and forward-vector data. The closing orbit matches the
initial physical pose; there are120 distinct spatial orbit positions. Maximum
position discrepancy is0.0155cm; maximum forward-component discrepancy<0.00005.
`csv.Benchmark=false` is recorded. Large profiler event fields required increasing
Python's CSV field limit; the earlier read failure changed no evidence.

The initial verifier was invoked prematurely before a result existed and failed.
After the authoritative timeout, it was explicitly revised to verify usable
retained data from a failed run. `motion-verified.json` states the timeout and
absence of clean exit/camera-call verification. It does not reconstruct a pass.
Raw timing statistics include every row. Capture/deferred-command stalls make
these unsuitable for clean performance conclusions; no90Hz or VR claim.

`raw-evidence.zip` holds310 exact source files, including all302 originalPNGs,
logs, commands, launch/failure receipts, plan, CSVs and the limited verification.
Every archived member was rehashed against its source. `review-media.json` owns
hashes. The twoGIFs preserve every sampled image, resized to800x450 and quantized
to256 colours, with fixed10fps playback. These are diagnostic image sequences,
not continuous realtime footage or a played flight/taxi/berth.

## What was visually inspected

Native originals opened: orbit000/030/060/090/120;
traverse000/030/060/090/120/150/180. Four labelled contact sheets show every fifth
pose,25 orbit and37 traverse images. This is sampled visual inspection; it does
not certify every intervening frame for temporal aliasing or LOD continuity.

- Outside: a wooded ring encloses the lagoon, with visible arch and large rocks.
  Exterior faces/shelf remain broad and smooth relative to the reference's more
  broken coast, and shoreline wash is weak. Accepted cliffs remain preserved;
  AAA152's three rejected foam candidates stay closed.
- Arch: the opening and roof remain visible throughout the sampled crossing.
  No blocking visual slab appears on the sampled centre route. This is camera
  evidence only; it does not prove aircraft clearance or collision behaviour.
- Lagoon: caustics are strongest on the lower shaded right wall and remain
  legible on the sunlit left foot. Dark arch water transitions into turquoise.
  Water reflections have conspicuous sharp, broken bright edges at float height;
  this deserves a localized reflection-detail review before any further retune.
- Berth: the short irregular plank/barrel jetty and tent become readable as the
  camera approaches. The smooth shoreline/substrate and abrupt sand-water edge
  remain less convincing than the references. Do not repeat the rejected smooth
  bedrock, fairing, scatter enlargement or opacity mechanisms to mask this.

## Preservation and continuation

Map3dee2a64, BuiltData,24 selected packages,19 unrelated tracked files,31 external
files and both launcher selectors are freshly unchanged. Source/runtime/package
were not rebuilt. No C++/Blueprint changes or new scene assets. Owner15108 is
closed; no Unreal/Blender/game/build process or8000/9876 listener remained at audit.

Next independent art investigation: inspect the current water graph and actual
low-angle reference water for the harsh reflection breakup visible in this
traverse. Keep water depth/opacity, accepted cliffs, caustics and shoreline
geometry unchanged. A localized water-normal/specular filtering study must use
matched close/arch/aerial views and demonstrate a visible improvement before
promotion. Do not globally switch antialiasing/renderers or affect the home
island. This is a distinct reflection-detail question, not a fourth foam trial.
Do not replay the unchanged302-shot capture just to obtain a clean exit. Future
needed captures should avoid huge nested DEFER queues/warning spam and retain
the same honest separation between diagnostic sampling and realtime evidence.

The full NI-AAA goal remains active. Final user visual acceptance, played route
and berth/escape evidence, continuous realtime and quantitative stereo evidence
remain open; physical headset setup is not a prerequisite to further art work.
