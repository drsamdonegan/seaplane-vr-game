# Frozen cockpit traversal import

Source-only recipe; no Unreal import or gameplay acceptance is claimed here.

`journey_boarding_profile.py` pins A's `candidate-v2/runtime-profile.json` SHA256 `eaa86b9dbcd8765bc68b90d6f83e28e8c328b37dccd105110098c444b1c41d46` and final FBX `919f95ce1611f0c0b6dde0a54168185d23e85ad05e7d6715cca1d849aace5e84`. The checked-in expectation JSON is independently extracted from that binary FBX, with Unreal Y handedness applied once. It contains all 26 UCX vertex sets, not only their bounds.

From the target checkout, stage exact bytes without overwriting different inputs:

```powershell
python scripts/game/journey_boarding_profile.py --stage C:/Users/User/Desktop/seaplane-vr-assets-mcp/docs/audits/2026-09-05-aircraft-boarding-source/candidate-v2
```

Root registers `scripts/game/import_journey_traversal.py` as a fixed Unreal MCP builder. Use `SEAPLANE_JOURNEY_TRAVERSAL_MODE=APPLY` and a unique `SEAPLANE_JOURNEY_TRAVERSAL_EVIDENCE` receipt path. The target is `/Game/SeaplaneVR/Aircraft/Journey/Traversal_V1/SM_S21_CockpitTraversal`. The import requires an empty target folder; existing assets are audited without saving. Partial/unexpected content is retained for inspection, never overwritten automatically.

The pipeline imports one convex per named UCX with automatic collision disabled, identity import offset/scale, original pivots and no material import. Actual current-task objects must contain exactly the owner. Before metadata/save, native readback must show one LOD, 1,140 triangles, the source bounds (0.05 cm tolerance), 26 separate convex elements with identity transforms, and a unique matching vertex set for every named source solid (0.005 cm tolerance). Two real PropHub vertices are only 0.02955 cm apart, so vertex matching must distinguish them. Query complexity is explicitly `UseSimpleAsComplex`; no flight-body substitution or simulated child is created. Original 32 L1 packages, base visual Blueprint, socket derivative and production map are hash-protected.

A later fresh-editor `AUDIT` must repeat the readback and preserve exact package bytes. Scene registration, Camera/Pawn channel behavior and the actual head/exit sweeps remain fixture/client verification.

The new physics reference is the recovered Hull origin `(0,0,15.000000953674316)` cm in the old S21 root frame. Root-attached visual pivots subtract that vector once. Nested PropDisc retains its local `(-10,0,0)` cm offset. Only the derivative Throttle additionally moves `(0,-90,0)` Unreal cm, leaving its original mesh and baseline Blueprint intact. The actual grip is at the visible stick top rather than the original stick pivot. `visual_locations()` derives and checks these transforms from the two frozen profiles.

Nominal head/hands/dock source samples pass; the full upper seat-adjustment envelope and standing cockpit capsule do not. Do not author a full-clearance PASS from these samples. The integrated runtime must reject obstructed seat positions before accepting calibration, and physical headset/controls remain unverified.
