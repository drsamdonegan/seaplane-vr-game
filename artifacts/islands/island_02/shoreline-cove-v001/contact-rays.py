"""Distributed first-hit terrain contacts from actual exported source surfaces."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
    source=H/'DriftwoodCove_ShorelineCove.blend';m=json.loads((H/'export-manifest.json').read_text())
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==m['source_sha256']
    trees=[(o.name,BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())) for o in bpy.data.objects if o.name.startswith('SM_Island02_')];assert len(trees)==18
    rays=[];coverage=[]
    for row in m['meshes']:
        o=bpy.data.objects[row['name']];d=np.load(H/(o.name+'.npz'));v=d['blender_vertices_m'];f=d['triangles'];roles=d['roles']
        centres=v[f].mean(1);normals=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);normals/=np.linalg.norm(normals,axis=1)[:,None]
        changed=np.any(v!=d['before_vertices'],axis=1);count_before=len(rays)
        for role in sorted(set(roles.tolist())):
            eligible=np.flatnonzero(np.any(changed[f],axis=1)&(roles==role)&(centres[:,2]>-15)&(normals[:,2]>-.8))
            if not len(eligible):continue
            eligible=eligible[np.argsort(centres[eligible,2])];accepted=0
            for index in np.linspace(0,len(eligible)-1,min(128,len(eligible))).astype(int):
                face=int(eligible[index]);point=Vector(centres[face]);normal=Vector(normals[face]);a=point+normal*.8;b=point-normal*.8;hits=[]
                for name,tree in trees:
                    hit,hn,hf,dist=tree.ray_cast(a,-normal,1.6)
                    if hit is not None:hits.append((dist,name,hit,hf))
                if not hits:continue
                dist,name,hit,hf=min(hits,key=lambda x:x[0])
                if name!=o.name or (hit-point).length>.002:continue
                rays.append(dict(label=o.name+'-role'+str(role)+'-'+str(accepted),mesh=name,material_slot=int(role),start_m=[a.x,-a.y,a.z],end_m=[b.x,-b.y,b.z],hit_m=[hit.x,-hit.y,hit.z],source_triangle=hf));accepted+=1
                if accepted==8:break
            assert accepted>=1,(o.name,role)
        assert len(rays)>count_before,o.name
        coverage.append(dict(mesh=o.name,rays=len(rays)-count_before))
    (H/'source-contact-rays.json').write_text(json.dumps(dict(source_sha256=sha(source),rays=rays,coverage=coverage),indent=2)+'\n')
    m['contacts_sha256']=sha(H/'source-contact-rays.json');(H/'export-manifest.json').write_text(json.dumps(m,indent=2)+'\n')
    return dict(result='SHORE_COVE_CONTACTS_EXPORTED',rays=len(rays),coverage=coverage,source_sha256=sha(source))
