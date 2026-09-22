# AAA151: softer lagoon lighting delivered

The reduced beach bounce light is saved in the production Journey map and selected
in both playtest launchers. The shaded limestone has more depth while the beach,
short weathered jetty and moving cliff caustics remain readable.

Exactly one observed field in the 625-actor world changed: the intensity of
`Island02_CoveFill_BeachBounce`, from 3 to float32 0.8999999761581421. The map matches
the AAA150 candidate world. Geometry, materials, sun/sky, water, caustics and the
home island were preserved. No C++ or Blueprint implementation changed here.

Production map SHA256: `3dee2a6478a8d871e0c30487a072e59411d0e03d5b3fe85a4bed6b1173ad501c`.
The previous map is retained as JourneyBeforeSoftLight.umap.rollback (SHA cae475a6...).
Current archive: `D:/SeaplaneVR-Builds/new-island-lagoon-light-1/archive/Windows`.
The previous shore-release-2 archive remains available.

## Verification

- Native save/reopen and a fresh editor owner verified the complete saved world.
- Build/cook/archive completed with zero errors and six reviewed warnings (headless
  XR, MCP notice and four slow cache reads). Full package integrity was reverified
  after the runtime reviews. All 653 island cook dependencies passed.
- Packaged waterline, beach-to-water and home-water screenshots were opened and
  reviewed. Normal explorer/aircraft startup and combat startup contracts passed;
  this does not repeat the separate combat gameplay tests.
- Packaged moving review retained 16 screenshots and 600 CSV frames proving 120
  distinct actual camera poses. Images 000, 040, 080 and 120 were opened. The final
  view shows flowing light clearly along the shaded cliff and the arch unchanged.
- Source, BuiltData, 24 selected packages, 19 unrelated tracked files and 31 external
  files were preserved. The two launcher settings changed only their build path;
  final launcher/current asset verification passed.

Desktop D3D11/SM5 mono 1600x900 timing with csv.Benchmark=0, 600 frames per view:

| View | GPU median | GPU p95 | GPU maximum |
| --- | ---: | ---: | ---: |
| Waterline | 10.0946 ms | 10.2133 ms | 10.6578 ms |
| Beach to water | 11.8713 ms | 11.9746 ms | 17.5554 ms |
| Home water | 12.5614 ms | 12.8675 ms | 14.2213 ms |

All raw rows are retained. These measurements do not establish a performance
improvement, VR 90 Hz compliance or stereo quality.

## Failures and limits retained

The first native motion capture ended at fraction .950779; the promotion guard
refused to save without the required review receipt. The second capture was
requested before OPEN after an editor startup transport failure; guards rejected
it before mutation. The third reached the endpoint but its first capture incurred
an 11-second delay, leaving a large sampling gap. Runs one and three provide
complementary samples, not continuous footage. Raw attempts are in the motion ZIP.
Successful captures also printed a session-termination 202 notice after restoration;
independent native world verification passed. A host LASTEXITCODE check falsely
threw after the successful PowerShell unrelated-file restoration; the actual exact
restoration receipt was inspected before continuing. See recovery-notes.json.

The underwater bank contour remains visible. Sampled diagnostic camera movement
does not verify a flown arrival, taxi/berth controls, continuous frame pacing or
headset use. The broader NI-AAA goal and final user visual approval remain open.
All three editor owners and both runtime owners were closed; no GPU owner remains.

## Evidence and continuation

Start with production-manifest.json, scope-proof.json, package-reverified.json,
island-cook-verification.json, preservation.json and launcher-selection.json.
Native and packaged motion reviews, screenshots, timing CSVs and logs are retained
alongside this file. GAME-STATE and NEW-ISLAND-PROMPT contain the resume checkpoint.
Use feedback on this delivered build for the next art choice; do not rerun the
completed intensity sweep or rejected bedrock prototypes without new evidence.
