"""Reversible production preview of the measured, source-preserving lighting partition."""
from pathlib import Path
import json,gzip,copy,os,re
import unreal as U
from importlib.util import spec_from_file_location,module_from_spec
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'gates/mcp/lighting-shared-close-1'
SOURCE=ROOT/'artifacts/environment/cliff-lighting-sectors-v2'
DEST='/Game/SeaplaneVR/Environment/LightingSectors_V1'
ACTOR='/Game/SeaplaneVR/Maps/L_IslandJourney_V1.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_226'
def module(name,file):
    s=spec_from_file_location(name,ROOT/'scripts/game'/file);m=module_from_spec(s);s.loader.exec_module(m);return m
def main(mode,run_id):
    W=module('_sector_scene_shared','water_discontinuity.py');A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
    S.require(mode in ['PREVIEW','CHECK','RESTORE','READ_0','READ_1','READ_2','SAVE','AUDIT','CLOSE'],'Fixed scene operation')
    S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id),'Safe evidence ID');out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve evidence');out.mkdir(parents=True)
    pins=S.read(BASE/'result.json')['packages'];before=json.loads(gzip.decompress((BASE/'world-after.json.gz').read_bytes()))
    paths=[DEST+'/'+r['name'] for r in S.read(SOURCE/'native-lod0-verification.json')['sectors']]
    saved=mode in ['AUDIT','CLOSE'];expected=S.read(ROOT/'gates/mcp/lighting-sector-scene-save-1/result.json')['packages'] if saved else pins
    S.require(A.packages()==expected,'Exact saved production required')
    S.require(set(O.dirty_package_names(U))<=set(paths)|({S.MAP} if mode!='PREVIEW' else set()),'Scoped sector/preview dirt')
    level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem)
    S.require(not level.is_in_play_in_editor(),'Editor preview only')
    level.editor_set_game_view(True)
    if mode=='RESTORE':
        S.require(level.load_level(S.MAP),'Reload exact saved production');level.editor_set_game_view(True);S.compare_world(O.observe(U,N),before,N.C)
    else:
        actor=U.find_object(None,ACTOR);S.require(actor is not None,'Exact original actor')
        meshes=[U.load_asset(p) for p in paths];S.require(all(m and m.get_num_lods()==1 and m.get_editor_property('light_map_coordinate_index')==2 and m.get_editor_property('light_map_resolution')==1024 for m in meshes),'Verified retained-surface layout')
        if mode=='PREVIEW':
            S.compare_world(O.observe(U,N),before,N.C)
            for view in ['beach','aerial']:
                cost=S.read(ROOT/f'gates/mcp/lighting-sectors-cost-{view}-1/result.json');S.require(cost['result']=='LIGHTING_SECTORS_COST_PASS' and not cost['restore_errors'],'Restored native cost measurement required')
            for mesh in meshes[1:]:
                clone=actors.duplicate_actor(actor,N.world(U),U.Vector());S.require(clone is not None,'Duplicate original render properties')
                clone.set_actor_label('LightingSector_'+mesh.get_name());clone.set_editor_property('tags',['lighting-sector:v1'])
                c=clone.get_component_by_class(U.StaticMeshComponent);c.set_editor_property('component_tags',['lighting-sector:'+mesh.get_name()]);S.require(c.set_static_mesh(mesh),'Bind exact submerged sector')
            actor.modify();c=actor.get_component_by_class(U.StaticMeshComponent);c.modify();S.require(c.set_static_mesh(meshes[0]),'Bind exact above-water sector')
            level.editor_set_game_view(True)
        after=O.observe(U,N);normalized=copy.deepcopy(after);extras=set(after['actors'])-set(before['actors']);S.require(len(extras)==2,'Exactly two added render actors')
        original=before['actors'][ACTOR];original_c=next(iter(original['components'].values()))
        for ap in extras:
            row=normalized['actors'].pop(ap);S.require(row['tags']==['lighting-sector:v1'],'Exact owned sector tag')
            cp,c=next(iter(row['components'].items()));S.require(c['mesh'] in [m.get_path_name() for m in meshes[1:]],'Exact submerged mesh')
            c['actor']=ACTOR;c['mesh']=original_c['mesh'];c['tags']=original_c['tags'];N.C.equal(c,original_c,'All render/collision/material properties preserved')
            row['components']=original['components'];row['label']=original['label'];row['tags']=original['tags'];N.C.equal(row,original,'Original actor transform and properties preserved')
        cp=next(iter(normalized['actors'][ACTOR]['components']));normalized['actors'][ACTOR]['components'][cp]['mesh']=original_c['mesh'];S.compare_world(normalized,before,N.C)
        F.world_file(out/'world-after.json.gz',after)
        if mode.startswith('READ_'):
            module('_sector_scene_lod_read','cliff_lightmap_lods_native.py').read_lod(meshes[int(mode[-1])],0,out,S,F,3)
        lighting=[]
        for a in [actor]+[U.find_object(None,p) for p in extras]:
            c=a.get_component_by_class(U.StaticMeshComponent)
            S.require(not c.get_editor_property('override_light_map_res') and c.get_editor_property('lightmap_type')==U.LightmapType.DEFAULT,'Use verified mesh surface allocation')
            lighting.append(dict(actor=a.get_path_name(),resolution=c.static_mesh.get_editor_property('light_map_resolution')))
        F.write(out/'lighting.json',lighting)
    if mode=='SAVE':
        S.require(S.read(SOURCE/'retained-native-lod0-verification.json')['status']=='PASS','Final native render verification')
        S.require(S.read(SOURCE/'layout-verification.json')['status']=='PASS','Full source layout/padding proof')
        S.require(S.read(ROOT/'gates/lightmap-allocation/sector-review.json')['status']=='ACCEPT_PREPARATION_ONLY','Held native review required')
        for m in meshes:S.require(U.EditorAssetLibrary.save_loaded_asset(m,False),'Explicit sector save')
        S.require(level.save_current_level(),'Explicit production map save')
    current=A.packages()
    if mode=='SAVE':
        additions={'SeaplaneVR/Environment/LightingSectors_V1/'+m.get_name()+'.uasset' for m in meshes}
        S.require(set(current)-set(pins)==additions and set(pins)<=set(current),'Exactly three added packages')
        S.require(all(current[k]==v for k,v in pins.items() if k!=A.MAPFILE),'All unrelated saved bytes preserved')
    else:S.require(current==expected,'Only SAVE may change production bytes')
    if saved or mode=='SAVE':S.require(not O.dirty_package_names(U),'Clean saved state required')
    result=dict(result='LIGHTING_SECTOR_SCENE_'+mode+'_PASS',pid=os.getpid(),dirty=O.dirty_package_names(U),bake_attempted=False,production_saved=saved or mode=='SAVE',packages=current,actors=len(O.observe(U,N)['actors']))
    F.write(out/'result.json',result)
    if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    return json.dumps({k:v for k,v in result.items() if k!='packages'})
