"""Independent saved-source scope and approved root support check through Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def run():
    source=H/'DriftwoodCove_CliffCage.blend';q=json.loads((H/'manifest.json').read_text())
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    assert hashlib.sha256(source.read_bytes()).hexdigest()==q['source_sha256']
    G=runpy.run_path(str(H.parent/'massing-v035/author-qualified-source.py'));cache={};now={}
    for o in bpy.data.objects:
        key=o.data.as_pointer()
        if key not in cache:cache[key]=G['signature'](o)
        now[o.name]=dict(cache[key],matrix=[list(r) for r in o.matrix_world])
    now=json.loads(json.dumps(now))
    before=json.loads((H/'source-before.json').read_text());expected=json.loads((H/'source-readback.json').read_text());assert now==expected
    assert sorted(before)==sorted(now) and len(now)==840
    assert all(before[n]['matrix']==now[n]['matrix'] for n in now)
    assert all(before[n]==now[n] for n in now if n.startswith('Island02_Tree_'))
    changed=[n for n in now if now[n]!=before[n]]
    assert sorted(changed)==sorted(r['name'] for r in q['records'] if r.get('changed',True))
    trees=[(o.name,BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())) for o in bpy.data.objects if o.name.startswith('SM_Island02_')]
    def ground(x,y):
        hits=[]
        for name,tree in trees:
            p,n,f,d=tree.ray_cast(Vector((x,-y,110)),Vector((0,0,-1)),150)
            if p is not None:hits.append((p.z,n.z,name))
        return max(hits) if hits else None
    plants=json.loads((H.parent/'canopy-v026/manifest.json').read_text());cp=json.loads((H.parent/'canopy-v026/authoring-config.json').read_text())['distribution'];roots=[]
    for row in plants['placements']:
        o=bpy.data.objects['Island02_Tree_%04d'%row['id']];loc=np.array(o.location)*[1,-1,1]
        assert np.max(abs(loc-row['location_m']))<.0001
        x,y,z=loc;hit=ground(x,y);feet=[ground(x+a,y+b) for a,b in ((.3,0),(-.3,0),(0,.3),(0,-.3))]
        relief=max(t[0] for t in feet)-min(t[0] for t in feet) if all(feet) else None
        good=bool(hit and all(feet) and hit[0]>=cp['minimum_height_m'] and hit[1]>=cp['minimum_normal_z'] and abs(hit[0]-row['ground_z_m'])<.0001 and relief<=cp['maximum_root_relief_m'])
        roots.append(dict(id=row['id'],hit=hit,root_relief_m=relief,passed=good))
    failed=[r for r in roots if not r['passed']]
    if failed:(H/'source-root-failure.json').write_text(json.dumps(dict(source_sha256=q['source_sha256'],failed_roots=failed,roots=roots),indent=2)+'\n')
    assert len(roots)==822 and not failed
    result=dict(result='CLIFF_RELIEF_SOURCE_SCOPE_ROOTS_PASS',source_sha256=q['source_sha256'],root_count=822,failed_roots=failed,roots=roots,changed_meshes=changed,all822_plants_exact=True,all840_poses_exact=True,source_reopened_exact=True)
    (H/'source-scope-root-review.json').write_text(json.dumps(result,indent=2)+'\n')
    return {k:v for k,v in result.items() if k!='roots'}
