"""Raw voxel surface, no remesher smoothing/projection/adaptive simplification."""
from pathlib import Path
import bpy,numpy as np,json,time,os,hashlib,traceback
H=Path(__file__).parent;S=H.with_name('cliff-cage-v063')/'DriftwoodCove_CliffCage.blend'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,x):(H/n).write_text(json.dumps(x,indent=2)+'\n')
def arr(c,k,w,d):
    a=np.empty(len(c)*w,d);c.foreach_get(k,a);return a.reshape(-1,w)
def run():
    q=json.loads((H/'config.json').read_text());assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve() and sha(S)==q['source_sha256'];assert not (H/'raw-exterior.npz').exists();t=time.monotonic();report=dict(pid=os.getpid(),source_saved=False,native_accepted=False)
    try:
        p=H.with_name('cliff-cage-v065')/'original-union.npz';d=np.load(p);v=d['vertices'];f=d['triangles'];m=bpy.data.meshes.new('RawExterior67');m.from_pydata(v.tolist(),[],f.tolist());m.update();o=bpy.data.objects.new(m.name,m);bpy.context.scene.collection.objects.link(o)
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
        m.remesh_voxel_size=q['voxel_size_m'];m.remesh_voxel_adaptivity=q['adaptivity'];m.use_remesh_preserve_volume=q['preserve_volume'];m.use_remesh_fix_poles=q['fix_poles'];m.use_remesh_preserve_attributes=False
        write('raw-progress.json',dict(pid=os.getpid(),stage='raw_voxel_remesh',input_vertices=len(v),input_triangles=len(f),elapsed=time.monotonic()-t))
        operation=bpy.ops.object.voxel_remesh();assert operation=={'FINISHED'}
        m=o.data;m.calc_loop_triangles();v=arr(m.vertices,'co',3,np.float32);f=arr(m.loop_triangles,'vertices',3,np.int32);np.savez_compressed(H/'raw-exterior.npz',vertices=v,triangles=f)
        report.update(result='RAW67_PREPARED_UNQUALIFIED',vertices=len(v),triangles=len(f),bounds=[v.min(0).tolist(),v.max(0).tolist()],input_sha256=sha(p),config=q)
    except Exception:report.update(result='RAW67_ERROR',error=traceback.format_exc());raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and sha(S)==q['source_sha256'];report.update(source63_restored_clean=True,elapsed=time.monotonic()-t);write('raw-review.json',report)
    return report
