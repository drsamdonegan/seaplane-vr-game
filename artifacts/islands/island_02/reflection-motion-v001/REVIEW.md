# AAA156: current packaged lagoon motion reviewed

The delivered ReflectionFilter01 water and flowing cliff caustics were reviewed in
an actual packaged6m low-angle lateral glide. The production scene and both launcher
selections remain unchanged. This closes the queued current-package sampled-motion
check, not the fullNI-AAA goal.

## Capture and actual movement

Owned runtime20000 completed normally, exit0. The chained EXEC design keeps only one
next camera step queued alongside its screenshot.121step files plus startup total
70,625bytes, rather than preloading the earlier302poseDEFER backlog. No timeout,
restart or repeated capture. No editor or other GPU owner was active during capture.

All121native1600x900PNGs and660CSVrows are retained.122native camera calls succeeded:
one warmup pose, then121glide positions. Every requested pose0..120 is present and
monotonic in the CSV; maximum recorded position error0cm, maximum forward-vector
component error0.0000494622. Camera movement spans36.960seconds in the native log;
largest camera-call gap.785seconds. The run was capped30fps, but screenshot stalls
lengthen the nominal20second path. This is not a performance or continuous-video test.

Five original images were opened:000,059,060,061,120. Their visible native CSV frame
counters4,299,304,309,604 map to the corresponding measured poses. Two contact sheets
were opened, showing all25every-fifth samples. No claim that every intervening
full-resolution image or every rendered frame was visually inspected. PNGs have no
embedded camera metadata; the native counter/CSV/command chain is the scoped proof.

The GIF includes all121images at800x450, one shared256colour palette and no synthetic
frames. Durations use native camera-call intervals rounded10ms, a proxy for screenshot
intervals two deferred frames later. The green native profiler counter remains visible.
It is an explicitly sampled diagnostic preview, not full-frame-rate gameplay footage.

## Visual finding and next art question

The water's broad reflected ripples and underlying forms remain coherent in the
reviewed samples. Lower-cliff light changes across the sequence; no gross popping,
missing surface or abrupt material substitution was apparent in those samples.
The fresh original photo2 comparison still shows a gap: stronger sunlit glints and
blue/clear contrast in the reference, versus broad pale cliff reflection and more
muted teal water in this particular current camera view. Different sun/view angles
mean this is not yet proof of an incorrect shader.

Stable issueNI-AAA-WATER-SUN156 is recorded in water-sun-diagnosis.json. The exact
saved graph sends Custom26(S*(1-M)) into Custom29(S*(1-M)), then MP_SPECULAR. These
suppress built-in specular inside lagoon/entrance masks; Custom27/30 instead add
local cubemap/entrance reflection to emissive. Custom32 separately masks volume
illumination by measured sunlight visibility. This suggests a direct-highlight
response to investigate, but does not prove the cause of the visual difference.

Next inspect the actual native directional light and engine water shading path,
then compare sun-facing and off-axis low-angle views. Test one localized sun-response
candidate only if missing direct highlights are demonstrated. Preserve the qualified
reflection filter, physical depth/opacity, existing caustics, home/exterior and exact
texture bindings. Do not use a broad palette/roughness sweep or reopen failed foam,
bedrock, fairing or scatter variants.

## Preservation and limits

Pre/post hashes verify map4de01fee,BuiltData148e438f,24selected packages,19unrelated
files,31external files,2launcher configurations and all51archive payload files.
Package9e60f0fd remains new-island-reflection-filter-1. No source, asset, map or control
changes; no new package.251raw files are archived and every member was rehashed.
The current package/source/cook delivery proof remainsAAA155.

The full goal is ACTIVE. User visual approval, actual packaged arrival/taxi/berth/
escape and stereo/native90Hz evidence remain open. Physical setup is not repeated.
