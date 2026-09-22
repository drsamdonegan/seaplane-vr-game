# AAA152: integrated review and rejected coast wash

The current delivered island was reviewed from nine additional packaged views. The
compact wooded silhouette, recessed lagoon, arch, short barrel jetty and camp read
together. The exterior coast lacks the broken white wash visible in compact
references 4 and 5. This was tested without changing the delivered world.

All nine current-package images were opened: whole island, lagoon overhead, offshore
approach, entrance taxi, arch passage, jetty float height, landing-final proxy,
cliff-crown transition and close camp. Actual native camera poses were verified for
600 CSV frames each (5,400 total), at 1600x900 D3D11/SM5 mono. csv.Benchmark=0 was
confirmed in the native log. Raw rows and both clean/camera-proof images are kept.
The landing-final proxy is a diagnostic camera, not an actual cockpit or flown final.

## Art findings

- The current aerial canopy forms an irregular wooded rim with visible rock openings;
  no further tree replacement is justified by these views alone.
- Camp and jetty remain readable at human scale. Barrel size and the already shortened
  deck are retained. Do not halve the jetty again.
- NI-AAA-SHORE-TRANSITION139 remains visible in the existing beach-back review, and the
  overhead view still shows a sharply shaped channel/bank near the arch. These are
  unresolved geometry/optical presentation limits, not fixed by this coast work.
- New NI-AAA-COAST-WASH152: exterior rock contact needs irregular, dissipating wash.
  Added foam must not become white outline rings or camera-dependent streaks.

## Three native trials, none promoted

1. **CoastWash01 rejected.** A local foam layer estimated shoreline distance from
   scene-depth derivatives. The close view produced bright streaks reaching across
   open water. Aerial and close images were inspected, then the original restored.
2. **CoastWash02 not qualified.** Read-only native extraction measured the actual
   LOD0 intersections of the terrain and 15 giant rocks with z=0: 16,881 segments.
   An unsigned distance texture uses those intersections directly. The streaks were
   absent, but the wash was too faint in the close and aerial views. A nearer rock
   view was opened as well. The original was restored before the next variant.
3. **CoastWash03 rejected.** The same measured atlas with broader/stronger coverage
   produced conspicuous smooth white rings around rocks in the close view and
   continuous strips from above. This fails the reference's broken foam character.
   The original was restored and the editor closed cleanly.

Native close/aerial originals were opened alongside the relevant candidate images.
Temporal phases vary; these are matched cameras, not pixel-identical time samples.
No motion/performance qualification or fresh-editor acceptance was attempted for
visually rejected materials. No fourth amplitude/width retune of this mechanism.
Seven trial packages remain saved and unassigned under CoastWash_V1Trial.

The measured atlas is useful source data, not approved art. Its 2048-square grid spans
500 m, giving 24.414 cm cells. Distance encoding quantization is at most 1.177 cm;
the nearest cell center to each segment midpoint is at most 17.057 cm away. This is
an unsigned static z=0 surface distance, not a collision or dynamic-water proof.
Each candidate compiled without errors and kept the existing 16-sampler limit.
03 has 5,285 pixel/190 vertex instructions; instruction counts are not GPU timings.

## Preservation and failures

The complete 625-actor world was restored, the canonical map reloaded, and production
map/BuiltData, 24 selected packages, 19 unrelated tracked files, 31 external files and
both launchers verified unchanged. Production remains map3dee2a64 and the selected
`new-island-lagoon-light-1` archive. No source geometry, collision or controls changed.
The copied production-manifest.json is the AAA151 baseline, not a new promotion.

The generic runtime run name already existed; prepare and launch guards refused it
before mutation. The uniquely named aaa152 run succeeded and closed. An early image
open occurred before the file existed; it was reopened after capture. A patch with
duplicate operations was rejected before writing and corrected. Initial read-only
shore extraction expected a flat transform but N.pose returns a dictionary; it failed
before extraction/mutation and was corrected using the helper's actual schema.
All failed native receipts are retained. No previous evidence was overwritten.

Runtime owner24040 and native owner21200 are closed. The last full package audit is
AAA151's, which is still applicable to the unchanged delivered scene; it was not
repeated or represented as a new package audit here.

## Next action

Keep the measured shoreline data and failure history. Continue with the outstanding
current-package moving aerial orbit and arch-to-berth diagnostic traverse, using
the retained actual views to expose transitions that static images miss. This is
separate from played flight/berth acceptance; do not bypass the parked PIE issue.
Prioritize any newly demonstrated large visual defect. Do not repeat this foam
width/intensity sweep, the rejected bedrock/scatter trials or unchanged timings.

The complete NI-AAA goal remains active: final user visual review, played arrival,
berth/escape, continuous motion and quantitative stereo performance are still open.
