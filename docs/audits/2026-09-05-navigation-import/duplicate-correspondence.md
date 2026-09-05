# Lower-LOD overlapping faces and import correspondence

The complete frozen source scan covers 107 assets / 176 LOD files and finds 129
duplicate-position triangle pairs in 27 lower LODs of ten render assets. They are
Cave_L/R, OuterCliff_F_L/F_R/L/R/Rear_L/Rear_R and Plateau_L/R. No LOD0, dock or
COLQ/COLV surface has this ambiguity. Maximum multiplicity is two.

Actual `nav-full-09` contains 15 cave pairs, `nav-full-11` contains 102 cliff
pairs and `nav-full-12` contains 12 Plateau pairs. All 129 pairs have opposite
winding. For both native MeshDescription and
render streams, each pair has exactly one bijection preserving positions, actual
serialized FBX corner normals, UV0/UV1, quantized MASKS RGBA and winding within the
existing tolerances. This is a source overlap, not loss of imported triangles.

The focused verifier change retains both triangles and their multiplicity. It
resolves only opposite-winding pairs, requiring a unique complete-attribute match
before applying all original checks. It refuses same-winding duplicates, groups
larger than two, absent serialized normals, ambiguous assignments, lost/cloned
sides, or any attribute corruption. Existing nonduplicate output rows are
unchanged. Duplicate rows add their matched pair count and
`source_overlap_quality_accepted: false`.

Thirty host controls pass, including ten focused duplicate-pair controls. Using
the unchanged actual native receipts and current package/binary hashes, the new
verifier reports `PASS_SCOPED_IMPORT_CORRESPONDENCE` for both batches09 and11
(eight assets each). There was no engine call, native/source asset edit or face
deletion in this correction. Reuse the saved native receipts with the normal
`verify_navigation_import.py` command; retain each output separately.

These checks establish faithful import. They do not approve the overlapping
source surfaces visually, replace LOD appearance/performance checks, or establish
navigation, flight or PSVR2 acceptance. All outputs keep
`acceptance_eligible: false`.

The source inventory is retained in `nav-source-duplicate-inventory.json`.
`nav-full-{09,11,12}-duplicate-classification.json` retain each source pair's
original triangle/vertex indices, area, source winding, UV/normal differences,
both native candidate matrices, their unique assignments and source/raw binary
hashes. `nav-full-{09,11}-correspondence.json` retain the initial corrected host
results; the main owner produces the canonical current results.

Reproduce the source inventory or an explicit native classification from R/G:

```powershell
python docs/audits/2026-09-05-navigation-import/check_duplicate_triangles.py --project C:/Users/User/Desktop/seaplane-vr-game --output <new-source-inventory.json>
python docs/audits/2026-09-05-navigation-import/check_duplicate_triangles.py --project C:/Users/User/Desktop/seaplane-vr-game --run-id nav-full-12 --output <new-classification.json>
```

The collector refuses an existing output and never mutates source, native files,
packages or the engine. Its classification is diagnostic evidence only; the
normal correspondence verifier remains the accepting host consumer.
