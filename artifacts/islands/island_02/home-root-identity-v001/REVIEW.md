# Home tree root specialization — AAA185

The home island still uses the delivered H182 artwork and package. This experiment is
**not promoted**: six simpler materials retained the reviewed appearance, but their
measured GPU improvement was only 0.174 ms (0.492%).

## What changed in the experiment

Fresh Unreal inspection confirmed that all 21 visible home canopy components (4,695
plants) have zero custom-data fields and empty custom-data arrays. All twelve root
custom-data expressions use unconnected zero defaults. The root normal correction
therefore returns the original normal, and the root-fitting position offset is zero
on this island. The second island uses different inputs and was not modified.

Six copied materials in `HomeRootIdentity_V1` bypass those two root outputs, retaining
the existing breeze output. Native graph comparison found only the two declared
output-link changes. All original material displacement bounds, evaluation flags,
component LOD/culling, wind and shadows were preserved. Each compiled without errors
and was saved explicitly. Compiler statistics changed from 515 to 452 vertex and
1,387 to 1,245 pixel instructions; texture/sample counts stayed unchanged. These
compiler counts are not GPU timing results.

One-group pilot and full-home water/aerial stills retained the canopy's density,
colour and silhouette. The full-home beach still was also inspected. Captures settled
for six seconds and recorded actual camera transforms. No thinner/lighter canopy
regression like AAA184 was seen. This is still-image review, not motion approval.

## Measurement and decision

A single native editor A/B/A trial recorded 600 frames per phase after eight-second
warmups, with identical start/end camera transforms. Bracketing baseline GPU median
was 35.347725 ms; candidate 35.173950 ms, a 0.173775 ms / 0.491616% reduction.
The CSV summary retains the inherited field names `hidden_group` and
`hidden_median_ms`; here `all` means candidate materials on all home canopy groups,
not hidden vegetation. No vegetation was hidden. Baseline drift was 0.343304%. Draw-call count did not change. The base pass accounts
for most of this small difference. No useful broad improvement or VR result is claimed.

Do not introduce six production variants for this marginal result. The finite timer
restored the original bindings and settings. The native helper reloaded the unchanged
625-actor production map, verified the full world, and closed editor PID9136.
The six compiled trial assets remain unassigned for reproducibility. No new package
was needed because the production world and original materials were unchanged.

`preservation.json` verifies map, package receipt, both launchers, six original root
materials, trial packages, and the 19 tracked / 31 external unrelated files.
`native-evidence.zip` retains the editor receipt and log; the three raw CSVs and
native PNGs remain beside this review. Full AAA, input-driven journey and headset
acceptance remain open.

Next: stop the root/bounds/cutoff trial family. Localize the remaining canopy cost
along the actual packaged approach before selecting a larger geometry/leaf-shader
change. Preserve artwork; do not restart rejected forced-LOD or visibility cuts.
