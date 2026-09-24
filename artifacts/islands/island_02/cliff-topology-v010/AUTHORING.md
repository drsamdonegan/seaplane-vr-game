# Topology010 authoring lineage

**Rejected native material experiment.** No map010 was saved or retained. The shoulder
rock-role assignment created conspicuous soil polygons; the whole-ground limestone
override made the rim uniformly pale. See `native-rejection.json`. Source011 preserves
this geometry and corrects shoulder role/UVs. Resume the accepted version in GAME-STATE.
The native10 checkpoint/finalize-docs helpers were prepared before this rejection and
were never executed. They assume a retained map010 and must not be used. The native11
checkpoint archives both the rejected10 evidence and retained11 result.

The saved `.blend`, `source-manifest.json` and `source-readback.json` identify this rejected
source. Do not rerun completed controls or overwrite it. Parent is topology009, SHA
`7721d3209215ee053102ea277ae5ce39f27988ef564a79479f2a13ab36c18628`.

The final candidate was authored through Blender MCP in two parts:

1. `attempt1-rock-only/candidate.npz` contains the connected upper-rock patch authored by
   the archived prototype. Its one-loop domain and executed helper are retained. This
   was visually insufficient alone and was never imported as a separate native asset.
2. `prototype-shoulder.py` takes that exact candidate and refines only the originally
   smooth, exposed ground shoulder using its original 3D triangles. All support fans
   and original outside faces remain exact. The result is the main `candidate.npz`.

Main `crest-domain.json` is the expanded radial diagnostic, which has crossed boundaries
and was rejected. It is not the authoring domain for the final shoulder. `prototype.py`
is retained reference code for the first approach; the final authoring entry is
`prototype-shoulder.py`. No tilted or crossed chart was used for the shoulder.

`preview.py` builds temporary comparisons; `check-geometry.py` and `check-roots.py` record
their finite scope. `save-source.py` saved/reopened the qualified scene and preserves
the eight-degree normal limit. `export-source.py` exported the exact source plus native
expectations. `verify-native.py` checks the imported mesh arrays independently.

Raw executed controls, endpoint receipts, native arrays and editor logs are archived by
the audit checkpoint. `GAME-STATE.md` owns the next action and current authoring owner.
The predecessor source and map remain rollback. This revision is a working art study;
it does not establish full AAA quality, runtime performance or packaged delivery.
