"""Compare untouched faces and UV provenance against the actual canonical Blender source."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def run():
    q=json.loads((H/'config.json').read_text());source=H/q['candidate'];assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    names=('SM_Island02_Sector_04','SM_Island02_Sector_05');old={}
    def arrays(name):
        m=bpy.data.objects[name].data
        return dict(v=np.asarray([tuple(x.co) for x in m.vertices],float),f=np.asarray([tuple(x.vertices) for x in m.polygons],np.int32),uv=np.asarray([tuple(x.uv) for x in m.uv_layers.active.data]).reshape(-1,3,2),smooth=np.asarray([x.use_smooth for x in m.polygons]),roles=np.asarray([x.material_index for x in m.polygons]))
    try:
        bpy.ops.wm.open_mainfile(filepath=str(R/q['source']),use_scripts=False,load_ui=False)
        for name in names:old[name]=arrays(name)
    finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    rows=[]
    for name in names:
        a=arrays(name);b=old[name];d=np.load(H/(name+'.npz'));f=a['f'];p=d['parent_faces'];count=int(d['common_cap_face_count']);mask=np.ones(len(f),bool);mask[-count:]=False;
        if 'retopology_faces' in d:mask[d['retopology_faces']]=False
        if 'refinement42_faces' in d:mask[d['refinement42_faces']]=False
        ids=np.flatnonzero(mask);ref=d['before_vertices'].astype(float)
        changed=np.any(a['v'][:len(b['v'])]!=b['v'],axis=1);untouched=~np.any(changed[b['f']],axis=1);outside=ids[untouched[p[ids]]]
        assert np.array_equal(f[outside],b['f'][p[outside]]) and np.array_equal(a['smooth'][outside],b['smooth'][p[outside]])
        assert np.array_equal(a['uv'][outside],b['uv'][p[outside]]) and np.array_equal(a['roles'][ids],b['roles'][p[ids]])
        original=b['v'][b['f'][p[ids]]];e1=original[:,1]-original[:,0];e2=original[:,2]-original[:,0];delta=ref[f[ids]]-original[:,None,0]
        aa=(e1*e1).sum(1);bb=(e1*e2).sum(1);cc=(e2*e2).sum(1);det=aa*cc-bb*bb
        r1=np.einsum('ijk,ik->ij',delta,e1);r2=np.einsum('ijk,ik->ij',delta,e2);w1=(r1*cc[:,None]-r2*bb[:,None])/det[:,None];w2=(r2*aa[:,None]-r1*bb[:,None])/det[:,None]
        uv=b['uv'][p[ids]];expected=(1-w1-w2)[:,:,None]*uv[:,None,0,:]+w1[:,:,None]*uv[:,None,1,:]+w2[:,:,None]*uv[:,None,2,:]
        error=abs(expected-a['uv'][ids]);v=a['v'];area=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)*.5;tiny=np.flatnonzero((area<1e-7)&mask)
        rows.append(dict(name=name,untouched_face_geometry_uv_roles_smoothing_exact=len(outside),uv_parent_interpolation_max_error=float(error.max()),uv_parent_interpolation_error_percentiles=np.percentile(error,[50,95,99,100]).tolist(),faces_below1e7_square_metres=len(tiny),tiny_faces=tiny.tolist(),minimum_area_m2=float(area.min())))
    r=dict(result='SOURCE_EXTERIOR_AND_UV_PROVENANCE_REVIEW',source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),records=rows,scope='Unrefined untouched outer/top/low faces are exact.42 refined faces are excluded here and checked against38 separately. Retopology faces have a new continuous projection verified separately; excluded from the historical parent-UV interpolation statistic. UV error includes float32 reference-position quantization; common reconstructed caps are excluded. Tiny faces and normal outliers still require conditioning before native import.')
    (H/'exterior-review.json').write_text(json.dumps(r,indent=2)+'\n');return r
