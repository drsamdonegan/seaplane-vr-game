"""Additional first-hit checks on61's changed lower wall and right transition."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
 source=H/'DriftwoodCove_CliffCage.blend';m=json.loads((H/'export-manifest.json').read_text());r=json.loads((H/'source-contact-rays.json').read_text());assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==m['source_sha256']==r['source_sha256'];assert not (H/'lower-contact-proof.json').exists();trees=[(o.name,BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())) for o in bpy.data.objects if o.name.startswith('SM_Island02_')];added=[];coverage=[]
 for name in ['SM_Island02_Sector_04','SM_Island02_Sector_05']:
  d=np.load(H/(name+'.npz'));v=d['blender_vertices_m'];f=d['triangles'];xyz=v[f].astype(float);c=xyz.mean(1);n=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]);area=np.linalg.norm(n,axis=1)*.5;n/=np.linalg.norm(n,axis=1)[:,None];changed=np.ones(len(v),bool)
  for region,mask in [('waterline_repair',(abs(-c[:,1]-200.025)<1.5)&(abs(c[:,2]-2.03)<1.5)&(c[:,0]<65)),('refined_lower',(-c[:,1]>178.137)&(-c[:,1]<204.137)&(c[:,2]>.837)&(c[:,2]<16.837)&(c[:,0]<65)),('new_broad_wall',(-c[:,1]>170)&(-c[:,1]<214)&(c[:,2]>13)&(c[:,2]<34)&(c[:,0]<65)),('waterline',(c[:,2]>.05)&(c[:,2]<3)),('lower',(c[:,2]>3)&(c[:,2]<9)),('right',(-c[:,1]>206)&(c[:,2]>10)&(c[:,2]<30))]:
   eligible=np.flatnonzero(mask&np.any(changed[f],axis=1)&(n[:,0]<-.1)&(area>1e-5));eligible=eligible[np.lexsort((c[eligible,2],c[eligible,1]))]
   if not len(eligible):continue
   accepted=0
   for index in np.linspace(0,len(eligible)-1,min(64,len(eligible))).astype(int):
    face=int(eligible[index]);point=Vector(c[face]);normal=Vector(n[face]);start=point+normal*.4;end=point-normal*.4;hits=[]
    for mesh,tree in trees:
     hit,hn,hf,distance=tree.ray_cast(start,-normal,.8)
     if hit is not None:hits.append((distance,mesh,hit,hf))
    if not hits:continue
    distance,mesh,hit,hf=min(hits,key=lambda x:x[0])
    if mesh!=name or (hit-point).length>.002:continue
    added.append(dict(label='lower61-'+name+'-'+region+'-'+str(accepted),mesh=name,material_slot=int(d['roles'][face]),start_m=[start.x,-start.y,start.z],end_m=[end.x,-end.y,end.z],hit_m=[hit.x,-hit.y,hit.z],source_triangle=hf,region=region));accepted+=1
    if accepted==12:break
   assert accepted>=8,(name,region,accepted);coverage.append(dict(name=name,region=region,rays=accepted))
 assert len(added)>=24
 proof=dict(result='LOWER61_FIRST_HIT_CONTACTS',source_sha256=r['source_sha256'],all_source_meshes=len(trees),rays=added,coverage=coverage);(H/'lower-contact-proof.json').write_text(json.dumps(proof,indent=2)+'\n');r['rays']+=added
 for row in r['coverage']:row['rays']+=sum(x['mesh']==row['mesh'] for x in added)
 r['lower_contact_proof_sha256']=sha(H/'lower-contact-proof.json');(H/'source-contact-rays.json').write_text(json.dumps(r,indent=2)+'\n');m['contacts_sha256']=sha(H/'source-contact-rays.json');(H/'export-manifest.json').write_text(json.dumps(m,indent=2)+'\n');return dict(result=proof['result'],new_rays=len(added),total_rays=len(r['rays']),coverage=coverage)
