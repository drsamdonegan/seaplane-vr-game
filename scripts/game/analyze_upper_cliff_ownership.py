"""Resolve upper-band camera pixels using verified current render geometry."""
from pathlib import Path
import gzip,hashlib,json
import numpy as np
from verify_pier_lightmap_exports import geometry
ROOT=Path(__file__).resolve().parents[2]

def main():
    old=ROOT/'gates/environment-art-next/native/cliff68-render-ownership-1'
    recorded=json.loads((old/'result.json').read_text(encoding='utf-8'))
    for row in recorded['meshes']:row['_folder']=old
    old_pins=json.loads((ROOT/'gates/environment-art-next/native/cliff-cost1-fresh-close-1/result.json').read_text(encoding='utf-8'))['packages']
    ridge=Path('D:/SeaplaneVR-Authoring/environment-gates/native/cliff73-ridge-inspect-1')
    exported=json.loads((ridge/'result.json').read_text(encoding='utf-8'));assert exported['result']=='UPPER_RIDGE_INSPECTION_PASS'
    for row in exported['meshes']:
        row['_folder']=ridge;row['component']=row['actor']+'.StaticMeshComponent0';recorded['meshes'].append(row)
    base=Path('D:/SeaplaneVR-Authoring/environment-gates/native/cliff73-baseline-audit-1')
    w=json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()));pins=json.loads((base/'result.json').read_text(encoding='utf-8'))['packages']
    views=json.loads((ROOT/'gates/environment-art-next/cliff73-upper-views.json').read_text(encoding='utf-8'))['views']
    points={'lagoon-back':[(1350,415),(1600,400),(1750,350),(1350,510)],'beach-upper':[(600,85),(900,55),(1100,50),(1100,180)],'east-upper':[(240,270),(300,330),(700,400)]}
    rays=[]
    for view in views:
        t=view['arguments']['captureTransform'];eye=np.array([t['location'][k] for k in ['x','y','z']]);pitch,yaw=np.deg2rad([t['rotation'][k] for k in ['pitch','yaw']])
        f=np.array([np.cos(pitch)*np.cos(yaw),np.cos(pitch)*np.sin(yaw),np.sin(pitch)]);right=np.array([-np.sin(yaw),np.cos(yaw),0]);up=np.cross(f,right)
        for x,y in points.get(view['name'],[]):
            d=f+(x+.5-1019)/1019*right+(394-y-.5)/1019*up;d/=np.linalg.norm(d)
            rays.append(dict(view=view['name'],pixel=[x,y],eye=eye.tolist(),direction=d.tolist(),hits=[]))
    evidence=[]
    for row in recorded['meshes']:
        ap=row['actor'];cp=row['component'];current=w['actors'][ap]['components'][cp]
        if not current.get('observable_render_eligible'):continue
        actor=int(ap.rsplit('_',1)[-1]);mesh=current['mesh'];key=mesh.split('.')[0][len('/Game/'):]+'.uasset'
        assert hashlib.sha256((ROOT/'unreal/SeaplaneVR/Content'/key).read_bytes()).hexdigest()==pins[key]
        pose=np.asarray(current['world_transform']);assert np.array_equal(pose[3:7],[0,0,0,1]);triangles=[]
        if actor in [354,355]:
            revision=70 if actor==354 else 72;name='SM_FullPierLimestone_70' if actor==354 else 'SM_EasternLimestone_72'
            proof=json.loads((ROOT/f'gates/environment-art-next/cliff{revision}-native-verification.json').read_text(encoding='utf-8'))
            fbx=ROOT/f'artifacts/environment/continuation/cliff-mass-v{revision}/native-export/{name}.fbx'
            assert hashlib.sha256(fbx.read_bytes()).hexdigest()==proof['source_fbx_sha256'] and proof['checks']['render']['position_error_cm']==0
            f,_=geometry(fbx);vertices=f['vertices_cm'].astype(float)*[1,-1,1]*pose[7:]+pose[:3];triangles=[vertices[f['faces']]]
        else:
            assert current['mesh']==row['mesh'] and current['world_transform']==row['world_transform']
            if row['_folder']==old:assert old_pins[key]==pins[key]
            for section in row['sections']:
                v=np.fromfile(row['_folder']/(section['stem']+'-positions.bin'),dtype='<f4').reshape(-1,3).astype(float)*pose[7:]+pose[:3]
                ids=np.fromfile(row['_folder']/(section['stem']+'-indices.bin'),dtype='<u4').reshape(-1,3);triangles.append(v[ids])
        evidence.append(dict(actor=actor,mesh=mesh,native_package_sha256=pins[key],triangles=sum(len(t) for t in triangles)))
        for ray in rays:
            eye=np.array(ray['eye']);d=np.array(ray['direction']);closest=np.inf
            for tri in triangles:
                for start in range(0,len(tri),100000):
                    t=tri[start:start+100000];a=t[:,0];e1=t[:,1]-a;e2=t[:,2]-a;h=np.cross(d,e2);det=np.einsum('ij,ij->i',e1,h)
                    inv=np.divide(1,det,out=np.zeros_like(det),where=abs(det)>1e-9);s=eye-a;u=np.einsum('ij,ij->i',s,h)*inv;q=np.cross(s,e1);v=np.einsum('j,ij->i',d,q)*inv;distance=np.einsum('ij,ij->i',e2,q)*inv
                    ok=(abs(det)>1e-9)&(u>=0)&(v>=0)&(u+v<=1)&(distance>0)
                    if ok.any():closest=min(closest,float(distance[ok].min()))
            if np.isfinite(closest):ray['hits'].append(dict(actor=actor,point_cm=(eye+d*closest).tolist(),distance_cm=closest))
    for ray in rays:ray['hits'].sort(key=lambda h:h['distance_cm'])
    result=dict(scope='Nearest of the retained visible cliff ownership export and eleven freshly exported ridge meshes, with354/355 replaced by FBXs whose native render positions verified exactly. Foliage and unlisted actors are excluded; this is surface ownership, not full-world occlusion or gameplay collision proof.',meshes=evidence,rays=rays)
    (ROOT/'gates/environment-art-next/cliff73-upper-ownership-with-ridge.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    for r in rays:print(r['view'],r['pixel'],[(h['actor'],np.round(h['point_cm'],1).tolist()) for h in r['hits'][:2]])
if __name__=='__main__':main()
