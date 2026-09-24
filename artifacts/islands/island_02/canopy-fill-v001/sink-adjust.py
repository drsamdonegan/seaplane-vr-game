"""One added tree's lower origin shares the root fit with the existing native WPO budget."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy,os
H=Path(__file__).parent
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
 src=json.loads((H/'root-source-v02-manifest.json').read_text());assert sha(src['source'])==src['source_sha256'];target=H/'DriftwoodCove_CanopyFill03.blend';assert not target.exists();bpy.ops.wm.open_mainfile(filepath=src['source'],use_scripts=False,load_ui=False)
 failures=json.loads((H/'root-displacement-review.json').read_text())['failures'];assert [r['index'] for r in failures]==[116]
 row=next(p for p in src['placements'] if p['index']==116);o=bpy.data.objects['CanopyFill01_0116'];mod=o.modifiers[0];sockets={s.name:s.identifier for s in mod.node_group.interface.items_tree if s.item_type=='SOCKET' and s.in_out=='INPUT'};depth=getattr(mod.properties.inputs,sockets['Root Depth']);width=getattr(mod.properties.inputs,sockets['Root Width']).value;original_depth=depth.value;old=np.asarray(o.matrix_world);v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);foot=v[v[:,2]<=.03];F=runpy.run_path(str(H.with_name('root-contact-v001')/'smooth-fit.py'));before=F['deform'](foot,width,original_depth)@old[:3,:3].T+old[:3,3]
 sink=.31;o.location.z-=sink;depth.value=original_depth-sink/o.scale.z;o['root_depth_local_cm']=depth.value*100;bpy.context.view_layer.update();new=np.asarray(o.matrix_world);after=F['deform'](foot,width,depth.value)@new[:3,:3].T+new[:3,3];error=float(np.abs(before-after).max());assert error<2e-5 and depth.value>0
 row['location_m'][2]-=sink;row['z']-=sink;row['root_depth_local_cm']=depth.value*100;row['additional_sink_m']=sink
 for bound in row['bounds_m']:bound[2]-=sink
 bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and len(bpy.context.scene.objects)==176
 obj=bpy.data.objects['CanopyFill01_0116'];assert abs(obj.location.z-row['location_m'][2])<.0001;assert sha(src['source'])==src['source_sha256']
 for path,digest in src['linked_dependencies'].items():assert sha(path)==digest
 src.update(result='CANOPY_FILL03_ROOT_SOURCE_SAVED_REOPENED',source=str(target),source_sha256=sha(target),pid=os.getpid(),previous_root_source_sha256=src['source_sha256'],native_verified=False,origin_adjustment=dict(index=116,lowered_m=sink,maximum_base_footprint_change_m=error,reason='Keep all4LOD root displacements plus10cm breeze below the existing130cm material clamp; only this new tree canopy translates31cm. Existing1162plants unchanged.'))
 (H/'root-source-manifest.json').write_text(json.dumps(src,indent=2));return {k:v for k,v in src.items() if k not in ('placements','linked_dependencies')}
