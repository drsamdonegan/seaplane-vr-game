"""Retain the qualified twelve natural crowns in a complete versioned canopy source."""
from pathlib import Path
import copy
import hashlib
import itertools
import json

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
def read(p): return json.loads(p.read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v): p.write_text(json.dumps(v,indent=2)+'\n')


def main():
    previous = ROOT/'artifacts/islands/island_02/canopy-v006'
    old = read(previous/'manifest.json')
    p = read(previous/'authoring-config.json')
    crown = ROOT/'artifacts/islands/island_02/crown-prototype-v002'
    cr = read(crown/'manifest.json')
    source = crown/'DriftwoodCove_DenseCrown.blend'
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve() == Path(old['source']).resolve()
    assert sha(Path(old['source'])) == old['source_sha256'] and sha(source) == cr['blend_sha256']
    assert len(bpy.data.objects) == 840 and old['count'] == 822
    native = read(ROOT/'scripts/game/new_island_crown_native_v2.json')
    runtime = read(ROOT/native['runtime_review_config'])
    for name in ('MOTION_BASELINE','MOTION_CANDIDATE','COST_CLOSE','COST_AERIAL'):
        out = Path('D:/SeaplaneVR-Authoring/new-island/art-native')/runtime['runs'][name]
        r = read(out/'result.json')
        assert r['result'] == 'TREE_RUNTIME_RESTORED' and not r['restore_errors']
        if name.startswith('COST_'): assert read(out/'performance.json')['changed_instances'] == 12
    out = ROOT/'artifacts/islands/island_02/canopy-v007'
    assert not out.exists()
    prototype = 'SM_Veg_broadleaf_a_00'
    rows = [r for r in old['placements'] if r['prototype'] == prototype]
    assert len(rows) == 12
    targets = {'Island02_Tree_%04d'%r['id'] for r in rows}
    before = {o.name:dict(matrix=[list(v) for v in o.matrix_world],data=o.data.name,
                         hidden=o.hide_render,viewport=o.hide_viewport,props=dict(o.items())) for o in bpy.data.objects}
    with bpy.data.libraries.load(str(source),link=False) as (available,loaded):
        assert 'SM_Island02_Crown_A' in available.objects
        loaded.objects = ['SM_Island02_Crown_A']
    donor = loaded.objects[0]
    donor.data.calc_loop_triangles()
    assert len(donor.data.loop_triangles) == cr['lods'][0]['triangles']
    assert list(donor.location) == [0,0,0] and list(donor.scale) == [1,1,1]
    proto = next(r for r in p['prototypes'] if r['name'] == prototype)
    mesh_path = native['native_directory']+'/SM_Island02_Crown_A.SM_Island02_Crown_A'
    lo = [min(r['bounds_unreal_cm'][0][i] for r in cr['lods']) for i in range(3)]
    hi = [max(r['bounds_unreal_cm'][1][i] for r in cr['lods']) for i in range(3)]
    assert all(proto['bounds_cm'][0][i] <= lo[i] <= hi[i] <= proto['bounds_cm'][1][i] for i in range(3))
    materials = [native['native_directory']+'/M_Island02_'+role for role in ('ClusterBark','IndividualLeaves','ClusterBranches')]
    p['direct_materials'] = {path:runtime['prototype_packages'][path.rsplit('/',1)[1]+'.uasset'] for path in materials}
    p['additional_tree_sources'] = {source.relative_to(ROOT).as_posix():cr['blend_sha256']}
    proto.update(mesh=mesh_path,mesh_sha256=runtime['prototype_packages']['SM_Island02_Crown_A.uasset'],
                 bounds_cm=[lo,hi],triangles=[r['triangles'] for r in cr['lods']],
                 screen_sizes=native['lod_screen_sizes'],materials=materials,override_material_count=4)
    # The native bounds correction is metadata only. Reproduction must bind the
    # corrected package while retaining the exact source geometry and placement.
    adjustment_path=ROOT/'scripts/game/new_island_canopy_bounds_v1.json'
    if adjustment_path.exists():
        adjustment=read(adjustment_path)
        assert adjustment['mesh']==mesh_path and adjustment['before_sha256']==proto['mesh_sha256']
        package=ROOT/'unreal/SeaplaneVR/Content'/(mesh_path.split('.')[0][6:]+'.uasset')
        assert sha(package)==adjustment['after_sha256']
        proto['mesh_sha256']=adjustment['after_sha256']
        proto['native_bounds_adjustment']=adjustment
    p.update(revision=7,source_directory=out.relative_to(ROOT).as_posix(),
             intent='Retain twelve qualified natural crowns; all 822 poses, other 810 plants and V11 terrain preserved.')
    p['retained_pilot'] = dict(prototype=prototype,instances=12,previous_config='new_island_canopy_v6.json',
        previous_source_sha256=old['source_sha256'],source_sha256=cr['blend_sha256'],
        review_runs=runtime['runs'],expected_map_sha256='4957c8170d7b343b19776d979a8b7620c1db57e827b141afb25933a8ccf7e965')
    report = copy.deepcopy(old)
    for row in report['placements']:
        name = 'Island02_Tree_%04d'%row['id']
        if name not in targets: continue
        o = bpy.data.objects[name]
        o.data = donor.data
        o['native_prototype'] = mesh_path
        points = [o.matrix_world@Vector((x/100,-y/100,z/100))
                  for x,y,z in itertools.product(*zip(lo,hi))]
        points = [[v.x,-v.y,v.z] for v in points]
        row['bounds_m'] = [[min(v[i] for v in points) for i in range(3)],
                           [max(v[i] for v in points) for i in range(3)]]
        row['radius_m'] = max((hi[i]-lo[i])/200*row['scale'][i] for i in (0,1))
        assert not any(all(row['bounds_m'][0][i] <= q['high'][i] and row['bounds_m'][1][i] >= q['low'][i]
                          for i in range(3)) for q in p['protected_prisms_m'])
    bpy.data.objects.remove(donor,do_unlink=True)
    for image in bpy.data.images:
        if image.source == 'FILE' and image.filepath:
            image.filepath = str(Path(bpy.path.abspath(image.filepath)).resolve())
            assert Path(image.filepath).is_file(), image.filepath
    assert len(bpy.data.objects) == 840
    out.mkdir(parents=True)
    write(out/'authoring-config.json',p)
    write(ROOT/'scripts/game/new_island_canopy_v7.json',p)
    report.update(source=str(out/p['blend_name']),config_sha256=sha(out/'authoring-config.json'),
                  author_sha256=sha(Path(__file__)),previous_source_sha256=old['source_sha256'],
                  scope=p['intent'],retained_pilot=p['retained_pilot'])
    bpy.ops.wm.save_as_mainfile(filepath=report['source'],compress=True)
    bpy.ops.wm.open_mainfile(filepath=report['source'],use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and set(before) == set(bpy.data.objects.keys())
    for name,prior in before.items():
        o = bpy.data.objects[name]
        assert [list(v) for v in o.matrix_world] == prior['matrix']
        assert o.hide_render == prior['hidden'] and o.hide_viewport == prior['viewport']
        if name not in targets:
            assert o.data.name == prior['data'] and dict(o.items()) == prior['props']
        else:
            assert o['native_prototype'] == mesh_path and len(o.data.loop_triangles) in (0,cr['lods'][0]['triangles'])
    report['source_sha256'] = sha(Path(report['source']))
    write(out/'manifest.json',report)
    result = dict(result='CANOPY_RETAINED_PILOT_SOURCE_PASS',source_sha256=report['source_sha256'],
                  changed_mesh_instances=12,unchanged_poses=822,unchanged_other_plants=810,unchanged_terrain_objects=18)
    write(out/'pilot-verification.json',result)
    return result
