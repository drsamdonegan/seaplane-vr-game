"""Independent post-reopen validation of actual terrain and all plant roots."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def run():
    report=json.loads((H/'manifest.json').read_text());source=H/'DriftwoodCove_LagoonShape.blend'
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    assert hashlib.sha256(source.read_bytes()).hexdigest()==report['source_sha256']
    G=runpy.run_path(str(H.parent/'massing-v033/author-qualified-source.py'));a=G['array'];saved=json.loads((H/'source-readback.json').read_text())
    cache={};actual={};trees=[]
    for o in bpy.data.objects:
        key=o.data.as_pointer()
        if key not in cache:cache[key]=G['signature'](o)
        actual[o.name]=dict(cache[key],matrix=[list(x) for x in o.matrix_world])
        if o.name.startswith('SM_Island02_'):
            d=np.load(H/(o.name+'.npz'))
            assert np.array_equal(a(o.data.vertices,'co',3,np.float32),d['blender_vertices_m'])
            assert np.array_equal(a(o.data.loops,'vertex_index',1,np.int32).reshape(-1,3),d['triangles'])
            trees.append((o.name,BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())))
    assert json.loads(json.dumps(actual))==saved and len(trees)==18 and len(actual)==840
    def ground(x,y):
        hits=[]
        for name,t in trees:
            p,n,f,d=t.ray_cast(Vector((x,-y,110)),Vector((0,0,-1)),150)
            if p is not None:hits.append((p.z,n.z,name))
        return max(hits) if hits else None
    plants=json.loads((H/'plant-manifest.json').read_text());base=json.loads((H.parent/'canopy-v024/manifest.json').read_text())
    cp=json.loads((H.parent/'canopy-v024/authoring-config.json').read_text());q=cp['distribution'];roots=[];fail=[]
    assert plants['source_sha256']==report['source_sha256'] and plants['count']==822 and plants['counts']==base['counts']
    for row in plants['placements']:
        o=bpy.data.objects['Island02_Tree_%04d'%row['id']];loc=np.array(o.location)*[1,-1,1]
        assert np.max(abs(loc-row['location_m']))<.0001 and np.max(abs(np.array(o.scale)-row['scale']))<1e-6
        x,y,z=row['location_m'];hit=ground(x,y);feet=[ground(x+a,y+b) for a,b in ((.3,0),(-.3,0),(0,.3),(0,-.3))]
        relief=max(t[0] for t in feet)-min(t[0] for t in feet) if all(feet) else None
        good=bool(hit and all(feet) and hit[0]>=q['minimum_height_m'] and hit[1]>=q['minimum_normal_z'] and abs(hit[0]-row['ground_z_m'])<.0001 and relief<=q['maximum_root_relief_m'])
        r=dict(id=row['id'],hit=hit,height_error_m=hit[0]-row['ground_z_m'] if hit else None,root_relief_m=relief,passed=good);roots.append(r)
        if not good:fail.append(r)
        assert not any(all(row['bounds_m'][0][k]<=p['high'][k] and row['bounds_m'][1][k]>=p['low'][k] for k in range(3)) for p in cp['protected_prisms_m'])
    r=dict(result='LAGOON_SHAPE_SAVED_SOURCE_ROOT_REVIEW',source_sha256=report['source_sha256'],objects=840,root_count=len(roots),failed_roots=fail,roots=roots,declared_plant_changes=report['plant_changes'],all_source_signatures_exact=True)
    (H/'source-scope-root-review.json').write_text(json.dumps(r,indent=2)+'\n');assert not fail
    return {k:v for k,v in r.items() if k!='roots'}
