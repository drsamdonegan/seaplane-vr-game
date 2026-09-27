"""Apply the visually reviewed rim correction to a versioned final Blender source."""
from pathlib import Path
import bpy,os,json,hashlib,runpy,math
import numpy as np
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 assert os.getpid()==read(H/'final-blender-owner.json')['pid'];assert not bpy.data.is_dirty
 assert not bpy.data.filepath and {o.name for o in bpy.data.objects}=={'Camera','Cube','Light'}
 source=H/'HomeRootContacts02.blend';proof=read(H/'source-manifest.json');assert sha(source)==proof['sha256'];bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
 row=read(H/'visible-rim-correction.json');assert read(H/'saved-manifest.json')['visible_ledge']==row;obj=bpy.data.objects['HomeRoot_07_0142'];old=json.loads(obj['root_parameters']);p=row['position_cm'];obj.location=(p[0]/100,-p[1]/100,p[2]/100);old.update(position_cm=p,width_delta=row['width_delta'],depth_local_cm=row['depth_local_cm'],translation_cm=row['translation_from_original_cm'],supports=[row['support']],maximum_scanned_soil_above_ground_cm=row['residual_cm'],visual_correction='visible-rim-correction.json')
 obj['root_parameters']=json.dumps(old,sort_keys=True);mod=obj.modifiers[0];g=mod.node_group;inputs=[n for n in g.interface.items_tree if n.item_type=='SOCKET' and n.in_out=='INPUT'];values={n.name:n.identifier for n in inputs};print(values)
 # The existing node group exposes RootWidth and Sink under its descriptive source names.
 sockets=[n for n in inputs if n.socket_type=='NodeSocketFloat'];assert len(sockets)==2
 for n in sockets:
  prop=getattr(mod.properties.inputs,n.identifier)
  if abs(prop.value-.65)<1e-5:prop.value=1+row['width_delta']
  elif abs(prop.value-.63)<1e-5:prop.value=row['depth_local_cm']/100
  else:raise AssertionError((n.name,prop.value))
 A=runpy.run_path(str(H/'author.py'));F=runpy.run_path(str(H.with_name('root-contact-v001')/'smooth-fit.py'));m=obj.data;v=A['array'](m.vertices,'co',3);loops=A['array'](m.loops,'vertex_index',1,np.int32);norm=A['array'](m.corner_normals,'vector',3);mod.show_viewport=True;bpy.context.view_layer.update();ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());actual=ev.to_mesh()
 try:
  a=A['array'](actual.vertices,'co',3);n=A['array'](actual.corner_normals,'vector',3);expected=F['deform'](v,1,.2);normal=F['normals'](v,loops,norm,1,.2);pe=float(abs(a-expected).max());ne=float(np.linalg.norm(n-normal,axis=1).max());assert pe<2e-5 and ne<3e-4;assert np.array_equal(a[v[:,2]>=.65],v[v[:,2]>=.65])
 finally:ev.to_mesh_clear();mod.show_viewport=False
 fit=read(H/'fit-proposal.json');idx=next(i for i,r in enumerate(fit['rows']) if (r['group'],r['instance'])==(7,142));fit['rows'][idx]=old;fit['visual_rim_correction']=row;(H/'fit-final.json').write_text(json.dumps(fit,indent=2));bpy.context.scene['fit_proposal_sha256']=sha(H/'fit-final.json');bpy.context.scene['visual_correction_sha256']=sha(H/'visible-rim-correction.json');bpy.context.scene['scope']='Final 3785 home root controls. 96 whole-tree translations; canopy geometry, yaw and scale retained. Rendered rim support supersedes first-fit g7i142.'
 target=H/'HomeRootContacts02Final.blend';assert not target.exists();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);digest=sha(target);bpy.ops.wm.open_mainfile(filepath=str(target),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty and len([o for o in bpy.data.objects if o.name.startswith('HomeRoot_')])==3785
 result=dict(result='FINAL_REVIEWED_ROOT_SOURCE_SAVED_REOPENED',source=target.name,sha256=digest,fit_sha256=sha(H/'fit-final.json'),visual_correction_sha256=sha(H/'visible-rim-correction.json'),position_error_m=pe,normal_error=ne,translated_trees=96,maximum_translation_cm=max(math.dist(r['position_cm'],r['original_position_cm']) for r in fit['rows'] if 'position_cm' in r),source_only=True)
 (H/'source-final-manifest.json').write_text(json.dumps(result,indent=2));return result
