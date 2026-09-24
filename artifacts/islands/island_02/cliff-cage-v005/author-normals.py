"""Blender MCP: repair flat-face shading only, retaining the conditioned source geometry."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy,os,traceback
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
    q=json.loads((H/'config.json').read_text());source=R/q['normal_source'];target=H/q['candidate'];assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and sha(source)==q['normal_source_sha256'] and not target.exists()
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));a=G['array'];names=['SM_Island02_Sector_04','SM_Island02_Sector_05']
    def snapshot():
        cache={};result={}
        for o in bpy.data.objects:
            key=o.data.as_pointer()
            if key not in cache:cache[key]=G['signature'](o)
            result[o.name]=dict(cache[key],matrix=[list(r) for r in o.matrix_world])
        return result
    before=snapshot();records=[];expected={}
    try:
        for name in names:
            m=bpy.data.objects[name].data;d=dict(np.load(H/(name+'.npz')));v=a(m.vertices,'co',3,np.float32);f=a(m.loops,'vertex_index',1,np.int32).reshape(-1,3);assert np.array_equal(v,d['blender_vertices_m']) and np.array_equal(f,d['triangles'])
            old=a(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3);smooth=a(m.polygons,'use_smooth',1,np.bool_);sharp=a(m.edges,'use_edge_sharp',1,np.bool_);changed=np.any(v!=d['before_vertices'],axis=1);select=~smooth&np.any(changed[f],axis=1);select[-int(d['common_cap_face_count']):]=False
            vv=v.astype(float);geom=np.cross(vv[f[:,1]]-vv[f[:,0]],vv[f[:,2]]-vv[f[:,0]]);geom/=np.linalg.norm(geom,axis=1)[:,None];wanted=np.zeros_like(old);wanted[select]=geom[select,None,:]
            m.normals_split_custom_set(wanted.reshape(-1,3).tolist());m.update();actual=a(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3)
            assert np.array_equal(old[~select],actual[~select]),'Automatic unedited normals changed'
            assert np.array_equal(sharp,a(m.edges,'use_edge_sharp',1,np.bool_)), 'Sharp flags changed'
            angle=np.degrees(np.arccos(np.clip((actual[select].astype(float)*geom[select,None,:]).sum(2),-1,1)));assert angle.max()<.1
            expected[name]=actual;d['corner_normals_blender']=actual;d['explicit_flat_normal_faces']=select;np.savez_compressed(H/(name+'.npz'),**d)
            records.append(dict(name=name,explicit_flat_faces=int(select.sum()),unedited_corner_normals_exact=True,sharp_flags_exact=True,positions_faces_uv_materials_smoothing_exact=True,maximum_flat_normal_error_degrees=float(angle.max())))
        after=snapshot();assert all(before[n]==after[n] for n in before if n not in names);assert all(before[n]['matrix']==after[n]['matrix'] for n in before)
        bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and snapshot()==after and sha(source)==q['normal_source_sha256']
        for name in names:assert np.array_equal(a(bpy.data.objects[name].data.corner_normals,'vector',3,np.float32).reshape(-1,3,3),expected[name])
        (H/'source-readback.json').write_text(json.dumps(after,indent=2)+'\n');manifest=json.loads((source.parent/'manifest.json').read_text());manifest.update(result='CONDITIONED_CAGE_EXPLICIT_NORMALS_SAVED_REOPENED',pid=os.getpid(),source=str(target),source_sha256=sha(target),normal_parent_sha256=q['normal_source_sha256'],normal_records=records)
        (H/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');return {k:v for k,v in manifest.items() if k!='records'}
    except Exception:
        (H/'normal-author-failure.json').write_text(json.dumps(dict(error=traceback.format_exc(),records=records),indent=2)+'\n');bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);raise
