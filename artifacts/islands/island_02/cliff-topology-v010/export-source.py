"""Export saved shoreline candidate with exact native vertex/corner expectations."""
from pathlib import Path
import bpy,numpy as np,json,runpy,time,os,hashlib,traceback
H=Path(__file__).parent;S=H.with_name('cliff-topology-v009')/'DriftwoodCove_CliffTopology.blend';T=H/'DriftwoodCove_CliffTopology.blend';NAME='SM_Island02_CliffTopology10'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve();manifest=json.loads((H/'source-manifest.json').read_text());assert sha(T)==manifest['source_sha256'];assert not (H/(NAME+'.fbx')).exists();r=dict(result='EXPORT_STARTED',source=str(T),source_sha256=manifest['source_sha256'],pid=os.getpid(),native_accepted=False);start=time.monotonic()
    try:
        bpy.ops.wm.open_mainfile(filepath=str(T),use_scripts=False,load_ui=False);G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;readback=json.loads((H/'source-readback.json').read_text());assert json.loads(json.dumps(G['signature'](o)))==readback['terrain_signature'];assert runpy.run_path(str(H.with_name('cliff-cage-v067')/'save-study.py'))['plant_snapshot'](G['signature'])==readback['plant_signatures']
        v=arr(m.vertices,'co',3,np.float32);f=arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3);normals=arr(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3);roles=arr(m.polygons,'material_index',1,np.int32);uv=arr(m.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2);maxangle=0.;minimum=float('inf')
        for offset in range(0,len(f),160000):
            t=v[f[offset:offset+160000]].astype(float);n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);length=np.linalg.norm(n,axis=1);assert np.all(length>0);n/=length[:,None];cn=normals[offset:offset+160000].astype(float);assert np.all(np.linalg.norm(cn,axis=2)>.5);cn/=np.linalg.norm(cn,axis=2)[:,:,None];angle=np.degrees(np.arccos(np.clip((n[:,None]*cn).sum(2),-1,1)));maxangle=max(maxangle,float(angle.max()));minimum=min(minimum,float(length.min()/2));assert np.all(angle<8.01)
        np.savez_compressed(H/'native-expectations.npz',vertices_cm=v*np.array([100,-100,100],np.float32),triangles=f,normals=normals*np.array([1,-1,1],np.float32),material_indices=roles,corner_uv=uv)
        row=dict(name=NAME,native_name=NAME,vertices=len(v),triangles=len(f),material_slots=[x.name for x in m.materials],section_triangles={str(i):int((roles==i).sum()) for i in range(len(m.materials))});o.name=NAME;m.name=NAME;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
        (H/'export-progress.json').write_text(json.dumps(dict(stage='fbx_export',pid=os.getpid(),normal_maximum_face_deviation_deg=maxangle),indent=2));path=H/(NAME+'.fbx')
        bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=True,path_mode='STRIP',embed_textures=False)
        row.update(fbx_sha256=sha(path),fbx_bytes=path.stat().st_size);r.update(result='CLIFF_TOPOLOGY_SAVED_SOURCE_EXPORTED',meshes=[row],expectations_sha256=sha(H/'native-expectations.npz'),normal_maximum_face_deviation_deg=maxangle,minimum_area_m2=minimum,all822_plants_exact=True,scope='Saved source geometry/UV/material/corner expectations and FBX only; no native acceptance or gameplay claim.')
    except Exception:r.update(result='CLIFF_TOPOLOGY_EXPORT_FAILED',error=traceback.format_exc());raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and sha(T)==manifest['source_sha256'];r.update(parent_source9_restored_clean=True,elapsed=time.monotonic()-start);(H/'export-manifest.json').write_text(json.dumps(r,indent=2)+'\n')
    return r
