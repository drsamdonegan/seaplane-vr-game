# AAA129: integrated refined beach

BeachRemesh01 is retained and saved in the production map. It improves the beach-to-water
transition and exposes a broader sandy bed. This is a working art revision, not final AAA
or user visual acceptance. Source authority remains immutable `beach-remesh-v001`.

Only the terrain mesh, its matching optical bathymetry and 200 stone heights changed in
the 625-actor world. Cliffs, canopy, jetty, home island, controls and the previously delivered
ReflectedCaustics02 cliff-light effect remain intact. Nine isolated native assets were
saved; their exact contents now live behind D-backed directory junctions.

## Evidence

- Every imported triangle corner position and UV matched the source. Packed normals
  differ by at most 0.3891 degrees. Render colours are within one 8-bit step.
- The new atlas changes 8,917 geometry pixels and 8,561 encoded pixels. Other raw pixels
  are exact. Its largest numeric change corrects one preexisting dry pixel incorrectly
  encoded as 12.5 m deep; actual terrain moved only 0.474 cm there.
- Six matched Unreal images were inspected. The close, profile and float views show a
  smoother curved shore and seated stones. The shallower bed produces greener water;
  keep this in the subsequent integrated palette review. A steeper near-jetty section
  remains and is not described as a uniformly shallow beach.
- Native shore motion has 41 captured frames; fixed-camera cliff motion has 40. Sampled
  beginning, middle and end frames were inspected. The flowing cliff light changes shape
  over time while underlying stone detail remains readable. The GIFs encode the actual
  native frames and measured durations, without synthesized in-between frames.
- 4,644 editor-world box sweeps found no obstruction on the two sampled berth paths;
  two deliberately blocked cliff controls hit. These include selected pitch/roll and
  heave allowances, not a physical taxi, flight, boarding or dynamic jetty test.
- A same-camera ABAB comparison, 600 frames per phase, measured 9.776375 ms original
  versus 9.890225 ms candidate GPU median averages (+1.1645%). This is a scoped mono
  editor comparison; it does not establish headset or whole-scene performance.
- Production saved/reloaded, then fresh editor 24552 verified the full world, all nine
  native package hashes, triangle count and water graph. Both editor owners closed.

The original map is retained as `JourneyBeforeBeachRemesh.umap.rollback`. Its exact
baseline and package remain under `camp-detail-v003`. Current map SHA is
`5b02bed4f13ec22e45cdefd120e39b7acb6dc59967b04e1a928cdab78d9d5550`.

## Delivery and continuation

Run 1 stopped at preflight because the Engine subfolder was passed instead of the
installation root. No native build started. Its evidence is retained; run 2 uses
`C:/Program Files/Epic Games/UE_5.8` and a fresh archive.

Current verified package: `new-island-beach-remesh-2`. The current cooked graph,
source/archive integrity, four packaged diagnostic views and startup passed. Both
launchers select this archive after those checks; the previous working archive remains.
All 19 unrelated files were preserved. GAME-STATE owns exact live delivery status.

Packaged GPU medians/p95 in ms: close shore 11.0229/11.1411, profile 9.4188/9.5017,
float-height shore 6.9959/7.0790, cliff 8.60055/8.7092. Each is 600 frames at the verified
1600x900 D3D11/SM5 diagnostic pose. The close view is near the 90 Hz budget already in
mono; these measurements do not establish stereo performance. Normal initial
player/aircraft/ramp state and the retained 24-part airborne rival initialized correctly.

Next art review should judge lagoon colour and the overall arrival composition together
with the reference photos. Keep the successful remeshed grade; do not repeat the rejected
broad lifts or vertex-only clearance checks. Actual played arrival/berthing, stereo
performance and final user visual acceptance remain open.

Stable review items for continuation:

- NI-AAA-WATER-PALETTE129: the newly visible shallow bed reads greener than the reference
  turquoise. Compare the full lagoon, close shore and reflected-light wall before choosing
  any destination-only colour correction. Preserve the current depth field and wave logic.
- NI-AAA-SHORE-JETTY129: the bank near the berth remains visibly steep. Evaluate whether it
  reads as a natural submerged sand bank in the complete arrival view; do not flatten the
  protected berth simply to remove a tonal boundary.
- NI-AAA-PERF-SHORE129: profile the close-shore view before claiming native 90 Hz stereo
  performance. Preserve art quality and distinguish GPU work from diagnostic logging.
