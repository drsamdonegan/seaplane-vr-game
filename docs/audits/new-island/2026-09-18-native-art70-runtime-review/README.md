# Saved island70: moving camera review and desktop cost

The existing saved art70 island was reviewed without changing any scene asset or Blender
source. Tree replacement remains complete: 589 original bulky plants replaced, plus
233 improved plants retained, for 822 plants. The full NI-AAA goal remains active.

The new measurements identify the inner-wall view as the heaviest of the four measured
views. The moving cameras expose unfinished cliff-foot transitions, bare rim patches,
repeated ledges and the pale beach/jetty. These are art and optimization findings, not
final visual approval or a new playable delivery.

## Moving camera evidence

- [Taxi through the arch to the jetty](taxi.mp4): 85 actual Unreal images, about 2.93 unique
  frames/second across 28.66 seconds, at 2038x788. Camera height 2.6m, local path
  (0,8) to (0,191)m. This moves a camera, not the aircraft or gameplay controls.
- [Whole-island orbit](orbit.mp4): 118 actual images, about 4.09 unique frames/second
  across 28.64 seconds. Radius 300m, altitude 265m; this wider framing includes the outer
  cliff feet. The initial 190m/165m close orbit cropped the coast and is retained in raw.
- Each frame has an actual camera pose, timestamp and hash. The MP4s preserve observed
  request intervals with encoder timebase rounding; no generated or interpolated frames.
  Both encoded streams fully decode without errors. Sparse sampling supports spatial
  review along the route; it does not qualify smooth motion, subtle shimmer or LOD timing.

Actually inspected native frames: taxi 0/42/84; close orbit 0/30/60/80; wide orbit
0/30/60/90/117. These selected frames span the paths; the other individual frames and
encoded playback have not all been visually judged. Do not label the clips played flight
or claim complete temporal acceptance from their existence.

| Evidence | Visible finding |
|---|---|
| [Taxi entrance](taxi-entrance.png) | Arch is present; plain foreground rock and the strong arch shadow remain. |
| [Taxi lagoon](taxi-lagoon.png) | Long repeated parallel ledges and large coarse underwater wall profiles remain obvious. |
| [Taxi jetty](taxi-jetty.png) | Pale uniform wood/sediment; beach and camp need the planned close-detail pass. |
| [Orbit front](orbit-front.png) | Compact enclosed island and improved canopy persist; substantial bare rim areas remain. |
| [Orbit back](orbit-back.png) | Broad plain exterior wall and uniform submerged band lack the reference's broken wave-worn foot. |
| [Orbit arch](orbit-arch.png) | Rock roof and opening visible across the lagoon; no source geometry or route changed. |

Open defects N70-V1..V5 from the [prior art70 audit](../2026-09-18-angular-limestone-native-revision/README.md)
remain open. In particular, tree replacement does not establish full root contact. The
previous 233 root-footprint defects require local source work, not another bulk swap.

## Separate desktop performance measurements

Eight held-view visits, 300 raw CSV frames each, four seconds warmup per view: all 2,400
frames retained, without trimming spikes. No screenshots were taken during timing.
The order was aerial, arch, jetty, inner wall, inner wall, jetty, arch, aerial.
Runtime settings: D3D11/SM5 forward, MSAA4, screen percentage100, VSyncEditor0, t.MaxFPS0,
foliage ForceLOD -1. RTX3070 driver560.94, Ryzen75800X, UE5.8.2 CL56702186, WindowsEditor.
Camera, game view, throttle and changed CVars were restored after every completed run.

The CSV records system resolution1920x1080. Direct viewport capture later reports
2038x788; the system value is not a measurement of the rendered viewport. This is a
monoscopic editor sample on this machine, not packaged gameplay or headset timing.

| View | GPU median, visits1/2 ms | GPU p95, visits1/2 ms | Highest GPU sample ms |
|---|---:|---:|---:|
| Whole island | 9.45 / 9.46 | 9.69 / 9.76 | 11.57 |
| Arch passage | 10.52 / 10.50 | 10.98 / 11.02 | 13.08 |
| Jetty | 8.23 / 8.12 | 9.20 / 9.05 | 10.70 |
| Inner wall | 12.04 / 12.92 | 12.62 / 14.04 | 21.20 |

Inner-wall base pass is about3.48ms, shadow depth2.76ms and prepass1.61-1.77ms; water
translucency is about0.03ms there. Those counters identify expensive passes, not a proven
single asset cause. Do not degrade water solely on the assumption that it is the bottleneck.
Measured draw calls are approximately463-705. GPU local-used memory medians range
832-1034MB; editor process physical-used memory is about10.7-10.8GB. These are measured
counters, not total delivery memory qualification.

Game-thread medians are around5ms, rising to6.1-7.2ms at the inner wall. The raw
RenderThreadTime counter is implausibly close to zero (~0.0003ms); it is retained and
flagged as unsuitable for render CPU acceptance. Exclusive render CSV scopes show
non-zero activity, including about4.63ms VirtualTextureSystem_Update in inner visit2.
These overlapping/exclusive scope values are not summed into an invented render total.
No sampled GPU/game/frame value exceeded25ms. The 90Hz target is still unqualified and
the inner-wall GPU median exceeds its 11.11ms frame interval even in this desktop run.

Exact raw metrics, metadata, percentiles, maxima and CSV hashes are in the retained
`native-art70-review-v001/performance.json` and `raw.zip`.

## Capture attempts and limitations

1. High-resolution screenshot requests stalled roughly10s each, yielding only four taxi
   frames. Restored successfully; unsuitable for a moving capture. Do not repeat it unchanged.
2. The first direct viewport client omitted `captureTransform` because discovery described
   it as optional. The implementation rejected it. That run was explicitly cancelled and
   restored. The fixed client serially gets the camera transform and passes it on each shot.
3. The fixed client completed the taxi and both orbit runs. MCP session cleanup reported
   HTTP202 after successful capture/status/restoration, with exit0; no restart was needed.
4. A targeted FFmpeg window probe first selected a helper HWND, then the observed editor
   title. The title capture included an existing Windows firewall prompt for an older
   packaged game and black unused window space. It was not used as scene/video evidence.
   No firewall permission or other app state was changed. Direct native viewport images
   avoid this overlay. Encoder provenance is retained; FFmpeg is a local review tool,
   not a game dependency or asset to distribute.

## Persistence and next work

Saved map unchanged:
`/Game/SeaplaneVR/Islands/Island02/CliffContinuous_V69Trial/L_Island02Art70`,
SHA256 `fba19a3e2b012f94d080521977f322de4d4ebd06be746e385e1df88ef14a80a0`.
All six retained packages, source70, canonical map/sources, selectors and seven unrelated
tracked edits are protected. The complete saved world and package inventory matched
before/after the successful callbacks. Study close restored the canonical world.

The reusable `ART_ROCK_PATCH_ART70_REVIEW_` route and
`artifacts/islands/island_02/native-art70-review-v001` helper are retained for later
comparisons. Open via `CONTINUOUS69_STUDY_OPEN` first. They intentionally demand the exact
saved70 world/packages: version and adapt the expected scope when making new art.
Current public launchers still select `lagoon-ripples1-1`.

Next art action: version a local submerged cliff-foot/shore revision from source70 through
Blender MCP. Inspect sections from the actual source triangles against the viewed shelf;
break up the visible vertical curtain and abrupt join with coherent irregular rock/sediment
profiles while preserving the arch, central taxi/depth/turning envelopes and canopy.
Retain the reviewed material/lighting settings while judging that geometry change. Check
whether the inherited V35 bathymetry atlas still agrees with changed nearshore geometry;
update it from the new source if needed, rather than inventing a visual depth mask.
Do not repeat the unchanged water/refraction controls, import correspondence, cost baseline
or capture-method experiments. Continue root bases, beach/jetty/camp, lighting and measured
optimization after the shore pass; these and current packaged delivery remain in scope.

Controls: `gates/mcp/aaa04-art70-runtime-1`. The final ownership, protected-file and scoped
Git/LFS receipts live there. `manifest.json` hashes the retained media and raw archive.
