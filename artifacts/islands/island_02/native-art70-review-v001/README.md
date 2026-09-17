# Native art70 review helper

Camera-only motion and separate warmed CSV timing for the exact retained saved70 map.
No game asset/source changes. See `docs/audits/new-island/2026-09-18-native-art70-runtime-review`.

Use a sole Unreal owner, serial official MCP, after `list_toolsets` and `describe_toolset`.
First open `ART_ROCK_PATCH_CONTINUOUS69_STUDY_OPEN`. Then modes through NewIslandTools:

- `ART_ROCK_PATCH_ART70_REVIEW_INSPECT`: current settings and exact baseline validation.
- `ART_ROCK_PATCH_ART70_REVIEW_COST`: eight held-view CSV captures; no screenshots.
- `ART_ROCK_PATCH_ART70_REVIEW_MOTION_TAXI_STREAM` / `MOTION_ORBIT_STREAM`: bounded
  camera movement. The persistent `capture-stream.py RUN MODE [CONTROL_DIRECTORY]`
  invokes these and retrieves actual viewport images serially in one MCP session.
- `STATUS` / `CANCEL` use the current callback's exact run id, never a different id.
  Status/progress receipt observation is preferable to restarting an ongoing operation.
- Finish callbacks, then `CONTINUOUS69_STUDY_CLOSE`, then editor `CLOSE`.

Capture must explicitly pass the transform from `GetCameraTransform`; the implementation
rejects the schema's omitted default. High-resolution screenshot motion modes are retained
as failure evidence but stall and should not be reused. The final wide orbit settings in
config differ from the first close orbit, whose executed config is retained with its run.

`encode-review.py RUN` hashes all native input frames and produces VFR H264 without
interpolation; full decode is checked. This yields about3-4 unique frames/second, not
smooth played gameplay. Encoder metadata/provenance is in the audit raw archive.

`analyze-cost.py` analyzes all2400 CSV frames with no trimming. The raw RenderThreadTime
counter is anomalously nearzero and must not qualify CPU performance. `performance.json`
preserves raw metrics; the audit explains limits and the actual resolution distinction.

Camera/settings/world/package restoration is checked in each terminal native receipt.
There is no active callback/owner at this checkpoint. Art70/source70/canonical packages
are unchanged. For later geometry/material edits, version the art and update the explicit
allowed scope rather than weakening these exact saved-baseline checks.
