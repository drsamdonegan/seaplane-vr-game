from pathlib import Path
import json
H=Path(__file__).parent;P=H.with_name('shore-integration-v001');R=Path('C:/Users/User/Desktop/seaplane-vr-game')
for name in ('motion.py','capture-motion.py'):
 (H/name).write_text((P/name).read_text().replace('SHORE_INTEGRATION1','SHELF_TRANSITION1'))
# Mesh triangles were accidentally reported as a per-section count during survey.
# Correct the metadata label; real section counts are in the native-array dump.
path=H/'inspection.json';q=json.loads(path.read_text());q['mesh_lod0_total_triangles']=2985174
for row in q['sections']:row.pop('triangles',None)
q['section_counts_note']='Sections list material roles only; actual per-section counts are in aaa33-fairing-candidate-dump-1/result.json.';path.write_text(json.dumps(q,indent=2)+'\n')
state=R/'docs/goals/GAME-STATE.md';s=state.read_text();a=s.index('Sole Blender15744 saved');b=s.index('Map4ef6a5f5...',a)
s=s[:a]+'''Blender15744 saved/reopened/exported ShelfFairing01 source31411975... and closed clean.
239vertices/572faces fairing;702normal faces.71of599stones reanchored,all172512vertices contact
checked. Protected7909objects, XY/topology/UV/colors and unaffected normals exact.
Sole Unreal924, controlaaa33-shelf-fairing-native-1, current unsaved candidate Fairing01.
FBX4c2b6852... imported; all2,985,174triangles exact, packed normals<0.39degree/UVexact;
4,891,157render colors pass. Dependent optical atlas468raw/392encoded pixels updated.
Native world593actors exact except terrain mesh/water copy/71vertical reef transforms.
36paired protected collision rays exact;100source shelf rays max error0.000821cm.
First collision finally asserted false on an idempotent mesh assignment; fixed predicate,
second proof passes, no unexplained scene change. First MCP discovery before server ready
failed transport; later normal discovery passed. Initial imported mesh compilation completed.
Close reef before/after inspected: stripe substantially reduced. Wider/moving review pending.
H=shelf-transition-v001; next finish wider/motion review, save/reopen if retained, then
package/delivery/commit. Production map and launchers still previous checkpoint.
''' + s[b:];state.write_text(s)
print('Review helpers and current state persisted')
