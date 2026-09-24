"""Inspect the rolled upper sheet in tilted cylindrical charts before selecting an edit."""
from pathlib import Path
import bpy,numpy as np,json,runpy,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def run():
    q=json.loads((H/'config.json').read_text());S=H.parent/q['parent_source'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve();start=time.monotonic()
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];o=bpy.data.objects[q['object']];m=o.data;expected=json.loads((S.parent/'source-readback.json').read_text());assert json.loads(json.dumps(G['signature'](o)))==expected['terrain_signature']
    v=arr(m.vertices,'co',3,np.float32);f=arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3);roles=arr(m.polygons,'material_index',1,np.int32);uv=arr(m.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2);nn=arr(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3)
    xy=v[:,:2].astype(float)*[1,-1]-q['center_native_m'];angle=np.arctan2(xy[:,1],xy[:,0])%(2*np.pi);radius=np.linalg.norm(xy,axis=1);u=angle*66;ac=np.degrees(angle[f].mean(1));rc=radius[f].mean(1);zc=v[f,2].mean(1)
    broad=(ac>192)&(ac<226)&(rc<110)&(zc>35)&(zc<60)&np.isin(roles,[0,2])&(np.ptp(u[f],axis=1)<100)
    tree=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get());support=np.unique(np.load(H/'root-support-faces.npz')['hit_face_ids']);reports=[];arrays={}
    for tilt in [0,30,45,60]:
        s=np.sin(np.radians(tilt));c=np.cos(np.radians(tilt));chart=np.c_[u,v[:,2]*c+radius*s];mid=chart[f].mean(1);gaps=np.full(len(f),np.nan,np.float32);ids=np.flatnonzero(broad)
        for i in ids:
            a=mid[i,0]/66;hit,normal,face,distance=tree.ray_cast(Vector((q['center_native_m'][0],-q['center_native_m'][1],mid[i,1]/c)),Vector((np.cos(a)*c,-np.sin(a)*c,-s)),220)
            if hit is not None:gaps[i]=rc[i]/c-distance
        first=broad&np.isfinite(gaps)&(abs(gaps)<.2);sf=f[first];area=np.cross(chart[sf[:,1]]-chart[sf[:,0]],chart[sf[:,2]]-chart[sf[:,0]]);edges=np.concatenate([sf[:,[0,1]],sf[:,[1,2]],sf[:,[2,0]]]);edges=np.sort(edges,1);ue,count=np.unique(edges,axis=0,return_counts=True);boundary=ue[count==1];bid,degree=np.unique(boundary,return_counts=True)
        reports.append(dict(tilt_degrees=tilt,broad_faces=int(broad.sum()),first_sheet_faces=int(first.sum()),positive_projected=int((area>0).sum()),negative_projected=int((area<0).sum()),zero_projected=int((area==0).sum()),projected_area_quantiles_m2=np.quantile(abs(area)/2,[0,.01,.5,.99,1]).tolist(),boundary_edges=len(boundary),forked_boundary_vertices=int((degree!=2).sum()),root_support_faces=int(np.isin(np.flatnonzero(first),support).sum()),chart_bounds=[chart[np.unique(sf)].min(0).tolist(),chart[np.unique(sf)].max(0).tolist()]))
        arrays[f'first_sheet_{tilt}']=first;arrays[f'first_gap_{tilt}']=gaps
    np.savez_compressed(H/'crest-inspection.npz',vertices=v,triangles=f,material_indices=roles,corner_uv=uv,normals=nn,angle_radians=angle,radius=radius,broad_faces=broad,**arrays)
    r=dict(result='CREST_TILTED_CHARTS_INSPECTED',source=str(S),source_sha256=q['parent_sha256'],source_mutated=False,objects=len(bpy.data.objects),broad_angle_degrees=[192,226],broad_height_m=[35,60],broad_radius_max_m=110,charts=reports,scope='Prospective chart/first-sheet diagnostics only. Boundary forks and reversed projections require explicit selection repair or a different chart before authoring. Ground faces and all root-support faces must be protected.',elapsed=time.monotonic()-start)
    (H/'crest-inspection.json').write_text(json.dumps(r,indent=2)+'\n');return r
