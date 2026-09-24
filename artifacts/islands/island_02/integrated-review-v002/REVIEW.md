# AAA162 integrated current-package review

Progress, 2026-09-23. Parent 7ae0e1cd. No authored changes. H160 remains canonical;
current playable is new-island-water-facet-1, package 580d65a7.

Six fresh native 1600x900 stills cover aerial, overhead, offshore, distant landing
proxy, jetty and beach. All originals opened. H160's current-package float-water
and arch-passage views are reused by exact hash. These cover the eight composition
categories, but the landing proxy is not a cockpit capture or played landing.
The close aerial crops the near coast; the new orbit shows the complete silhouette.

Two serial runtime camera sequences each contain 121 native images and 660 verified
CSV rows. Approach descends offshore and follows the arch axis at water level;
orbit traverses 357.025 degrees at 300m radius and 170m height. Every actual pose is
present and monotonic. Maximum position error is 0.015cm/0.015661cm respectively.
Camera spans are 36.057s/34.978s, maximum gaps 0.343s/0.537s. These are sampled
diagnostic camera paths, not continuous footage, actual aircraft travel, collision
proof, or stereo tests. GIFs retain all images with a shared palette and timing
derived from camera-command intervals, without interpolation.

Opened approach originals 000/050/085/120 and orbit originals 000/070. Their visible
CSV counters match the expected 4/254/429/604 and 4/354. Both contact sheets for
each path were opened, covering every fifth sample. References revisited: original
photos 3 and 7, compact photos 5 and 6. This is an agent review, not user acceptance.

## Visual findings and priority

1. **NI-AAA-SHORE-TRANSITION162:** largest remaining visual gap. Arch mouth shows a
   hard angular submerged edge and sharply bounded colour change. Beach view has a
   pronounced nearshore grade/edge beside the jetty. Moving samples retain these
   features from several distances. Their exact mix of geometry, depth colour and
   reflection contributions is not established by these images. Do not assume an
   opacity adjustment will fix them. Read existing rejected trials before a new
   diagnostic or candidate; protect navigation and accepted exposed cliffs.
2. **NI-AAA-WATER-REGULARITY161:** repeated directional wave pattern remains visible
   from some aerial angles. Fine sun glints and water-level ripples are present;
   this review does not establish temporal aliasing. Lower priority than the shore.
3. Coherent enclosed bowl, wooded rim/high point, natural arch, compact beach,
   short barrel jetty and scattered giant outer limestone rocks are visible across
   the orbit and approach. Rim reads continuous but still rather even as a band in
   distant views. User accepted cliffs are retained. No cliff redesign follows.
4. Flowing caustics remain clearly visible on lower inner walls, strongest in shade,
   with an upper fade; approach120 provides a current-package preview. Original
   caustic motion qualification remains valid. The new sampled approach supplements
   it, rather than replacing fixed-camera motion or proving physical light transport.

## Timing limitations

All 3,600 fixed-view rows retained in the archive and stills-metrics.json. Averages
alone would conceal hitches. Overhead GPU reaches 95.8249ms at row256, render thread
92.9919ms and base pass89.7403ms at the same row; frame97.1314ms at row257. Jetty
frame159.547ms at row0 and GPU138.7182ms at row2. Offshore GPU21.247ms at row259.
These are real recorded maxima, not a clean-pacing result. csv.Benchmark was0;
the overhead spike is not row0. Cause is unresolved. A profiler/query-buffer
explanation would be a hypothesis, not a finding. Do not discard rows or repeat
unchanged sweeps. Moving captures are capped30fps and screenshot-stalled and are
not useful acceptance measurements. Mono D3D11 SM5 is not PSVR2/90Hz evidence.

## Persistence and next action

Each motion archive has 251 files; all archive member hashes verified. Still raw
evidence is archived separately. Runtime8400/25984/23100 exited normally. No native
GPU owner or MCP listener remains. Map/BuiltData, 24 selected packages, 19 unrelated
tracked files, 31 external files, both launchers and all51 payload files match the
baseline. H160 production-manifest is copied as a reference, not a new production
save. Preparation failure before any approach launch was retained; corrected run2
is the only approach runtime. Historical integrated-review-v001 is untouched.

Next: use current evidence to diagnose the shore/arch edge contributions before
one bounded correction with a genuinely different mechanism. Preserve the closed
AAA133/147/148/149/152 geometry/foam trial lessons and all accepted cliff detail.
In parallel with planning (not overlapping native work), inspect the recorded
overhead timing spike cause before any new performance claim. Do not make broad
water shader sweeps. User visual acceptance, actual arrival/taxi/berth/escape and
stereo performance remain open. Full NI-AAA remains ACTIVE.
