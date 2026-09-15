"""Blender MCP: first-hit contacts on the changed exposed rock for native collision checks."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
OUT=Path(__file__).parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
    source=OUT/'DriftwoodCove_LagoonComposition.blend';manifest=json.loads((OUT/'export-manifest.json').read_text())
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==manifest['source_sha256']
    trees=[(o.name,BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())) for o in bpy.data.objects if o.name.startswith('SM_Island02_')]
    assert len(trees)==18;rays=[]
    for row in manifest['meshes']:
        o=bpy.data.objects[row['name']];v=np.array([tuple(x.co) for x in o.data.vertices],np.float32);f=np.array([tuple(x.vertices) for x in o.data.polygons],np.int32)
        centres=v[f].mean(1);normals=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);normals/=np.linalg.norm(normals,axis=1)[:,None]
        xy=centres[:,:2]-[0,-161.16];xy/=np.linalg.norm(xy,axis=1)[:,None]
        changed=np.any(v!=np.load(OUT/(o.name+'.npz'))['before_vertices'],axis=1)
        eligible=np.flatnonzero(np.any(changed[f],axis=1)&(np.sum(xy*normals[:,:2],axis=1)<-.65)&(centres[:,2]>5)&(centres[:,2]<34))
        eligible=eligible[np.argsort(centres[eligible,2])];assert len(eligible)>100;accepted=0
        for index in np.linspace(0,len(eligible)-1,24).astype(int):
            face=int(eligible[index]);point=Vector(centres[face]);n=Vector(normals[face]);a=point+n*.8;b=point-n*.8;hits=[]
            for name,tree in trees:
                hit,hn,hf,d=tree.ray_cast(a,-n,1.6)
                if hit is not None:hits.append((d,name,hit,hf))
            if not hits:continue
            d,name,hit,hf=min(hits,key=lambda x:x[0])
            if name!=o.name or (hit-point).length>.002:continue
            rays.append(dict(label=o.name+'-inner-face-'+str(accepted),mesh=name,start_m=[a.x,-a.y,a.z],end_m=[b.x,-b.y,b.z],hit_m=[hit.x,-hit.y,hit.z],source_triangle=hf));accepted+=1
            if accepted==24:break
        assert accepted==24
    (OUT/'source-contact-rays.json').write_text(json.dumps(dict(source_sha256=sha(source),rays=rays),indent=2)+'\n')
    manifest['contacts_sha256']=sha(OUT/'source-contact-rays.json');(OUT/'export-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    return dict(result='LAGOON_COMPOSITION_FIRST_CONTACTS_EXPORTED',rays=len(rays),source_sha256=sha(source))
