"""Inspect the exact parent and reused scan sources before authoring the next layout."""
from pathlib import Path
import bpy,os,json,runpy,hashlib
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game');C=R/'gates/mcp/aaa04-shore-blocks-source-2'
S=H.with_name('shore-foot-v002')/'DriftwoodCove_ShoreFoot.blend'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
    assert os.getpid()==json.loads((C/'blender-mcp-process.json').read_text(encoding='utf-8-sig'))['pid']
    assert not bpy.data.is_dirty and not bpy.data.filepath
    assert sha(S)=='52dcf230ea41d9a282dc79985481d00f112eb45181210bc54a37ed038506d726'
    bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False)
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));snap=runpy.run_path(str(H.with_name('cliff-cage-v067')/'save-study.py'))['plant_snapshot'];expected=json.loads((S.parent/'source-readback.json').read_text())
    assert snap(G['signature'])==expected['plant_signatures'];assert json.loads(json.dumps(G['signature'](bpy.data.objects['SM_Island02_Continuous69'])))==expected['terrain_signature']
    assets=json.loads((H.with_name('shore-blocks-v001')/'placements.json').read_text())['assets']
    for name,a in assets.items():assert sha(Path(a['source']))==a['sha256'],name
    r=dict(result='BLOCKS2_PARENT_AND_REUSED_ASSETS_INSPECTED',pid=os.getpid(),source=str(S),sha256=sha(S),objects=len(bpy.data.objects),all822_plants_exact=True,terrain_exact=True,reused_assets=assets,clean=not bpy.data.is_dirty)
    (H/'source-inspection.json').write_text(json.dumps(r,indent=2)+'\n');return {k:v for k,v in r.items() if k!='reused_assets'}
