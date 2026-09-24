"""Read canonical source after pre-mutation boundary classification assertion."""
from pathlib import Path
import bpy,numpy as np,runpy,json
HERE=Path(__file__).parent
def run():
    a=runpy.run_path(str(HERE.parent/'massing-v033/author-qualified-source.py'))['array'];rows=[]
    for sector in range(2,14):
        name=f'SM_Island02_Sector_{sector:02d}';v=a(bpy.data.objects[name].data.vertices,'co',3,np.float32)
        assert np.array_equal(v,np.load(HERE.parent/'massing-v033'/(name+'.npz'))['blender_vertices_m'])
        xy=v[:,:2].astype(float)*[1,-1]-[0,161.16];theta=np.arctan2(xy[:,1],xy[:,0])
        for col in (0,144):
            at=abs(np.arctan2(np.sin(theta-theta[col*232]),np.cos(theta-theta[col*232])))<1e-6
            coarse=np.arange(col*232,(col+1)*232)[3:132];extra=np.flatnonzero(at&(np.arange(len(v))>=33640)&(v[:,2]>v[coarse[0],2])&(v[:,2]<v[coarse[-1],2]))
            points=[]
            for index in extra:
                j=int(np.clip(np.searchsorted(v[coarse,2],v[index,2])-1,0,len(coarse)-2));aa,bb=coarse[j:j+2];t=float((v[index,2]-v[aa,2])/(v[bb,2]-v[aa,2]));expected=v[aa]*(1-t)+v[bb]*t
                points.append(dict(index=int(index),error_m=float(np.linalg.norm(expected-v[index])),radius_m=float(np.linalg.norm(xy[index])),expected_radius_m=float(np.linalg.norm(expected[:2]*[1,-1]-[0,161.16])),z_m=float(v[index,2])))
            rows.append(dict(name=name,column=col,points=points))
    result=dict(result='CANONICAL_GEOMETRY_EXACT_AFTER_PREMUTATION_FAILURE',file=bpy.data.filepath,dirty=bpy.data.is_dirty,rows=rows)
    (HERE/'alignment-failure-inspection.json').write_text(json.dumps(result,indent=2)+'\n')
    return dict(result=result['result'],rows=[dict(name=r['name'],column=r['column'],count=len(r['points']),near=sum(p['error_m']<.001 for p in r['points']),other=[p for p in r['points'] if p['error_m']>=.001][:4],min_other=min([p['error_m'] for p in r['points'] if p['error_m']>=.001],default=None)) for r in rows])
