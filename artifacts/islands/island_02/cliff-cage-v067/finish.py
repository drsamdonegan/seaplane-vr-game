"""Final raw remesh after shaping; deliberately no projection to the old triangles."""
from pathlib import Path
import bpy,numpy as np,json,runpy,time,os,traceback
H=Path(__file__).parent;S=H.with_name('cliff-cage-v063')/'DriftwoodCove_CliffCage.blend'
def write(n,x):(H/n).write_text(json.dumps(x,indent=2)+'\n')
def run():
    lib=runpy.run_path(str(H/'raw-exterior.py'));sha=lib['sha'];arr=lib['arr'];q=json.loads((H/'config.json').read_text());assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve() and sha(S)==q['source_sha256'];assert not (H/'finished-raw-exterior.npz').exists();t=time.monotonic();report=dict(pid=os.getpid(),source_saved=False,native_accepted=False)
    try:
        d=np.load(H/'sculpted-exterior.npz');v=d['vertices'];f=d['triangles'];m=bpy.data.meshes.new('FinishedExterior67');m.from_pydata(v.tolist(),[],f.tolist());m.update();o=bpy.data.objects.new(m.name,m);bpy.context.scene.collection.objects.link(o)
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
        m.remesh_voxel_size=q['voxel_size_m'];m.remesh_voxel_adaptivity=0;m.use_remesh_preserve_volume=False;m.use_remesh_fix_poles=False;m.use_remesh_preserve_attributes=False
        write('finish-progress.json',dict(pid=os.getpid(),stage='final_remesh',elapsed=time.monotonic()-t));assert bpy.ops.object.voxel_remesh()=={'FINISHED'}
        m=o.data;m.calc_loop_triangles();v=arr(m.vertices,'co',3,np.float32);f=arr(m.loop_triangles,'vertices',3,np.int32);np.savez_compressed(H/'finished-raw-exterior.npz',vertices=v,triangles=f)
        report.update(result='FINISHED67_RAW_GEOMETRY_PENDING',vertices=len(v),triangles=len(f))
    except Exception:report.update(result='FINISHED67_ERROR',error=traceback.format_exc());raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and sha(S)==q['source_sha256'];report.update(source63_restored_clean=True,elapsed=time.monotonic()-t);write('finish-review.json',report)
    return report
