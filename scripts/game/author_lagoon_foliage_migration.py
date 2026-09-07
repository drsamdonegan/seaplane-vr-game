"""Blender MCP: carry roots with their original ground triangle, retaining embed depth."""
from pathlib import Path
import json,gzip,hashlib,importlib.util
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2]
def main():
    p=json.loads((ROOT/'scripts/game/navigation_profiles/lagoon_steepening_v1.json').read_text());out=ROOT/p['source_directory']
    assert Path(bpy.data.filepath)==out/'LagoonReshape.blend'
    spec=importlib.util.spec_from_file_location('_root_field',ROOT/'scripts/game/lagoon_reshape_field.py');F=importlib.util.module_from_spec(spec);spec.loader.exec_module(F)
    nav=json.loads((ROOT/'scripts/game/navigation_profiles/island_nav_runtime_v1.json').read_text());vertices=[];faces=[]
    for name,row in nav['assets'].items():
        if row['role']!='render' or row.get('moving_with_gangway'):continue
        a=np.load(ROOT/'artifacts/navigation/island-nav-900x30-runtime-v1'/row['lods'][0]['arrays']);offset=len(vertices);vertices.extend(a['verts'].tolist());faces.extend((a['faces']+offset).tolist())
    v=np.asarray(vertices);w=F.points(p,v);faces=np.asarray(faces);tree=BVHTree.FromPolygons(vertices,faces.tolist(),all_triangles=True)
    baseline=ROOT/'gates/mcp/ef6-pier-fresh/result.json';baseline_world=out/'baseline-world.json.gz'
    world=json.loads(gzip.decompress(baseline_world.read_bytes())) if baseline_world.exists() else json.loads(baseline.read_text())['after'];rows=[];errors=[]
    def move(pose,identity):
        xyz=np.asarray(pose[:3])*[.01,-.01,.01];candidate=np.asarray(F.point(p,xyz))
        if np.linalg.norm(candidate-xyz)<.001:return None
        hit,normal,index,distance=tree.ray_cast(Vector((xyz[0],xyz[1],xyz[2]+3)),Vector((0,0,-1)),6)
        if hit is None:errors.append({'identity':identity,'root_blender_m':xyz.tolist(),'reason':'No original ground within 3m'});return None
        tri=v[faces[index]];xy=tri[:,:2];bary=np.linalg.solve(np.vstack([xy.T,np.ones(3)]),np.array([hit.x,hit.y,1]))
        assert bary.min()>-.001 and bary.max()<1.001
        new=bary@w[faces[index]];new[2]+=xyz[2]-hit.z
        return {'before':pose,'position_cm':(new*[100,-100,100]).tolist(),'ground_before_m':list(hit),'ground_after_m':(bary@w[faces[index]]).tolist(),'root_embed_m':float(xyz[2]-hit.z)}
    for path,a in world['actors'].items():
        for cp,c in a.get('components',{}).items():
            if c.get('observable_render_eligible') and 'instance_local_transforms' in c:
                assert c['world_transform']==[0,0,0,0,0,0,1,1,1,1]
                instances=[]
                for i,t in enumerate(c['instance_local_transforms']):
                    row=move(t,cp+':'+str(i))
                    if row:instances.append(dict(index=i,**row))
                rows.append({'component':cp,'actor':path,'count':c['instance_count'],'instances':instances})
        if a['label'].startswith('EF4_Coastal_'):
            row=move(a['transform'],path)
            if row:rows.append(dict(actor=path,**row))
    if not baseline_world.exists():baseline_world.write_bytes(gzip.compress(json.dumps(world,separators=(',',':')).encode(),mtime=0))
    result={'result':'ROOT_MIGRATION_PREPARED' if not errors else 'ROOT_MIGRATION_HAS_MISSES','baseline_receipt':str(baseline.relative_to(ROOT)),'baseline_sha256':hashlib.sha256(baseline.read_bytes()).hexdigest() if baseline.exists() else None,'baseline_world':baseline_world.relative_to(ROOT).as_posix(),'baseline_world_sha256':hashlib.sha256(baseline_world.read_bytes()).hexdigest(),'rows':rows,'misses':errors,'scene_unchanged':True}
    (out/'foliage-migration.json').write_text(json.dumps(result,indent=2)+'\n')
    return {'result':result['result'],'components':sum('component' in r for r in rows),'instances_moved':sum(len(r.get('instances',[])) for r in rows),'actors_moved':sum('component' not in r for r in rows),'misses':len(errors),'receipt':str(out/'foliage-migration.json')}
