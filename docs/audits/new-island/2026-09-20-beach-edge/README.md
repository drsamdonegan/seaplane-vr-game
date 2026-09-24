# MineralBeach02 — AAA50 beach detail progress

Rounded pebble grains embedded in dry sand replace the coarse shell/crackle overlay.
This improves walking-height detail and preserves the broad beach crescent. The full
NI-AAA goal remains ACTIVE and unfinished. Reference images are not to scale.

## Source and scope

Four unmodified 2K [Clean Pebbles](https://polyhaven.com/a/clean_pebbles) texture maps,
[CC0](https://polyhaven.com/license), photography Charlotte Baglioni / processing Dario
Barresi. Public API receipts, byte/MD5 checks and SHA256 values are in sources/.
The physical scan is 200 x 200 cm. No source image retouching or generated imagery.

M_MineralBeach02 copies the original M_BedBounce01_0 graph. Only three original overlay
nodes and the final roughness input change; nine nodes add the scanned normal/roughness
and height-aware deposits. Multiscale warped masks expose individual pebble tops among
fine sand gaps. Albedo is normalized against the scan's mean, preserving local sand tone.
Normal strength 0.5; roughness constrained to 0.72–0.97. Original contact AO remains.
Graph, original settings, instance parameters and texture compression are verified.
The new dry mask starts at 40 cm. The previous noisy overlay could start near 37 cm;
old prepared receipts describe an intended below-40-cm preservation too broadly.
Unchanged wet-sand nodes and exact submerged sediment are the verified contract.

Two bindings only: terrain StaticMeshActor_380 / Island02_Continuous69_Diagnostic,
slots 1 and 3. Original terrain mesh, cliff slots and underwater material remain.
All other observed fields across 593 actors are exact. 231 protected / 31 external
file hashes exact, including unrelated combat. No geometry/collision, water/sky,
lighting, tree/wind, gameplay, C++ or Blueprint changes. 1,162 plants, 283 beach /
4,606 upper grass, 1,855 dry / 599 submerged stones remain. Master BeachStones01,
18 TwigContinuity derivatives and BeachTufts02 are exact; never reimport stale trees
from the master. 116 survey rays are first-contact diagnostics, not all terrain hits
and not gameplay passage validation.

Native BeachEdge_V1Trial holds eight saved assets: retained material/instance and four
textures, plus the rejected MineralBeach01 pair kept unassigned. Source trials 0;
native trials 2/3. MineralBeach01 broadened shell/coral fragments too much. Do not
reset the trial count or promote that rejected version.

## Review and verification

Original / retained close, detail, beach and float views inspected; rejected trial also
reviewed. 42 moving-camera frames retained, 003 / 021 / 040 actually inspected. Sparse
mono samples only, not whole-clip or played/headset acceptance. Client teardown 202
warning followed confirmed scene/camera restoration. No shader compilation errors.

Native ABAB 4 x 600 frames: GPU 13.74205 / 13.8271 / 13.7132 / 13.824 ms. Paired
cost +0.08505 / +0.1108 ms, with 927 draws each and unchanged primitive counts.
Shadow depths about 6.54 ms dominate. Small measured increase, not a speedup or
90 Hz stereo pass. Existing shadow cost and fine foliage edges remain unresolved.

Saved by editor 16756; reopened by fresh editor 12612. Full scene, graph, parameters,
texture properties and all eight package hashes verified. Fresh close view inspected;
both editors closed. Map SHA 68b704f085a894c628303998f496e4669dfe36bcb1e13f5941af6d20a7671afd.
BuiltData SHA 148e438ff455bf0e38e27abe7cba44cdf4364ba0e2d22675b210fd6b03b11589 unchanged.
Rollback: JourneyBeforeBeachEdge.umap.rollback. Beach graph SHA c6f7f9fbed6f6ef2e531a345385c9716306ca9c8553bb185f856df15a0547826.
Saved receipt's inherited bed-material mapping was corrected before reopen; physical
assets were unchanged. See original tool receipts as well as current saved-manifest.

Three packaged 1600 x 900 mono views inspected, each with 600 CSV frames: shore_close 9.8657 ms; shore_float 6.2111 ms; beach_to_water 11.1043 ms.
Current source/cook/archive and all required island, beach texture, sky, water and
combat dependencies verified. Normal player / aircraft / gangway and airborne rival
initialization pass. No boarding, flight, firing, taxi, user or stereo acceptance claim.
Frame-time tails are retained in metrics; GPU medians alone do not prove frame pacing.
Both launchers select D:/SeaplaneVR-Builds/new-island-beach-edge-1/archive/Windows.
Package receipt SHA 63c6b94b447445bce93df95ba87bc09335972f1dfb945eda5983db77dc0cc438. Prior AAA48/combat archives preserved.
All owners/listeners released. 211 raw records and 18
actually viewed images retained, with per-entry archive SHA256 verification.
Scoped commit proof: gates/mcp/aaa50-beach-edge-checkpoint/checkpoint-head-verified.json.

## Remaining work and next action

Inspect the hard sand/water intersection and broad smooth submerged bank at the
current beach, close shoreline and float-height cameras against compact references 1/6.
Read beach-edge-v001, shore-finish-v001 and shelf-transition-v001 AUTHORING first.
Inspect the actual shore opacity/foam/depth-atlas inputs and terrain profile to separate
surface shading from bank geometry before choosing one coherent shoreline correction.
Retain MineralBeach02 dry detail; do not spend another pass adjusting gravel brightness.
Preserve approved cliffs/materials, current tree prototypes/wind, water level, home and
all route/turning/depth/jetty envelopes. Reflection refresh/global radiance and disconnected
submerged-rock trials remain rejected; ReefBed02 stays parked at source 2/3, native 3/3.
Foliage aliasing/shadow cost, reference-like seabed, jetty finish and final integrated
user/played/stereo review remain open.

![Previous close beach](aaa50-original-close-1-shore_close.png)

![Current packaged beach](runtime-beach-edge-review-1-shore_close.png)

![Current packaged lagoon beach](runtime-beach-edge-review-1-beach_to_water.png)
