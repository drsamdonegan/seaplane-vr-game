"""Fresh saved-pilot verification and exact mature-family input inventory."""
from pathlib import Path
import json,gzip,re,os,runpy
H=Path(__file__).parent;OLD=H.with_name('near-leaf-geometry-v001');KEY='_near_leaf_family_188'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def normal(x):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(x)))
def main(N,mode,run_id):
 if mode.startswith('RUNTIME_'):return runpy.run_path(str(H/'native-runtime.py'))['main'](N,mode.removeprefix('RUNTIME_'),run_id)
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem)
 assert os.getpid()==read(N.ROOT/'gates/mcp/aaa188-near-leaf-native-1/editor-process.json')['pid'];N.clean_world()
 before=normal(O.observe(U,V));expected=normal(json.loads(gzip.decompress((H.with_name('sky-streak-v001')/'production-world.json.gz').read_bytes())))
 V.C.equal(before,expected,'Exact delivered625actor world')
 out=H/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
 r=dict(pid=os.getpid(),mode=mode,actors=len(before['actors']))
 if mode=='INSPECT':
  saved=read(OLD/'native-import.json');assert N.sha(Path(saved['asset']))==saved['sha256'];mesh=U.load_asset(saved['after']['path'])
  T=runpy.run_path(str(H.with_name('terrain-distance-v001')/'mesh-tools.py'));B=runpy.run_path(str(H.with_name('canopy-distance-v001')/'mesh-tools.py'))
  V.C.equal(T['facts'](N,mesh),saved['after'],'Fresh candidate metadata');V.C.equal([B['signature'](N,mesh,i) for i in range(4)],read(OLD/'aaa187-import/candidate-signatures.json'),'Fresh candidate full render buffers')
  variants=read(H.with_name('twig-continuity-v001')/'variants.json')['variants'];groups=[]
  build={Path(row['path']).as_posix().lower():row for row in read(N.ROOT/'gates/journey-package/build-new-island-sky-seam-1/build-inputs.json')['sources']}
  for row in read(H.with_name('home-render-cost-v001')/'visible-home-instances.json'):
   if not row['label'].startswith('NAV_Veg_'):continue
   c=U.find_object(None,row['component']);assert c.static_mesh.get_path_name()==row['mesh'] and c.get_instance_count()==row['instances']
   if c.static_mesh.get_num_triangles(0)!=258427:continue
   spec=next(x for x in variants if c.static_mesh.get_name()==x['new_name']+'_MidHold01_WoodLite01')
   file=N.ROOT/'unreal/SeaplaneVR/Content'/(row['mesh'].split('.')[0][6:]+'.uasset');assert N.sha(file)==build[file.as_posix().lower()]['sha256']
   src=H.with_name('twig-continuity-v001')/spec['name'];manifest=read(src/'manifest.json');assert N.sha(src/'DriftwoodCove_TwigContinuity01.blend')==manifest['blend_sha256']
   fact=T['facts'](N,c.static_mesh);assert fact['triangles']==[258427,8116,8116,8116]
   groups.append(dict(row,name=spec['name'],source_object=spec['new_name'],source=str(src/'DriftwoodCove_TwigContinuity01.blend'),source_sha256=manifest['blend_sha256'],source_export=str(src/'export-1/manifest.json'),native_asset_sha256=N.sha(file),native_facts=fact))
  assert len(groups)==18 and sum(x['instances'] for x in groups)==3805;N.write(H/'family-inputs.json',groups)
  N.write(H/'pilot-fresh-verification.json',dict(result='SAVED_R2_FRESH_NATIVE_PASS',pid=os.getpid(),sha256=saved['sha256'],candidate=saved['after']['path'],metadata_and_render_buffers_exact=True))
  r.update(result='NEAR_LEAF_FAMILY_INPUTS_INSPECTED',mature_groups=18,mature_plants=3805,pilot_reloaded_exact=True);setattr(U,KEY,True)
 elif mode=='CLOSE':
  assert getattr(U,KEY,False);assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);N.clean_world();V.C.equal(normal(O.observe(U,V)),expected,'Production unchanged before closing')
  r.update(result='NEAR_LEAF_FAMILY_INSPECTION_CLOSED');N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
 else:raise ValueError(mode)
 V.C.equal(normal(O.observe(U,V)),expected,'Read-only inspection retained production');N.write(out/'result.json',r);return json.dumps(r)
