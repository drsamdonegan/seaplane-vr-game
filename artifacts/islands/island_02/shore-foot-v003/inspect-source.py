"""Inspect saved source2 and resolution of the two candidate shoreline strips."""
from pathlib import Path
import bpy,numpy as np,json,os,runpy,hashlib
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game');C=R/'gates/mcp/aaa04-shore-foot-source-3';q=json.loads((H/'config.json').read_text());S=H.parent/q['parent_source']
def run():
    assert os.getpid()==json.loads((C/'blender-mcp-process.json').read_text(encoding='utf-8-sig'))['pid'];assert not bpy.data.is_dirty and not bpy.data.filepath
    with S.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==q['parent_sha256']
    bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False);G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];o=bpy.data.objects[q['object']];m=o.data;expected=json.loads((S.parent/'source-readback.json').read_text());assert json.loads(json.dumps(G['signature'](o)))==expected['terrain_signature'];assert runpy.run_path(str(H.with_name('cliff-cage-v067')/'save-study.py'))['plant_snapshot'](G['signature'])==expected['plant_signatures']
    v=arr(m.vertices,'co',3,np.float32)*[1,-1,1];f=arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3);roles=arr(m.polygons,'material_index',1,np.int32);surveys=[]
    for p in q['patches']:
        x0,_,_,x1=p['x_fade_m'];y0,_,_,y1=p['y_fade_m'];mask=(v[:,0]>x0)&(v[:,0]<x1)&(v[:,1]>y0)&(v[:,1]<y1)&(v[:,2]>-9)&(v[:,2]<7);faces=np.all(mask[f],axis=1)&(roles==0);t=v[f[faces]];e=np.concatenate([np.linalg.norm(t[:,i]-t[:,(i+1)%3],axis=1) for i in range(3)]);surveys.append(dict(name=p['name'],vertices=int(mask.sum()),fully_contained_rock_faces=int(faces.sum()),edge_lengths_m=np.quantile(e,[0,.5,.9,.99,1]).tolist()))
    result=dict(result='SHORE3_PARENT_PATCHES_INSPECTED',pid=os.getpid(),source=str(S),parent_sha256=q['parent_sha256'],surveys=surveys,objects=len(bpy.data.objects),all822_plants_exact=True,terrain_exact=True)
    (H/'source-inspection.json').write_text(json.dumps(result,indent=2)+'\n');return result
