"""Rebuild internal sector closures using their concave boundary, preserving surface vertices."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy,os
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
    q=json.loads((OUT/'config.json').read_text());parent=ROOT/q['parent'];target=OUT/q['candidate']
    assert not target.exists() and Path(bpy.data.filepath).resolve()==parent.resolve() and not bpy.data.is_dirty and sha(parent)==q['parent_sha256']
    G=runpy.run_path(str(ROOT/'artifacts/islands/island_02/massing-v030/author-qualified-source.py'))
    def snapshot():
        cache={};rows={}
        for o in bpy.data.objects:
            key=o.data.as_pointer()
            if key not in cache:cache[key]=G['signature'](o)
            rows[o.name]=dict(cache[key],matrix=[list(r) for r in o.matrix_world])
        return rows
    before=snapshot();assert len(before)==840 and sum(n.startswith('Island02_Tree_') for n in before)==822
    changes=[];rebuild=runpy.run_path(str(OUT/'repair-bank-caps.py'))['rebuild']
    for sector in q['sectors']:
        name=f'SM_Island02_Sector_{sector:02d}';o=bpy.data.objects[name]
        v=G['array'](o.data.vertices,'co',3,np.float32)
        old=np.load(ROOT/'artifacts/islands/island_02/massing-v030'/(name+'.npz'))
        assert np.array_equal(v,old['blender_vertices_m'])
        columns=[144] if sector==0 else [0] if sector==15 else [0,144]
        detail=rebuild(o,v,v,q['centre_xy_m'],columns)
        assert np.array_equal(G['array'](o.data.vertices,'co',3,np.float32),v)
        if detail['changed_cap_faces']:changes.append(dict(name=name,**detail))
    after=snapshot();names={x['name'] for x in changes}
    assert all(after[n]==r for n,r in before.items() if n not in names)
    assert all(after[n]['matrix']==r['matrix'] for n,r in before.items())
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and snapshot()==after and sha(parent)==q['parent_sha256']
    r=dict(result='SHORE_CLOSURES_SAVED_REOPENED',pid=os.getpid(),source_sha256=sha(target),parent_sha256=q['parent_sha256'],config_sha256=sha(OUT/'config.json'),changes=changes,all840_poses_exact=True,all822_plants_exact=True,all_exterior_topology_uv_materials_exact=True,all_vertices_exact=True,retained=False)
    (OUT/'manifest.json').write_text(json.dumps(r,indent=2)+'\n');(OUT/'source-readback.json').write_text(json.dumps(after,indent=2)+'\n')
    return dict(result=r['result'],meshes=len(changes),source_sha256=r['source_sha256'],all822_plants_exact=True,max_visible_normal_component_error=max(x['noncap_maximum_corner_normal_component_error'] for x in changes))
