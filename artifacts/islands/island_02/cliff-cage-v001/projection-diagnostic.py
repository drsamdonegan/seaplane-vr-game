from pathlib import Path
import numpy as np,json,math
H=Path(__file__).parent
rows=[]
for name in ('SM_Island02_Sector_04','SM_Island02_Sector_05'):
    d=np.load(H/(name+'.npz'));v=d['blender_vertices_m'];f=d['triangles'];b=d['before_vertices'];q=json.loads((H/'config.json').read_text())
    raw=np.load(H.with_name('massing-v033')/(name+'.npz'))['blender_vertices_m'];orig=int(d['original_vertex_count']);of=np.load(H.with_name('massing-v035')/(name+'.npz'))['triangles'];inner=np.zeros(orig,bool);inner[np.arange(33640).reshape(145,232)[:,3:132].ravel()]=True
    selected=of[np.all(inner[of],axis=1)];xy=raw[:,:2]*[1,-1]-q['centre_xy_m'];u=(np.arctan2(xy[:,1],xy[:,0])-math.radians(q['chart_angle_deg']))*q['chart_radius_m']
    def area(points,faces):
        a=points[faces[:,1]]-points[faces[:,0]];b=points[faces[:,2]]-points[faces[:,0]];return a[:,0]*b[:,1]-a[:,1]*b[:,0]
    stable=area(np.c_[u,raw[:,2]],selected);physical=area(np.c_[-b[:orig,1],b[:orig,2]],selected);change=np.any(v[:orig]!=b[:orig],axis=1);sel=np.all(change[selected],axis=1)
    rows.append(dict(name=name,original_wall_faces=len(selected),stable_chart_signed_area_range=[float(stable.min()),float(stable.max())],physical_yz_signed_area_range=[float(physical.min()),float(physical.max())],changed_faces_tested=int(sel.sum()),physical_projection_sign_reversals=int(((stable*physical<0)&sel).sum()),minimum_absolute_physical_double_area_m2=float(abs(physical[sel]).min())))
r=dict(result='PHYSICAL_YZ_PROJECTION_NOT_INJECTIVE',records=rows,decision='Do not import. Evaluate shared 3D cage through monotone original angular/z chart and interpolate both final X and Y; do not preserve folded final Y projections. Preserve final original Z and untouched boundaries.')
(H/'projection-diagnostic.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
