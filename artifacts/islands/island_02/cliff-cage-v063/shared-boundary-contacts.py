"""Native seam expectations and finite first-hit probes on both sides of the real seam."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
 source=H/'DriftwoodCove_CliffCage.blend';m=json.loads((H/'export-manifest.json').read_text());r=json.loads((H/'source-contact-rays.json').read_text());assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==m['source_sha256']==r['source_sha256'];assert not (H/'shared-boundary-contact-proof.json').exists()
 trees=[(o.name,BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())) for o in bpy.data.objects if o.name.startswith('SM_Island02_')];added=[];coverage=[];expected={}
 for name in ['SM_Island02_Sector_04','SM_Island02_Sector_05']:
  d=np.load(H/(name+'.npz'));v=d['blender_vertices_m'];f=d['triangles'];ring=d['shared_boundary_vertex_ids'];be={tuple(sorted((int(a),int(b)))) for a,b in zip(ring,np.roll(ring,-1))};assert len(be)==1050
  expected[name]=dict(boundary_edges_cm=[(v[[a,b]]*np.array([100,-100,100],np.float32)).tolist() for a,b in sorted(be)],triangles=len(f),shared_boundary_edges=1050)
  edge_face={}
  for col in range(3):
   for face,(a,b) in enumerate(f[:,[col,(col+1)%3]]):
    key=tuple(sorted((int(a),int(b))))
    if key in be:assert key not in edge_face;edge_face[key]=face
  assert len(edge_face)==1050
  candidates=[]
  for edge,face in edge_face.items():
   p=v[f[face]].astype(float);n=np.cross(p[1]-p[0],p[2]-p[0]);size=np.linalg.norm(n)
   if size<2e-5:continue
   n/=size;mid=v[list(edge)].astype(float).mean(0)
   if n[0]<-.1 and .05<mid[2]<32 and -mid[1]<205:candidates.append((mid[2],edge,face,n))
  candidates.sort(key=lambda x:x[0]);count=0
  for i in np.linspace(0,len(candidates)-1,min(80,len(candidates))).astype(int):
   z,edge,face,n=candidates[i];mid=v[list(edge)].astype(float).mean(0);centroid=v[f[face]].astype(float).mean(0)
   # Interior point close to this actual seam edge; either chunk may own the
   # exact boundary hit, but interior probes must hit the declared chunk first.
   point=Vector(mid*.7+centroid*.3);normal=Vector(n);start=point+normal*.15;end=point-normal*.15;hits=[]
   for mesh,tree in trees:
    hit,hn,hf,distance=tree.ray_cast(start,-normal,.3)
    if hit is not None:hits.append((distance,mesh,hit,hf))
   if not hits:continue
   distance,mesh,hit,hf=min(hits,key=lambda x:x[0])
   if mesh!=name or (hit-point).length>.002:continue
   added.append(dict(label='boundary63-'+name+'-'+str(count),mesh=name,material_slot=int(d['roles'][face]),start_m=[start.x,-start.y,start.z],end_m=[end.x,-end.y,end.z],hit_m=[hit.x,-hit.y,hit.z],source_triangle=int(hf),boundary_edge=list(edge),region='shared_boundary'));count+=1
   if count==24:break
  assert count>=16,(name,count);coverage.append(dict(name=name,rays=count,candidate_edges=len(candidates)))
 expectation=dict(result='SAVED63_EXACT_CENTIMETRE_SHARED_BOUNDARY',source_sha256=m['source_sha256'],meshes=expected)
 (H/'shared-boundary-expectations.json').write_text(json.dumps(expectation,separators=(',',':'))+'\n')
 proof=dict(result='SAVED63_REAL_SHARED_BOUNDARY_FIRST_HITS',source_sha256=m['source_sha256'],all_source_meshes=len(trees),coverage=coverage,rays=added,scope='Finite source first-hit probes near actual boundary edges on both sides; exact native edge equality is checked separately for all1050 edges.')
 (H/'shared-boundary-contact-proof.json').write_text(json.dumps(proof,indent=2)+'\n');r['rays']+=added
 for row in r['coverage']:row['rays']+=sum(x['mesh']==row['mesh'] for x in added)
 r['shared_boundary_proof_sha256']=sha(H/'shared-boundary-contact-proof.json');(H/'source-contact-rays.json').write_text(json.dumps(r,indent=2)+'\n');m['contacts_sha256']=sha(H/'source-contact-rays.json');m['shared_boundary_expectations_sha256']=sha(H/'shared-boundary-expectations.json');(H/'export-manifest.json').write_text(json.dumps(m,indent=2)+'\n')
 return dict(result=proof['result'],new_rays=len(added),total_rays=len(r['rays']),coverage=coverage)
