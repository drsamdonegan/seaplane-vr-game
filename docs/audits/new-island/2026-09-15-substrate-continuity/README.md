# Saved island 02 substrate continuity

PROGRESS within NI-AAA. All 822 original bulky plants remain replaced by the approved
natural models. This pass resolves the angular dark beach/seabed material border while
retaining the fine dry beach. It does not complete the environment or packaged delivery.

The saved map is `853fad484281f4d7f5a79906acf42b629b2e8577f369407ee1752748c4e3e4bc`.
Terrain remains V30 (`78ce37df...`) and canopy remains v021 (`b2d43575...`). Exact pins
are in `manifest.json`. The previous map `dc54c480...` is copied into the native save
receipt and raw archive as rollback. No mesh, material asset, texture, water, jetty,
plant model or plant pose changed; only 18 island seabed component material bindings.

The previous 17 sand bindings plus 18 seabed bindings now share the existing pinned
ShoreDetail_V1 material. The canonical lagoon recipe explicitly selects both roles.
`water-boundary-v001/retention.py` validates the original five material/texture assets
and owns the latest map/world/package checkpoint. The original shore-detail retention
file remains the preceding rollback and asset authority.

Actual matched native comparisons established the cause:

- The dark boundary remained with shadows, refraction and reflection-environment
  CVars changed individually. Each temporary control restored exactly.
- Hiding the sea exposed the corresponding substrate edge. Restoring the earlier sand
  assignment removed the edge, identifying the newer beach/seabed shading mismatch.
- Sharing the retained fine sand shader across the adjoining seabed removed the edge
  while keeping the fine dry beach. Matched close, aerial and overhead views were reviewed.
- Thirteen native captures sampled a moving beach camera over roughly 30 seconds;
  frames 0/6/12 were visually inspected. These sparse samples do not establish smooth
  full-frame-rate movement or VR quality.

Eight 240-frame cost stages passed with exact scene/control restoration. Close GPU
medians: previous 11.535/11.571 ms, candidate 11.797/11.795 ms; median delta +0.243 ms.
Overhead: previous 9.727/9.772 ms, candidate 9.659/9.729 ms; delta -0.055 ms.
Close cost exceeds a 90 Hz frame interval. This is editor comparison evidence, not
headset, package, memory-budget or final performance acceptance.

SAVE explicitly saved and reopened the exact 18-binding change; all other existing
package bytes stayed unchanged. LAGOON_AUDIT verifies all 35 substrate bindings,
18 terrain meshes, 105 cliff contacts, 19 depths, 7 clear routes, 16 jetty contacts,
822 plant ground controls (maximum error 0.005566 cm), and pinned water/depth assets.
The 529 home actors and 1,697 protected packages are intact. A separate retention
audit compares the full reopened world and every asset package against the saved checkpoint.

Two orchestration failures are preserved in raw receipts. Cost run 1 tried to read a
CSV still locked by Unreal; the reader now waits for the writer to close within the
same watchdog. Motion run 1 encountered a missing default for CaptureViewport's
camera argument; the corrected client supplies the actual camera transform and empty
annotations. Both failures restored the original scene, and fresh run IDs passed.

The fresh saved aerial is `retained-aerial.png`; close before/after and a moving-view
sample are alongside it. Raw controller requests, graph inspections, captures, CSVs,
rollback map, save/audit receipts and owner closure are archived in `raw.zip`.

Next: physically improve the abrupt/steep shore grading and rock-to-beach transition
from the retained geometry. Repeated inner beds/vertical joins, blurred arch faces,
pale caps/canopy gaps, jetty wear and camp remain open. Use coherent whole-face geology;
do not repeat rejected smoothing, scan-strip or already-resolved water/shader loops.
The standalone launcher still uses `D:/SeaplaneVR-Builds/lagoon-ripples1-1/archive/Windows`;
current packaging, played arrival, final performance and user visual review remain open.
