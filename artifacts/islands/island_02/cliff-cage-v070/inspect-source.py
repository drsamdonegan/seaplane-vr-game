from pathlib import Path
import bpy,numpy as np,json,hashlib,os,runpy
H=Path(__file__).parent;P=H.with_name('cliff-cage-v069');S=P/'DriftwoodCove_AngularStudy.blend'
def run():
    assert Path(bpy.data.filepath).resolve()==S.resolve() and not bpy.data.is_dirty
    with S.open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
    assert digest==json.loads((P/'source-manifest.json').read_text())['source_sha256']
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));readback=json.loads((P/'source-readback.json').read_text())
    obj=bpy.data.objects['SM_Island02_Continuous69'];assert json.loads(json.dumps(G['signature'](obj)))==readback['terrain_signature']
    snap=runpy.run_path(str(H.with_name('cliff-cage-v067')/'save-study.py'))['plant_snapshot'](G['signature']);assert snap==readback['plant_signatures']
    types={}
    for o in bpy.data.objects:
        if not o.name.startswith('Island02_Tree_') or o.data.name in types:continue
        v=G['array'](o.data.vertices,'co',3,np.float32);low=v[:,2].min();z=np.sort(np.unique(np.round(v[:,2],4)))
        types[o.data.name]=dict(example=o.name,vertices=len(v),materials=[m.name for m in o.data.materials],bounds=[v.min(0).tolist(),v.max(0).tolist()],lowest_levels=z[:25].tolist(),lower_vertex_counts={str(a):int((v[:,2]<low+a).sum()) for a in [.001,.01,.03,.1,.2,.5]},example_scale=list(o.scale))
    result=dict(result='SAVED69_INSPECTED_EXACT',pid=os.getpid(),source_sha256=digest,objects=len(bpy.data.objects),trees=len(snap),types=types,root638=snap['Island02_Tree_0638'],source_clean=not bpy.data.is_dirty)
    (H/'source-inspection.json').write_text(json.dumps(result,indent=2)+'\n');return {k:v for k,v in result.items() if k not in ['types','root638']}|dict(types=list(types))
