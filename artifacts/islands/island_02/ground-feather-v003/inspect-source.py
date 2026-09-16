"""Blender MCP: inspect current ground coverage and slope attenuation without edits."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');HERE=Path(__file__).parent
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def array(c,field,width,dtype):
    a=np.empty(len(c)*width,dtype);c.foreach_get(field,a);return a.reshape(-1,width) if width>1 else a
def main():
    q=read(HERE/'config.json');source=Path(q['source']);old=read(ROOT/q['previous']/'manifest.json')
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and len(bpy.data.objects)==840
    assert sha(source)==q['source_sha256']
    folder=HERE/'ground-inputs';folder.mkdir(exist_ok=False)
    names=[f'SM_Island02_Sector_{i:02d}' for i in range(16)]+['SM_Island02_LagoonFloor','SM_Island02_EntranceArch']
    lo=np.array(old['atlas_min_local_cm']);hi=np.array(old['atlas_max_local_cm']);rows=[];roof={}
    for name in names:
        o=bpy.data.objects[name];m=o.data
        assert np.array_equal(np.asarray(o.matrix_world),np.eye(4)) and len(o.modifiers)==0
        v=array(m.vertices,'co',3,np.float32);f=array(m.loops,'vertex_index',1,np.int32).reshape(-1,3)
        expected=np.load(HERE.with_name('massing-v034')/(name+'.npz'))
        assert np.array_equal(v,expected['blender_vertices_m']) and np.array_equal(f,expected['triangles'])
        slots=[x.name for x in m.materials];roles=array(m.polygons,'material_index',1,np.int32)
        centres=array(m.polygons,'center',3,np.float32);normal=array(m.polygons,'normal',3,np.float32);area=array(m.polygons,'area',1,np.float32)
        for index,role in enumerate(slots):
            selected=(roles==index)&(centres[:,2]>18)&(normal[:,2]>.5)
            roof[role]=roof.get(role,0.)+float(np.sum(area[selected]*normal[selected,2]))
        slots_ground=[i for i,s in enumerate(slots) if s.endswith('_ground')]
        assert len(slots_ground)==1
        selected=roles==slots_ground[0]
        if not np.any(selected):continue
        ground=f[selected];used=np.unique(ground);uv=v[used,:2]*[100,-100]
        margin=np.minimum(uv.min(0)-lo,hi-uv.max(0))
        assert np.all(margin>old['texel_cm']),(name,margin.tolist())
        corners=array(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3)[selected]
        n=corners.mean(1);n/=np.linalg.norm(n,axis=1)[:,None]
        nz=n[:,2];factor=np.clip((nz-.86)/(.97-.86),0,1);factor=factor*factor*(3-2*factor)
        a=area[selected];dest=folder/(name+'.npz')
        np.savez_compressed(dest,vertices_cm=v*np.array([100,-100,100],np.float32),triangles=ground,centres_m=centres[selected]*[1,-1,1],area_m2=a,centroid_normal_z=nz)
        rows.append(dict(name=name,material_slot=slots_ground[0],materials=slots,triangles=len(ground),ground_area_m2=float(a.sum()),atlas_margin_cm=margin.tolist(),normal_z_quantiles=np.quantile(nz,[0,.1,.25,.5,.75,.9,1]).tolist(),area_weighted_slope_capacity=float(np.sum(a*factor)/a.sum()),area_with_zero_litter_slope_fraction=float(a[nz<=.86].sum()/a.sum()),source_array_sha256=sha(dest)))
    assert len(rows)==17
    result=dict(result='CURRENT_GROUND_SOURCE_INSPECTED',source_sha256=q['source_sha256'],terrain_source_sha256=q['terrain_source_sha256'],objects=840,ground_sections=17,ground_triangles=sum(r['triangles'] for r in rows),roof_projected_area_by_role_m2=roof,rows=rows,scene_unchanged=True,scope='Exact current source geometry compared with all18canonical arrays;17ground footprints exported read-only. Slope capacity uses normalized interpolated source corner normals at triangle centres, an estimate of the existing VertexNormalWS shader cutoff, not a pixel-coverage gate.')
    assert not bpy.data.is_dirty and sha(source)==q['source_sha256']
    (HERE/'source-inspection.json').write_text(json.dumps(result,indent=2)+'\n')
    return {k:v for k,v in result.items() if k!='rows'}
