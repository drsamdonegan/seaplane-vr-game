"""Prepare scoped study helpers from the previously verified pipeline; no scene mutations."""
from pathlib import Path
import json
HERE=Path(__file__).parent
p=HERE.parent/'inner-face-v002/author.py'
s=p.read_text().replace('massing-v032','massing-v033').replace("OUT/'rebuild-shared-cap.py'","OUT/'rebuild-caps.py'")
s=s.replace("u=(np.arctan2(xy[:,5,1],xy[:,5,0])-math.radians(q['chart_angle_deg']))*q['chart_radius_m']", "angles=np.arctan2(xy[:,5,1],xy[:,5,0]);angles=np.where(angles<math.radians(q['chart_angle_deg']-1),angles+2*math.pi,angles);u=(angles-math.radians(q['chart_angle_deg']))*q['chart_radius_m']")
s=s.replace("angle=np.arctan2(xy[:,1],xy[:,0]);u=", "angle=np.arctan2(xy[:,1],xy[:,0]);angle=np.where(angle<math.radians(q['chart_angle_deg']-1),angle+2*math.pi,angle);u=")
s=s.replace("        # Keep the two outer study boundaries; the shared02/03 outline changes coherently.\n        locked=np.zeros(len(v),bool);locked[33640:]=True\n        if name.endswith('_02'):locked[:232]=True\n        else:locked[144*232:145*232]=True", "        locked=np.zeros(len(v),bool)\n        if name.endswith('_02'):locked[:232]=True\n        if name.endswith('_13'):locked[144*232:145*232]=True")
s=s.replace("    records=[]\n", "    records=[];pending={}\n")
needle="        changed=np.any(n!=v,axis=1);assert np.array_equal(n[:,2],v[:,2])"
s=s.replace(needle,"        pending[name]=n\n    # Match refined closure vertices to the original piecewise-linear coarse edge.\n    alignments=[]\n    for name in names:\n        v=originals[name];n=pending[name]\n        xy=v[:,:2].astype(float)*[1,-1]-q['centre_xy_m'];theta=np.arctan2(xy[:,1],xy[:,0])\n        for col in (0,144):\n            at=abs(np.arctan2(np.sin(theta-theta[col*232]),np.cos(theta-theta[col*232])))<1e-6\n            coarse=np.arange(col*232,(col+1)*232);coarse=coarse[3:132]\n            extra=np.flatnonzero(at & (np.arange(len(v))>=33640) & (v[:,2]>v[coarse[0],2]) & (v[:,2]<v[coarse[-1],2]))\n            for index in extra:\n                j=int(np.clip(np.searchsorted(v[coarse,2],v[index,2])-1,0,len(coarse)-2));a0,b0=coarse[j:j+2]\n                t=float((v[index,2]-v[a0,2])/(v[b0,2]-v[a0,2]));expected=v[a0]*(1-t)+v[b0]*t\n                assert np.linalg.norm(expected-v[index])<.001,(name,int(index),'Boundary refinement must lie on coarse edge')\n                n[index,:2]=n[a0,:2]*(1-t)+n[b0,:2]*t\n            alignments.append(dict(name=name,column=col,refined_vertices_aligned=len(extra)))\n    for name in names:\n        o=bpy.data.objects[name];m=o.data;v=originals[name];n=pending[name];z=v[:,2];locked=np.zeros(len(v),bool)\n        if name.endswith('_02'):locked[:232]=True\n        if name.endswith('_13'):locked[144*232:145*232]=True\n        f=a(m.loops,'vertex_index',1,np.int32).reshape(-1,3)\n        changed=np.any(n!=v,axis=1);assert np.array_equal(n[:,2],v[:,2])")
s=s.replace("closure,capmask=rebuild(o,v,n,q['centre_xy_m'])", "closure,capmask=rebuild(o,v,n,q['centre_xy_m'],q['new_fracture_sharp_angle_deg'])")
s=s.replace("unchanged_objects=838", "boundary_refinement_alignment=alignments,unchanged_objects=840-len(names)")
s=s.replace('INNER_FACE_SOURCE_SAVED_REOPENED_PENDING_VISUAL_REVIEW','LAGOON_COMPOSITION_SOURCE_SAVED_REOPENED_PENDING_VISUAL_REVIEW')
s=s.replace('pinned complete c23','pinned complete c24')
(HERE/'author.py').write_text(s)
for filename in ('scope-roots.py','geometry-review.py','export.py','contact-rays.py'):
    s=(HERE.parent/'inner-face-v003'/filename).read_text().replace('massing-v032','massing-v033').replace('canopy-v023','canopy-v024').replace('DriftwoodCove_InnerFace.blend','DriftwoodCove_LagoonComposition.blend')
    s=s.replace('for i in (2,3)','for i in range(2,14)').replace('SM_Island02_InnerFaceV3_','SM_Island02_LagoonCompositionV1_').replace('=838','=828')
    s=s.replace('INNER_FACE','LAGOON_COMPOSITION').replace('Only02 and03 differ from V32','Only02..13 differ from V33').replace('other16','other6').replace('z_exact_to_V32','z_exact_to_V33')
    if filename=='geometry-review.py':s=s.replace('return report',"return {**report,'records':[{k:v for k,v in r.items() if k!='proper_intersections'}|{'proper_intersection_count':len(r['proper_intersections'])} for r in records]}")
    (HERE/filename).write_text(s)
controller=HERE.parents[3]/'gates/mcp/aaa02-lagoon-composition-source-1'
for operation,filename in [('author','author.py'),('roots','scope-roots.py'),('geometry','geometry-review.py'),('export','export.py'),('contacts','contact-rays.py')]:
    code="import runpy;result=runpy.run_path("+repr(str(HERE/filename))+ ")['run']()"
    (controller/(operation+'-input.json')).write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code=code)),indent=2)+'\n')
print('Prepared study helpers and serial operation inputs')
