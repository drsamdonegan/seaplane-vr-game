from pathlib import Path
import json,runpy
H=Path(__file__).parent

def main(N,s,mode):
 U=N.U;sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);row=next(x for x in s['rows'] if x['label']=='Island02_Continuous69_Diagnostic');old=U.load_asset(row['facts']['mesh']);mesh=U.load_asset(s['candidate']);exp=json.loads((H/'export-manifest.json').read_text())
 if mode.startswith('DUMP'):
  scope=runpy.run_path(str(H.with_name('arch-continuity-v001')/'native-import.py'));fn=scope['dump'];fn.__globals__['DEST']='/Game/SeaplaneVR/Islands/Island02/ShoreNatural_V1';out=H/'native-arrays';out.mkdir(exist_ok=True);return fn(N,s,H,mode,out)
 def facts(m):return dict(mesh=m.get_path_name(),lods=m.get_num_lods(),triangles=[m.get_num_triangles(i) for i in range(m.get_num_lods())],sections=[m.get_num_sections(i) for i in range(m.get_num_lods())],screens=list(sub.get_lod_screen_sizes(m)),build=[sub.get_lod_build_settings(m,i).export_text() for i in range(m.get_num_lods())],collision_lod=m.get_editor_property('lod_for_collision'),collision=m.get_editor_property('body_setup').get_editor_property('collision_trace_flag').name,materials=[m.get_material(i).get_path_name() for i in range(7)])
 if mode=='LOD_INSPECT':
  r=dict(result='LOD_CONFIGURATION_INSPECTED',production=facts(old),candidate=facts(mesh));N.write(H/'lod-inspection.json',r);return r
 inspected=json.loads((H/'lod-inspection.json').read_text());assert facts(old)==inspected['production'] and facts(mesh)==inspected['candidate'];assert inspected['production']['lods']==3 and inspected['candidate']['lods']==1
 settings=[]
 for fraction,screen in zip([1,.5,.25],inspected['production']['screens']):
  setting=U.StaticMeshReductionSettings();setting.percent_triangles=fraction;setting.screen_size=screen;settings.append(setting)
 options=U.StaticMeshReductionOptions();options.auto_compute_lod_screen_size=False;options.reduction_settings=settings;assert sub.set_lods(mesh,options)==3
 for i in range(3):
  if sub.get_lod_build_settings(mesh,i).export_text()!=sub.get_lod_build_settings(old,i).export_text():sub.set_lod_build_settings(mesh,i,sub.get_lod_build_settings(old,i))
 mesh.set_editor_property('lod_for_collision',inspected['production']['collision_lod']);assert sub.set_lod_screen_sizes(mesh,inspected['production']['screens'])
 U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',exp['fbx_sha256']);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);after=facts(mesh);assert after['triangles'][0]==exp['triangles'] and after['lods']==3 and after['screens']==inspected['production']['screens'] and after['build']==inspected['production']['build'];assert after['materials']==inspected['candidate']['materials']
 path=N.ROOT/'unreal/SeaplaneVR/Content'/(mesh.get_path_name().split('.')[0][6:]+'.uasset');r=dict(result='THREE_LODS_SAVED',after=after,sha256=N.sha(path));N.write(H/'lod-build.json',r);return r
