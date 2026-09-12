# Exposed ridge limestone continuity

Eleven original RearRidge renderers now use the existing saved CliffMaterialCost_V1/MI_PlateauLimestone material. This removes the conspicuous masonry-like strips beneath the trees while retaining the identical forest litter textures, 230cm mapping and slope/macro coverage. No material asset was duplicated or edited. Only the eleven production-map material bindings changed.

Pixel rays through native render geometry identify ridge owners241/142 at the visible upper strips, distinct from main cliff renderers353/354. The read-only survey exports27,164 ridge triangles. The first ownership analysis lacked these ridge surfaces; its no-hit results are retained alongside the corrected analysis. Other occluding world objects are excluded from this diagnostic; it is not gameplay collision evidence.

All four matching before/candidate/fresh views were inspected: beach-upper, lagoon-back, east-upper and west-upper. The first three show improved material continuity; west is essentially unchanged. Four of55 sparse motion frames were inspected (000/018/036/054). These are mono editor samples, not continuous footage, a played journey or stereo acceptance. Broad smooth cliff ledges, uneven relief, joins and canopy repetition remain below the brief's target.

Three paired RTX3070/D3D11/SM5 mono editor GPU deltas: lagoon-back +0.0471/+0.0824/+0.05785ms; beach-upper +0.153/+0.02975/+0.04765ms. Candidate totals23.8945–23.94215ms and12.28545–12.40515ms respectively. This is a small measured rendering cost, not proof of headset performance. Both original CSV sets are archived.

Save1184/fresh8216 PASS:529 actors/1683 packages, clean map `c54df226afb7956e3501e2a97f061d57500f7c361b78c86741ed2c709005727a`, zero unbuilt lighting interactions. Full-world comparisons protect all geometry, transforms, collision, contacts, water, marine instances and controls; all non-map package bytes remain identical. Both editors closed normally. The native controller can restore the original bindings during preview; the previous map is also retained in Git.

`evidence.zip` contains230 reopened/hash-verified entries,216540487 bytes, SHA256 `9f48daaa564f1e1133c7a19894b901efa1d34fb42c3788666defe00285028128`. See `index.json` for native receipts, original images, ownership data, profile and CSV provenance.

This change is saved but not yet packaged. Both launchers still select the verified lagoon-depth1-1 build, which includes source72/native44 and the continuous water gradients, wavelets, froth and995 marine instances. Next refine the broad soft cliff ledges and inspect actual Unreal before packaging the next combined candidate. FullAAA remains incomplete. Physical PSVR2 testing is user-reported complete; no new headset measurement is claimed.
