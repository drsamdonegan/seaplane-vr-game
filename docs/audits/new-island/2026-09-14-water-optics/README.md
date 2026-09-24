# Compact lagoon: depth and clear-water checkpoint

AAA-04, 2026-09-14. The compact island, enclosed lagoon, natural arch, existing aircraft
and barrel jetty dimensions are retained. This is an environment-art intermediate;
the NI-AAA goal remains active.

## Selected change

Water_V2 adds a 1024×1024 linear R8 bathymetry texture derived from the exact V11 terrain
arrays checked against native import expectations. Its depth is used only for optical
colour, absorption and scattering. The physical water remains at Z0; terrain, collision,
wave displacement, foam, normals, refraction and the saved static reflection capture
are unchanged. The original home depth branch remains intact.

[Fresh lagoon view](lagoon-water.png) · [Overhead](lagoon-overhead.png) · [Rock arch](rock-arch.png)

Water_V3 adds bounded teal colour and clearer transmission. Revision 2 reduced the
colour strength to 0.55 because the first trial looked too saturated at water level.
Moving inspection then exposed an existing seabed polygon edge offshore. Revision 3
confines the change to the lagoon, fading around local [0,161.16]m with 95/105m ellipse
radii and normalized radius fade 0.7–1.15. This prevents the new clarity from exposing
that outer seabed boundary. The offshore and home optical response remain original
outside the domain; V2 depth calculations are still present.

The final candidate contains two additional optical nodes and three downstream links
over V2. All original nodes and final material outputs are retained. V2 itself added
three atlas nodes and changed three optical depth input links. Source graphs, candidate
graphs, compilation and exact package receipts accompany each operation.

## Visual review and remaining defects

The depth-only revision made a subtle difference. Clearer transmission and restrained
teal colour produce the visible improvement. Inner-wall, overhead, arch, jetty and home
water comparisons were reviewed. Native camera motion is a sparse moving inspection,
not piloted aircraft input or a frame-pacing/VR test.

Temporary renderer diagnostics separated two issues. Disabling shadows removed the
stepped dark patches: cliff and coarse foliage shadows contribute to these. Disabling
`r.ReflectionEnvironment` made little difference in the forward-water view and does
not establish that the static capture contributes nothing. The engine's forward shader
uses its own blended reflection path. Both diagnostic Cvars and cameras were restored;
neither diagnostic setting is part of the saved scene.

Coarse leaf silhouettes and hard shadows, flat-looking light on water, broad cliff
bands, some regular arch relief, uniform shore joins, plain jetty surfaces and absent
camp detail remain. The water still needs integrated shadow/reflection review. The
references' complete appearance is not yet achieved.

## Verification

The atlas checks all 18 source arrays against native expectations. Eight in-bounds
native depth controls differ by at most 0.07202m after filtering and R8 encoding.
Controls outside the atlas or without a terrain hit are recorded separately; the 45m
uncovered fallback is optical background depth, not a claimed collision measurement.

The saved scene check passes 41 owned actors, 529 protected home records, 1,697 original
package hashes, 69 terrain material overrides, 822 plants, 105 cliff/arch contacts,
19 depth samples, seven route/arch/turning sweeps and 16 jetty contacts. The only declared
shared-sea change is its verified material slot. This is static regression evidence,
not a newly played flight or taxi passage.

Final material compile: no errors, 13 samplers, 2,864 reported pixel instructions.
No C++ or Blueprint changes. The pre-existing engine CustomDepthWorldUnits debug-shader
error remains separate from the water material's successful compile.

The first baseline motion attempt failed because CaptureViewport required an explicit
camera despite its optional schema. The host helper now supplies the current camera
and annotation defaults. Baseline restore receipts retained a full-object-path versus
package-path comparison error. Full world/package restoration passed, and a separate
water status probe confirmed the original state. The fixed helper uses full object
paths. These failed receipts remain in the evidence; they are not relabelled.

Selected-revision motion2 produced 60 native captures along the finite camera path
from outside the arch to the jetty. Frames 000, 015, 030 and 059 were inspected. The
offshore polygon edge exposed by revision2 is absent in the same starting view after
the region correction. The shadow boundary at the arch and coarse foliage shadows
remain visible. The runner completed in 41.257s with no restoration errors and no
dirty packages. Revision2 motion1 also restored cleanly; its visual defect is retained
as the reason for the correction.

Six selected-revision A/B runs compare Water_V3 revision3 with saved Water_V1 using
the same reflection capture and scene. Each records 240 frames, with 230 analysed.
Paired GPU median differences are +0.01075, −0.02355 and +0.03835ms. Candidate whole-view
medians are 8.07000, 7.97075 and 8.05325ms on RTX3070, D3D11/SM5, mono editor. This small
sample supports no material regression in that view; it is not a stereo/native90
measurement, complete capture-system cost or frame-pacing acceptance. Zero-valued
per-pass CSV counters do not establish zero cost for those passes. The runner restored
all observed scene state, Cvars and package bytes. Earlier cost1 belongs to revision2
and is retained separately.

Fresh-editor CANOPY_AUDIT audit2 passes on PID19592 with the exact saved map hash,
all original package hashes, 69 materials, all 822 plant poses/contacts/spatial-query
inventory, 105 cliff/arch contacts, 19 depths, seven sweeps and 16 jetty contacts.
Maximum root error remains 0.005566cm. No source, actor or collision change was made
between the initial failure and this successful repeat. The initial failure's cause
remains unconfirmed; the added diagnostic is retained for a recurrence.

The first fresh-editor CANOPY_AUDIT failed on a tree ground trace. Its original helper
did not write the failing tree/hit, so the cause is not established by that receipt.
The helper now writes the exact placement, expected position and complete native hit
on failure; the existing 2cm tolerance and all queries are unchanged. No tree, terrain,
collision setting or package was modified in response. The first failure is retained
and the repeat passed with the diagnostic report available. This is not evidence of
a geometry repair or proof that every future immediate startup trace is ready.

Fresh inner-wall, overhead, entrance and home-water captures were inspected. The selected
water appearance persists, and the original home view remains consistent. Editor1872
and fresh editor19592 both closed cleanly, with host exits verified. No Blender or Unreal
session, active camera/cost callback or outstanding MCP call remains for this checkpoint.
The next priority is the coarse foliage and resulting shadows, followed by shore and
jetty detail and integrated lighting; do not restart the completed depth-colour trials.

## Revisions and rollback

- Terrain/source: V11, `f281475b1c448a501743a58739ecfd95944bf393e6ec4123978a4644696d4dce`.
- Atlas PNG: `91d246b716dfda1c53679a225d96c875dc3932b0d3a23eb839a51ee329991eb7`.
- V2 graph: `db2dcf7a2717e8a6d791c1f0c7817ef0ee6a2df38aa12d53da8858ab285e0cd4`.
- V3 revision3 graph: `d9bbbca00e3f1cbef89ebda4771faa504a52b2f557c622ddbdff86ebc271b353`.
- Saved map: `4957c8170d7b343b19776d979a8b7620c1db57e827b141afb25933a8ccf7e965`.
- Reflection registry unchanged: `cfecb31c88152fe68bf6eb2ef3d040624c33bbd7704b54b5a3ff298ea5f3ce2b`.

The Water_V1 map and exact configuration are retained in
`art-native/aaa04-water-v2-depth-preview-1`. Revision1 material/configuration are in
`aaa04-water-v3-optics-refine-1`; revision2 rollback is in
`aaa04-water-v3-optics-region-1`. Raw evidence root is
`D:/SeaplaneVR-Authoring/new-island/`. Reproduction recipes and guarded native helpers
live under `scripts/game/new_island_water*`; atlas derivation uses
`prepare_new_island_water_depth.py`. Archive integrity is independent of visual approval.

The public launcher still selects the older home-only package. No updated package,
stereo timing, new played arrival or final user visual approval is claimed here.

Evidence archive: [raw.zip](raw.zip), 495 payload files plus the manifest,
446,400,148 bytes; SHA256
`f8ad53d60cd391e913114b72ba0a6a3f31206ffcb6422f149bcc5266ddacd71a`.
Every archived payload hash and ZIP CRC was verified. [payloads.json](payloads.json)
lists the exact members, including failed attempts, rollback material packages,
native sparse frames, source/configuration and both cost runs.
