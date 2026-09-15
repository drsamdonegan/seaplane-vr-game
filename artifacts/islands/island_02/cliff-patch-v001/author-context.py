"""Blender MCP: append the single qualified crop into a separate retained-scene study."""
from pathlib import Path
import bpy,json,runpy,hashlib
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
    parent=ROOT/'artifacts/islands/island_02/canopy-v021/DriftwoodCove_Canopy.blend'
    patch=OUT/'DriftwoodCove_CliffPatch.blend';target=OUT/'DriftwoodCove_CliffPatchContext.blend'
    assert Path(bpy.data.filepath).resolve()==parent.resolve() and not bpy.data.is_dirty and not target.exists()
    assert sha(parent)=='b2d43575d3e058c6a36f4003a7db7dcce4ce3b780ddd43e1842a4cfd8d2f7b37'
    assert sha(patch)==json.loads((OUT/'manifest.json').read_text())['source_sha256']
    signature=runpy.run_path(str(ROOT/'artifacts/islands/island_02/massing-v030/author-qualified-source.py'))['signature']
    def snapshot():
        cache={};rows={}
        for o in bpy.data.objects:
            key=o.data.as_pointer()
            if key not in cache:cache[key]=signature(o)
            rows[o.name]=dict(cache[key],matrix=[list(row) for row in o.matrix_world])
        return rows
    before=snapshot();assert len(before)==840
    with bpy.data.libraries.load(str(patch),link=False) as (src,dst):
        assert src.objects==['SM_Island02_CliffFootPatch_A'];dst.objects=src.objects
    for o in dst.objects:bpy.context.scene.collection.objects.link(o)
    after=snapshot();assert len(after)==841 and all(after[n]==r for n,r in before.items())
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and snapshot()==after
    report=dict(result='SINGLE_PATCH_CONTEXT_SAVED_REOPENED',source_sha256=sha(target),parent_sha256=sha(parent),patch_sha256=sha(patch),objects=841,unchanged_objects=840,unchanged_plant_poses=822,retained=False)
    (OUT/'context-manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    (OUT/'context-readback.json').write_text(json.dumps(dict(source_sha256=sha(target),signatures=after),indent=2)+'\n')
    return report
