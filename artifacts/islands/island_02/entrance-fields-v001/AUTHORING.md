# Entrance water colour and roof shadow trial

This is an unassigned study, not a production delivery. Read RESUME.md and the single
NEW-ISLAND block in GAME-STATE. Use serial Unreal MCP with the existing router prefix
ART_ROCK_PATCH_ENTRANCE_FIELDS1_. All PREPARE operations have completed: do not replay.

Fourteen diagnostic packages separate region/depth/path/opacity and radiance layers.
The original Custom24 volume layer contains the abrupt pillar-aligned colour edge;
the entrance region weight itself is uniform. This is attribution, not a proof that
all visible edges originate in that expression. Refraction and real submerged geometry
remain separate contributors.

EntranceVolume01 introduces an entrance-local Snell-refracted bathymetry column/path
for Custom13/20 (colour and scattering). Its masked region uses existing bathymetry,
16 quadratic ray steps and 5 bisections. Outside the spatial and depth masks it returns
the existing values. Opacity, normal, refraction and physical waves stay unchanged.
The initial reserved-word compile failure and its corrected source are both retained.
The corrected material saved successfully. Motion showed overly bright mint water
under the roof, where the existing lagoon light-visibility field has no coverage.

EntranceVolume02 adds T_ArchSunVisibility01: 16,384 actual native terrain-to-sun rays
in a 128x128 grid, 7,239 occluded samples, with a small binomial filter for the field.
It is numeric linear data, not generated artwork. ExistingSampler is reused to keep
the graph within 16 samplers. The new term modulates volume before the unchanged
reflection terms. This is a fixed-sun visibility approximation, not dynamic raytracing.
The accepted original shadow texture and all existing production assets stay exact.

Candidate02 improves the roof's shadow and keeps the sunlit lagoon bright. Its motion
still shows a green transition near the entrance, and corrected downward views of01
retain blocky submerged geometry. The study is retained for further work, not selected
for production. No map save, package, launch selector, C++, Blueprint or collision edit.

Both ABAB runs contain 4x600 native mono fixed-camera frames. The02 median GPU paired
deltas are -0.0534/+0.0706ms: no meaningful performance change established. See both
summaries and raw CSVs; do not treat these as stereo 90Hz or played-route acceptance.
01 motion has41 frames (000/020/040 inspected);02 has40 (000/020/039 inspected).
Fresh editor25964 verified all19 package hashes and four material graph signatures,
then the candidate02 centre view was actually inspected. Both owners restored the
canonical625actor world and closed without promoting the trial.

The rejected down-1 camera was inside the arch roof. Use entrance_down in views.json
([0,117,12] toward [0,91,-8]) for actual underwater-edge review. Do not cite down-1
roof backsides as an asset defect. The original-motion capture attempt launched no
native work: both available Python interpreters lacked the mcp module. Earlier captured
motion is intact; no original-motion footage exists. Restore the prior MCP client
environment or use official serial CaptureViewport for any subsequent comparison.

Storage: NavigationImport relocation only moved already-D-backed files. The first
editor reported a disk-full failure writing global EditorSettings.ini at shutdown,
after successful project asset verification/restoration. VideoCaptures was copied,
hash-verified and replaced by a junction to D:/SeaplaneVR-Authoring/new-island/
preserved-video-captures-aaa110. Its manifest retains every byte; about118MB C space
was then available. Do not mistake this for adequate capacity for new large outputs.
All new stage/native/raw output and editor TEMP/TMP are on D.

Next: compare the residual green transition using matched original/candidate02 moving
camera poses, then isolate whether the remaining difference is volume coverage or
reflection/contact geometry before another shader revision. Preserve19 saved packages;
do not rebuild the diagnostic assets or change the accepted cliffs. If02 is subsequently
accepted as a bounded improvement, integrate with rollback, fresh production reopen,
current cook/package and scoped runtime review before updating either launcher.
