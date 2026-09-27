# Home limestone coast: joined surface and native integration

NI-D15: environment art on both islands; no flight testing. This revision improves
the larger island's eastern outer coast using the smaller island's measured limestone
relief. It is an art increment, not final AAA or headset/performance acceptance.

The earlier H199 detail stopped short of the real shore and rim. `join.py` retains a
strip of the original mesh and joins the detailed interior to its cut loops. All
1,092 original boundary edges are preserved. The first flat collar produced large
triangular facets and was rejected; preserving the original collar alone still left
pinches. `fair_collar.py` refines and relaxes that band with exact boundary/core locks
and protection against collapsed or flipped triangles. The final Blender source is
`HomeEastGeology.blend`; `HomeEastCollision.blend` contains the render and both matching
collision surfaces. Rejected studies remain local under `flat-collar` and
`retained-collar`, with hashes recorded in the local source manifest.

Actual Unreal coast, close and aerial comparisons show finer, less bulky lower rock
layers. The prior shoreline gap is closed in the reviewed views. The inherited upper
rim still has some coarse folds/creases; this is not a claim that every cliff defect
is fixed. The saved material remains the home adaptation of the accepted island style.
The existing water, foliage, small island and gameplay code are unchanged this revision.

The render asset has five levels: 787,088 / 314,836 / 118,063 / 39,355 / 11,806 triangles.
The middle and far levels were reviewed in actual native views. Full query and physical
collision surfaces replace precisely the 17,542 old above-water faces. Their respective
remaining submerged/cap surfaces are retained; maximum Blender coordinate roundoff is
0.0000188 m. Both surfaces match the new render exactly in source. Twenty-four static
native rays agree with source reference points within 0.000792 cm. These are scoped
contact checks, not flight tests or full collision/performance qualification.

Saved map delta: nine old render components hidden, four old collision components
disabled, and three new actors (render/query/physical). All other observed world fields
are exact. Unreal derives `Custom` profiles on the four disabled old components; their
response channels remain exact. The first save/reopen caught the newly spawned visual
mesh reverting to `BlockAll`; explicitly assigning `NoCollision` corrected it. The
second save/reopen matches exactly, with 677 actors. See `saved-manifest.json` and
`aaa200-integration-save2.json`.

Early captures used invalid underscored pose run IDs, so the pose calls failed. Their
CaptureViewport calls did use explicit camera transforms, but editor overlays remained.
The helper now validates pose results and uses valid IDs. `persisted-*` are clean
post-save captures and were inspected directly.

Native import/build warnings include nearly-zero tangents/bi-normals and large collision
meshes. The current rock material uses world-space normals. Navigation export reports
33 fewer triangles than each source collision mesh; the contact samples pass, but
this is not an exhaustive physics-cooking or performance qualification.

Reproduction uses serial official Blender and Unreal MCP, with explicit source hashes,
raw-centimetre exports and inspected owner guards. Archived native owner guards are
closed after use. Read GAME-STATE for current ownership and delivery; do not blindly
rerun `OPEN` or overwrite the already saved native assets. Authoring and export results,
source/native baselines, rejected attempts, save failures and actual view evidence are
retained so the next iteration can continue without rediscovering the seams.

The current playable build is `home-limestone-beauty-1`. BuildCookRun and complete
source/cook/stage/archive checks pass; 595 direct scene assets are present in the cook.
Six actual packaged scenery PNGs were inspected: home water, coast, close coast and
aerial, plus small-island aerial and beach. The close east coast retains finer layers
and continuous visible shoreline; the coarse upper forms remain. The home inner wall
also needs broader-form refinement. The small island retains its current environment.
The home canopy still disappears at long range in the small-island aerial background.
These are art findings, not user acceptance or performance qualification.

Scenery-only process 17832 exited normally with code 0; all six static camera commands
succeeded. No aircraft inputs or flight tests were used. Both existing launchers now
select `D:/SeaplaneVR-Builds/home-limestone-beauty-1/archive/Windows`. All nineteen
unrelated source/config/log files match their preserved pre-build hashes; generated
cooker/editor logs were retained before restoring the originals. All native owners are
closed and the temporary dispatcher is restored. `delivery.json`, `cook-verification.json`,
`runtime-verification.json` and `visual-review.json` record this incremental delivery.

The three native meshes under `HomeGeology_V3Trial` are production-bound despite the
folder's historical name. Do not remove them as unused trials. The two production
Blender sources are versioned; generated FBX and rejected/intermediate studies remain
locally on D with manifest hashes. The overall two-island AAA goal remains incomplete.
