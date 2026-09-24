"""Measure the actual clean chart, not the older folded terrain, before refinement."""
from pathlib import Path
import bpy,numpy as np,json,runpy
H=Path(__file__).parent
def run():
    q=json.loads((H/'config.json').read_text());S=H.parent/q['parent_source'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve()
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];m=bpy.data.objects[q['object']].data
    v=arr(m.vertices,'co',3,np.float32);f=arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3);d=np.load(S.parent/'candidate.npz');assert np.array_equal(v,d['vertices']) and np.array_equal(f,d['triangles'])
    affected=d['affected_faces'];sf=f[affected];points=d['parameter_points'];tri=d['parameter_triangles'].copy();area=np.cross(points[tri[:,1]]-points[tri[:,0]],points[tri[:,2]]-points[tri[:,0]]);tri[area<0]=tri[area<0,::-1]
    mapping=np.full(len(points),-1,np.int32);mapping[tri.ravel()]=sf.ravel();assert np.array_equal(mapping[tri],sf)
    pv=v[mapping].astype(float);xy=pv[:,:2]*[1,-1]-q['center_native_m'];measured=np.c_[np.arctan2(xy[:,1],xy[:,0])%(2*np.pi)*66,pv[:,2]];error=np.max(abs(measured-points));assert error<2e-5
    edges=np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]);edges=np.sort(edges,1);ue,inv,count=np.unique(edges,axis=0,return_inverse=True,return_counts=True);length=np.linalg.norm(pv[ue[:,1]]-pv[ue[:,0]],axis=1);plength=np.linalg.norm(points[ue[:,1]]-points[ue[:,0]],axis=1);mid=points[ue].mean(1);angle=np.degrees(mid[:,0]/66)
    region=(angle>198)&(angle<216)&(mid[:,1]>24)&(mid[:,1]<38)&(count==2);ids=np.flatnonzero(region);t=pv[tri];nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);nn/=np.linalg.norm(nn,axis=1)[:,None];faces=np.tile(np.arange(len(tri)),3);order=np.argsort(inv);first=np.r_[0,np.cumsum(count)[:-1]];dihedral=np.zeros(len(ue));both=count==2;aa=faces[order[first[both]]];bb=faces[order[first[both]+1]];dihedral[both]=np.degrees(np.arccos(np.clip((nn[aa]*nn[bb]).sum(1),-1,1)))
    largest=ids[np.argsort(length[ids])[-20:][::-1]];rows=[dict(edge=int(i),angle_degrees=float(angle[i]),height_m=float(mid[i,1]),surface_length_m=float(length[i]),chart_length_m=float(plength[i]),dihedral_degrees=float(dihedral[i]),endpoints=pv[ue[i]].tolist()) for i in largest]
    report=dict(result='CLEAN_CHART_LEDGE_EDGE_DIAGNOSIS',source=str(S),source_saved=False,source_sha256=q['parent_sha256'],source8_chart_faces=len(sf),chart_reconstruction_error_m=float(error),region=dict(angle_degrees=[198,216],height_m=[24,38],interior_edges=len(ids)),surface_edge_length_quantiles_m=np.quantile(length[ids],[0,.5,.9,.99,1]).tolist(),chart_edge_length_quantiles_m=np.quantile(plength[ids],[0,.5,.9,.99,1]).tolist(),dihedral_quantiles_degrees=np.quantile(dihedral[ids],[0,.5,.9,.99,1]).tolist(),edges_surface_over_030m=int((length[ids]>.3).sum()),edges_over_20degrees=int((dihedral[ids]>20).sum()),largest_edges=rows)
    np.savez_compressed(H/'clean-chart.npz',points=points,triangles=tri,parent_vertex_ids=mapping,edges=ue,edge_count=count,surface_length=length,chart_length=plength,edge_dihedral=dihedral,diagnostic_region=region)
    (H/'edge-diagnosis.json').write_text(json.dumps(report,indent=2)+'\n');return {k:v for k,v in report.items() if k!='largest_edges'}
