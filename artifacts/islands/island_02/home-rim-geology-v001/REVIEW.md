# H216 — exposed upper home coast

NI-D15: both islands environment art, no flight testing. Previous goal turn was
PROGRESS, checkpoint eae0ac6292d9abd527592160f12fe4478a24ef64 (H215 delivered).

Fresh native `before-rim_coast`, `before-root_outer_wide` and `before-rim_top`
views were personally inspected against compact-arch reference photo4. The
plateau's exposed outer skin has much coarser geometry than the lower coast:
sample median face area 2.61m2 versus 0.029m2. Rounded lobes, folded creases and
abrupt soil transitions remain visible. The live 677-actor world matched H215.

The initial native inspection failed on a null mesh field. The corrected INSPECT
continued the same read-only session. Editor396 wrote its close receipt and
exited zero; the MCP connection ended during shutdown. No native assets changed.

Blender15776 owns the current versioned source study. Original source
HomeRimContinuous02.blend remains exact. The first three source revisions are
saved/reopened studies, not accepted art:

- Source01 adds radial profile shaping, measured relief and analytic strata.
  Four clay views inspected: serrated grooves and pinched faces; rejected.
- Source02 uses surface-normal shaping and finer0.3m resolution. Two new
  candidate clay views inspected, with byte-identical prior views: broad shape
  improves, but regular cut bands and pinches persist; rejected.
- Source03 makes analytic bedding continuous. Two new candidate clay views
  inspected, with the same prior comparison: the repeated layer pattern remains
  conspicuous and does not meet the reference-led goal; rejected.

Source04 is a distinct revision: wider exposed skin selection (6,804 original
faces / 12,052m2), constrained surface relaxation of old folds, measured limestone
relief from the existing coastal source, and no analytic bedding/fracture carving
in the displacement. Preserve536shared perimeter vertices, adjoining unselected
surfaces and2.8m support regions around all3,785current home tree roots.
Its visual review is pending; do not export/import it on a numerical pass alone.

The current game and launchers remain H215. Source inspection, clay rendering and
geometry checks are environment work, not flight tests or whole-goal acceptance.

Source04 clay reviewed: pinches and inflated forms persist; rejected. Source05
widens the selection and relaxes the coarse surface before subdivision. Two clay
views reviewed: diagonal creases and stretched faces remain; rejected. Source05
`wooded_faces_exact` means only unselected original faces; it is not blanket canopy
support acceptance. No native import of these studies occurred.

Source06 reconstructs the outer band with a constrained coastal chart instead of
displacing folded triangles. Exact source vertices are retained; removed rock faces
are replaced between the actual upper cut and lower coast. New rock receives a
separate material slot. 306,693 total triangles, 86,712 new rock triangles. Source
saved/reopened; clay review running. Root contacts and cut boundaries still require
review before production adoption. All native assets remain H215.

Sources06..09 were personally reviewed in two clay cameras each and rejected:
06 joins incorrectly ordered angle-sorted lower points, making holes;07 actual
edge order fixes the border but independent arclength alignment stretches it;
08 monotone angular alignment leaves vertical folds;09 smoothing the middle
still exposes the old jagged join. No study has entered Unreal.

Source10 extends the reconstruction to a clean18m cut in the lower coast, keeping
original coast below it. Both source meshes now change, so the single-mesh native
draft and export helper must be extended before use. Root/tree contact review
remains necessary. Current playable delivery is still H215.

Sources11/12: two clay11 views and three native trial12 views personally inspected.
The broad upper face improves, but rim_top shows torn/angular soil joins and
several trees lose support. Native12 rejected, restored exact H215 world and
removed the two trial meshes. No native save or launcher change. Source14 revises
the top contour instead of preserving its self-overlapping lip.

Sources15 and16: three clay views each inspected. Source16 replaces 1,052,960
strip faces with118,088faces by stitching unequal boundaries to regular interior
rings. Source17 removes unused vertices only (338,069upper/573,061lower faces).
Three native trial17 views inspected, then ten roots17 final views. The lip is
more continuous and93unsupported/changed-support tree positions are corrected.
Three added close views inspect the largest outer corrections.96static cliff
contacts PASS (max0.004476cm error). This is an accepted incremental improvement,
not whole AAA approval. Thin angular crest facets and too-uniform bedding remain;
both-island beach/water angular joins are the next priority. No flight testing.

Delivery complete: home-rim-geology-1 build and finalized archive integrity PASS. All six delivered-* packaged images personally inspected. Upper home rock and reseated trees persist; both lagoon compositions remain. Native/runtime owners closed; runtime exited0. Both launchers selected the fresh archive. Closure audit passes94original assets and20protected files (19unrelated plus dispatcher). Whole NI-AAA remains incomplete; no flight tests or headset/performance approval.
