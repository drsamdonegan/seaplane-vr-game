"""Blender MCP: correct opposing smooth normals without moving source vertices."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/beach-stone-patch-conformed-v2'
def main():
    assert not OUT.exists(),'Preserve final source'
    source=ROOT/'artifacts/environment/beach-stone-patch-conformed-v1'
    bpy.ops.wm.open_mainfile(filepath=str(source/'BeachStonePatchConformed.blend'),use_scripts=False,load_ui=False)
    report={}
    for name in ['SM_BeachStonePatch','SM_BeachStonePatch_LOD1','SM_BeachStonePatch_LOD2']:
        m=bpy.data.objects[name].data;xyz=np.array([v.co[:] for v in m.vertices]);faces=np.array([p.vertices[:] for p in m.polygons]);cross=np.cross(xyz[faces[:,1]]-xyz[faces[:,0]],xyz[faces[:,2]]-xyz[faces[:,0]]);changed=set();iterations=[]
        for _ in range(16):
            normals=np.array([n.vector[:] for n in m.corner_normals]).reshape(-1,3,3);bad=np.flatnonzero(np.sum(cross*normals.mean(1),axis=1)<=0);iterations.append(len(bad))
            if not len(bad):break
            for i in bad:m.polygons[int(i)].use_smooth=False;changed.add(int(i))
            m.update();bpy.context.view_layer.update()
        else:raise RuntimeError('Normal correction did not converge')
        assert np.array_equal(xyz,np.array([v.co[:] for v in m.vertices]))
        report[name]=dict(flat_faces_corrected=len(changed),iterations=iterations,geometry_unchanged=True)
    OUT.mkdir(parents=True);bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'BeachStonePatchConformed.blend'))
    manifest=json.loads((source/'manifest.json').read_text());manifest.update(source_cycles_used=3,stage='READY_FOR_NATIVE_PREFLIGHT',normal_correction=report,candidate_sha256=hashlib.sha256((OUT/'BeachStonePatchConformed.blend').read_bytes()).hexdigest())
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    review=runpy.run_path(str(ROOT/'scripts/game/conform_beach_stone_patch.py'))['review']('conformed-source-final.png',OUT)
    exported=runpy.run_path(str(ROOT/'scripts/game/export_beach_stone_patch.py'))['main']()
    return dict(normal_correction=report,review=review,export=exported)
