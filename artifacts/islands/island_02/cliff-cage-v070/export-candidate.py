"""Export the unchanged saved69 candidate for diagnostic native review, not promotion."""
from pathlib import Path
import bpy,numpy as np,json,runpy,time,os,hashlib,traceback
H=Path(__file__).parent;P=H.with_name('cliff-cage-v069');S=P/'DriftwoodCove_AngularStudy.blend'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n')
def run():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve();manifest=json.loads((P/'source-manifest.json').read_text());assert sha(S)==manifest['source_sha256'];assert not (H/'SM_Island02_Continuous69.fbx').exists();start=time.monotonic()
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;signature=json.loads(json.dumps(G['signature'](o)));assert signature==json.loads((P/'source-readback.json').read_text())['terrain_signature']
    snap=runpy.run_path(str(H.with_name('cliff-cage-v067')/'save-study.py'))['plant_snapshot'](G['signature']);assert snap==json.loads((P/'source-readback.json').read_text())['plant_signatures']
    v=arr(m.vertices,'co',3,np.float32);f=arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3);normals=arr(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3);roles=arr(m.polygons,'material_index',1,np.int32);uv=arr(m.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2)
    native=v*np.array([100,-100,100],np.float32);native_normals=normals*np.array([1,-1,1],np.float32);minimum=float('inf');maxangle=0.;bad=0;zero=0
    for offset in range(0,len(f),200000):
        faces=f[offset:offset+200000];xyz=v[faces].astype(float);gn=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]);gn/=np.linalg.norm(gn,axis=1)[:,None];cn=normals[offset:offset+200000].astype(float);length=np.linalg.norm(cn,axis=2);zero+=int((length<.5).sum());cn/=length[:,:,None];angles=np.degrees(np.arccos(np.clip((cn*gn[:,None]).sum(2),-1,1)));maxangle=max(maxangle,float(angles.max()));bad+=int((angles>8.01).sum());nt=native[faces].astype(float);area=.5*np.linalg.norm(np.cross(nt[:,1]-nt[:,0],nt[:,2]-nt[:,0]),axis=1);minimum=min(minimum,float(area.min()))
    assert zero==0 and bad==0 and np.isfinite(normals).all() and minimum>0
    np.savez_compressed(H/'native-expectations.npz',vertices_cm=native,triangles=f,normals=native_normals,material_indices=roles,corner_uv=uv)
    row=dict(name=o.name,native_name=o.name,vertices=len(v),triangles=len(f),material_slots=[x.name for x in m.materials],section_triangles={str(i):int((roles==i).sum()) for i in range(len(m.materials))})
    report=dict(result='EXPORT69_STARTED',source=str(S),source_sha256=manifest['source_sha256'],pid=os.getpid(),normal_maximum_face_deviation_deg=maxangle,corners_over_8_01_degrees=bad,zero_corner_normals=zero,minimum_native_area_cm2=minimum,full_footprint_failed_trees=233,native_accepted=False,production_promoted=False)
    write('export-progress.json',report)
    try:
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
        path=H/(o.name+'.fbx')
        bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=True,path_mode='STRIP',embed_textures=False)
        row['fbx_sha256']=sha(path);row['fbx_bytes']=path.stat().st_size;report.update(result='SAVED69_DIAGNOSTIC_CANDIDATE_EXPORTED',meshes=[row],expectations_sha256=sha(H/'native-expectations.npz'),scope='Unchanged saved69 exported for visual/cost diagnosis;233full-footprint defects and unqualified materials/routes remain. Not root-complete or production acceptance.')
    except Exception:report.update(result='CANDIDATE69_EXPORT_FAILED',error=traceback.format_exc());raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and sha(S)==manifest['source_sha256'];assert json.loads(json.dumps(G['signature'](bpy.data.objects[row['name']])))==signature;report.update(source69_restored_exact=True,elapsed=time.monotonic()-start);write('export-manifest.json',report)
    return report
