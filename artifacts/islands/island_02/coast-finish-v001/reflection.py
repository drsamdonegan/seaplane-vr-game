"""Inspect and explicitly save production reflection data built through Unreal's Build menu."""
from pathlib import Path
import json,gzip,copy,re
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(x):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(x)))
def main(N,s,mode,observe,out):
 U=N.U;V=N.module('make_navigation_scene');world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world();content=N.ROOT/'unreal/SeaplaneVR/Content';mapname='/Game/SeaplaneVR/Maps/L_IslandJourney_V1';builtname=mapname+'_BuiltData';mapfile=content/(mapname[6:]+'.umap');builtfile=content/(builtname[6:]+'.uasset')
 captures=[]
 for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
  for c in a.get_components_by_class(U.ReflectionCaptureComponent):
   captures.append(dict(actor=a.get_path_name(),component=c.get_path_name(),guid='Protected in UE Python; not claimed inspected',source=str(c.get_editor_property('reflection_source_type')),runtime=bool(c.get_editor_property('runtime_capture'))))
 assert len(captures)==1 and not captures[0]['runtime'];dirty=[x.get_path_name() for x in list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())]
 if mode=='INSPECT_REFLECTION':
  assert not dirty;assert not (H/'reflection-before.json').exists()
  for f,name in ((mapfile,'JourneyBeforeReflection75.umap.rollback'),(builtfile,'BuiltDataBeforeReflection75.uasset.rollback')):
   backup=H/name;assert not backup.exists();backup.write_bytes(f.read_bytes());assert N.sha(backup)==N.sha(f)
  r=dict(result='REFLECTION_BEFORE_INSPECTED',captures=captures,map_sha256=N.sha(mapfile),built_data_sha256=N.sha(builtfile),dirty=dirty)
  s['reflection_before']=copy.deepcopy(s['after']);N.write(H/'reflection-before.json',r);return r
 assert mode=='SAVE_REFLECTION' and 'reflection_before' in s
 assert set(dirty)<={mapname,builtname},dirty
 assert builtname in dirty,'Build Reflection Captures must dirty its registry before save'
 V.C.equal(norm(observe()),norm(s['reflection_before']),'Reflection build preserves all observed actors/components')
 built=U.load_asset(builtname);assert built and built.get_class().get_name()=='MapBuildDataRegistry'
 assert U.EditorAssetLibrary.save_loaded_asset(built,False)
 assert U.EditorLoadingAndSavingUtils.save_map(world,mapname)
 assert U.EditorLoadingAndSavingUtils.load_map(mapname)
 actual=observe();V.C.equal(norm(actual),norm(s['reflection_before']),'Reflection save/reopen preserves complete607actor world')
 assert not U.EditorLoadingAndSavingUtils.get_dirty_map_packages() and not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
 saved=read(H/'production-manifest.json');saved.update(pre_reflection_map_sha256=saved['map_sha256'],map_sha256=N.sha(mapfile),built_data=builtname,built_data_sha256=N.sha(builtfile),reflection_rebuilt=True)
 N.write(H/'production-manifest.json',saved);s.update(production_sha=saved['map_sha256'],before=actual,after=actual)
 (H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(actual).encode(),mtime=0))
 hashes=read(H/'native-package-hashes.json');hashes[builtname]=saved['built_data_sha256'];N.write(H/'native-package-hashes.json',hashes)
 r=dict(result='PRODUCTION_REFLECTION_REBUILT_SAVED_REOPENED',dirty_before_save=dirty,captures=captures,map_sha256=saved['map_sha256'],built_data_sha256=saved['built_data_sha256'],scope='Native Build Reflection Captures followed by explicit registry and same-map save; all607observed actors/components exact. Fresh reopen and package warning check remain.',whole_goal_accepted=False)
 N.write(H/'reflection-saved.json',r);return r
