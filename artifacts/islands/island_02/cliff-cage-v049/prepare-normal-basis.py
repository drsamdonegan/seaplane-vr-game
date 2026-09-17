from pathlib import Path
import json,runpy,numpy as np,bpy,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;S=H.with_name('cliff-cage-v047');T=H.with_name('cliff-cage-v048')
def run():
 assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==(S/'DriftwoodCove_CliffCage.blend').resolve()
 records=[]
 for sector,bad in [('04',[66266,161728]),('05',[])]:
  name='SM_Island02_Sector_'+sector;p=T/('remesh-'+name+'.npz');old=np.load(S/(name+'.npz'));study=np.load(p);d={k:study[k] for k in study.files};v=d['vertices'];nf=d['new_faces'];norm=d['intended_corner_normals'][-len(nf):];offset=len(old['triangles'])-len(d['selected_old_faces'])-int(old['common_cap_face_count']);local=np.array(bad,dtype=int)-offset
  if len(local):
   xyz=v[nf[local]].astype(float).mean(1).astype(np.float32);ids=np.arange(len(v),len(v)+len(local));mask=np.ones(len(nf),bool);mask[local]=False;tri=[];tn=[]
   for fi,vi in zip(local,ids):
    avg=norm[fi].astype(float).sum(0);avg/=np.linalg.norm(avg)
    for j in range(3):tri.append([nf[fi,j],nf[fi,(j+1)%3],vi]);tn.append([norm[fi,j],norm[fi,(j+1)%3],avg])
   ov=old['blender_vertices_m'];of=old['triangles'];sel=d['selected_old_faces'];sf=of[sel];xy=np.c_[-ov[:,1],ov[:,2]].astype(float);used,inv=np.unique(sf,return_inverse=True);centre=xy[used].mean(0);tree=BVHTree.FromPolygons([Vector((c[0]-centre[0],c[1]-centre[1],0)) for c in xy[used]],inv.reshape(-1,3).tolist(),all_triangles=True);parents=[];weights=[]
   for point in xyz:
    coord=np.array([-point[1],point[2]],float);loc,_,index,dist=tree.ray_cast(Vector((* (coord-centre),1)),Vector((0,0,-1)),2);assert loc is not None
    a,b,c=xy[sf[index]];cross=lambda u,w:u[0]*w[1]-u[1]*w[0];den=cross(b-a,c-a);u=cross(coord-a,c-a)/den;w=cross(b-a,coord-a)/den;parents.append(sel[index]);weights.append([1-u-w,u,w])
   d['vertices']=np.vstack([v,xyz]);d['new_faces']=np.vstack([nf[mask],tri]).astype(np.int32);d['intended_corner_normals']=np.concatenate([norm[mask],np.array(tn)]);d['new_vertex_source_faces']=np.r_[d['new_vertex_source_faces'],parents];d['new_vertex_barycentric']=np.vstack([d['new_vertex_barycentric'],weights]);d['encoding_subdivided_study_face_ids']=local;d['encoding_subdivided_new_vertex_ids']=ids
  else:d['intended_corner_normals']=norm;d['encoding_subdivided_study_face_ids']=local;d['encoding_subdivided_new_vertex_ids']=np.array([],int)
  out=H/('prepared-remesh-'+name+'.npz');assert not out.exists();np.savez_compressed(out,**d);records.append(dict(name=name,input_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),output=out.name,output_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),subdivided_study_faces=local.tolist(),added_vertices=len(local),triangle_delta=2*len(local),reason='Centroid subdivision changes the normal basis at two isolated encoding failures while preserving the represented triangle surface, intended boundary corner normals and topology. No normal target or tolerance relaxation.'))
 q=json.loads((H/'config.json').read_text());q['remesh49']['prepared_inputs']={r['output']:r['output_sha256'] for r in records};(H/'config.json').write_text(json.dumps(q,indent=2)+'\n');r=dict(result='NORMAL_BASIS_SUBDIVISION_PREPARED',records=records);(H/'encoding-subdivision.json').write_text(json.dumps(r,indent=2)+'\n');return r
