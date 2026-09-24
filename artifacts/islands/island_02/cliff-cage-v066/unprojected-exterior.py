"""Temporary continuous exterior from actual63 terrain, with independent rollback.

The voxel operation intentionally changes topology. UVs, materials, gameplay and
tree support will require requalification. This study does not save a source blend.
"""
from pathlib import Path
import bpy,numpy as np,json,runpy,time,hashlib,os,traceback
H=Path(__file__).parent;S=H.with_name('cliff-cage-v063')/'DriftwoodCove_CliffCage.blend'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,d):(H/n).write_text(json.dumps(d,indent=2)+'\n')
def arr(c,k,w,d):
    a=np.empty(len(c)*w,d);c.foreach_get(k,a);return a.reshape(-1,w)
def run():
    q=json.loads((H/'unprojected-config.json').read_text());assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve() and sha(S)==q['source_sha256'];assert not (H/'unprojected-exterior.npz').exists();started=time.monotonic();result=dict(pid=os.getpid(),source_saved=False,native_accepted=False)
    try:
        d=np.load(H.with_name('cliff-cage-v065')/'original-union.npz');v=d['vertices'];f=d['triangles'];mesh=bpy.data.meshes.new('ContinuousExterior66Study');mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update();obj=bpy.data.objects.new(mesh.name,mesh);bpy.context.scene.collection.objects.link(obj)
        bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
        mesh.remesh_voxel_size=q['voxel_size_m'];mesh.remesh_voxel_adaptivity=q['adaptivity'];mesh.use_remesh_preserve_volume=q['preserve_volume'];mesh.use_remesh_preserve_attributes=False;mesh.use_remesh_fix_poles=True
        write('unprojected-progress.json',dict(pid=os.getpid(),stage='voxel_remesh',input_vertices=len(v),input_triangles=len(f),elapsed=time.monotonic()-started))
        bpy.ops.object.voxel_remesh();mesh=obj.data;mesh.calc_loop_triangles();v=arr(mesh.vertices,'co',3,np.float32);f=arr(mesh.loop_triangles,'vertices',3,np.int32)
        np.savez_compressed(H/'unprojected-exterior.npz',vertices=v,triangles=f)
        result.update(result='UNPROJECTED_CONTINUOUS66_EXTERIOR_PREPARED',vertices=len(v),triangles=len(f),bounds=[v.min(0).tolist(),v.max(0).tolist()])
        write('unprojected-progress.json',dict(result,stage='reference_field',elapsed=time.monotonic()-started))
        lib=runpy.run_path(str(H.with_name('cliff-cage-v064')/'scan-beds-study.py'));lib['deform'].__globals__['H']=H;env=dict(np.load(H.with_name('cliff-cage-v064')/'radial-envelope.npz'));plants=[list(o.location) for o in bpy.data.objects if o.name.startswith('Island02_Tree_')]
        new,weight=lib['deform'](v,env,'scan-beds',plants)
        np.savez_compressed(H/'unprojected-scanned-exterior.npz',vertices=new,reference_vertices=v,triangles=f,weight=weight)
        result.update(scanned_changed_vertices=int(np.any(new!=v,axis=1).sum()),scanned_maximum_displacement_m=float(np.linalg.norm(new-v,axis=1).max()),scope='Temporary continuous mesh and broad radial scanned-relief trial; not qualified geometry, tree support, contacts, UVs, normals or native scene.')
    except Exception:
        result['result']='UNPROJECTED_CONTINUOUS66_ERROR';result['error']=traceback.format_exc();raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and sha(S)==q['source_sha256'];result['source63_restored_clean']=True;result['elapsed']=time.monotonic()-started;write('unprojected-review.json',result)
    return result
