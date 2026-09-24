"""Adapt the previously used finite diagnostics to two reversible mesh swaps."""
from pathlib import Path
import ast
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;OLD=H.with_name('shoreline-cove-v002')
s=(OLD/'cost-motion-runner.py').read_text()
# Keep the finite callback, watchdog and full restoration contract; remove the old
# standalone material entry point. The new wrapper inspects the owned V10 preview.
a=s.index('def main(mode, run_id):');b=s.index('def start(mode, run_id,',a);s=s[:a]+s[b:]
for old,new in [("'_seaplane_shore_cost_motion'","'_seaplane_cliff_relief10_cost_motion'"),("'corrected'","'candidate'"),("'previous'","'baseline'"),('materials','meshes'),('All existing material assets required','All existing mesh assets required'),('material_order=order','geometry_order=order'),('temporary_material_assignments_only','temporary_mesh_assignments_only'),('material=name','geometry=name'),('motion_material','motion_geometry'),("'SHORE_DIAGNOSTIC_PASS'","'CLIFF_DIAGNOSTIC_PASS'")]:s=s.replace(old,new)
s=s.replace("            c.set_material(row['slot'],meshes[path])\n            S.require(c.get_material(row['slot']).get_path_name()==path,'Exact per-slot material readback')", "            overrides=list(c.get_editor_property('override_materials'))\n            if c.static_mesh.get_path_name()!=path:S.require(c.set_static_mesh(meshes[path]),'Assign owned diagnostic mesh')\n            c.set_editor_property('override_materials',overrides)\n            S.require(c.static_mesh.get_path_name()==path,'Exact diagnostic mesh readback')")
assert 'set_material' not in s and 'get_material' not in s
ast.parse(s);(H/'cost-motion-runner.py').write_text(s)
s=(OLD/'analyze-cost.py').read_text().replace('aaa04-cove2-cost-','aaa03-relief10-cost-').replace('SHORE_DIAGNOSTIC_PASS','CLIFF_DIAGNOSTIC_PASS').replace("['material']","['geometry']").replace("['material_meanings']","['geometry_meanings']").replace("'previous'","'candidate'").replace("'corrected'","'baseline'")
ast.parse(s);(H/'analyze-cost.py').write_text(s)
s=(ROOT/'gates/mcp/aaa04-shore-cove-native-2/capture-motion.ps1').read_text().replace('ART_ROCK_PATCH_SHORE_COVE2_RUNTIME_','ART_ROCK_PATCH_RELIEF10_RUNTIME_')
(ROOT/'gates/mcp/aaa03-cliff-relief-native-10/capture-motion.ps1').write_text(s)
print('Finite reversible V10 mesh cost/motion diagnostics prepared.')
