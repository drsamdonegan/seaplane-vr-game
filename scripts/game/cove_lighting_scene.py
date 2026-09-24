"""Production integration after native surface, layout, cost and held-view review."""
from pathlib import Path
from collections import Counter
import copy,gzip,json,os,re
import unreal as U
from importlib.util import spec_from_file_location,module_from_spec
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'gates/mcp/cliff01-lm-scene-fresh-close-1'
SOURCE=ROOT/'artifacts/environment/cove-lighting-v1'


def module(name,file):
    s=spec_from_file_location(name,ROOT/'scripts/game'/file);m=module_from_spec(s);s.loader.exec_module(m);return m


def main(mode,run_id,settings=None):
    W=module('_cove_scene_shared','water_discontinuity.py');A,S,N,O,F=W.A,W.S,W.N,W.O,W.F;M=module('_cove_inventory','cove_lighting_native.py')
    if settings:M.configure(settings)
    source=M.SOURCE;groups,rows=M.inventory(S)
    S.require(mode in ['PREVIEW','CHECK','RESTORE','SAVE','AUDIT','CLOSE'],'Bounded cove integration');S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id),'Safe receipt');out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Retain evidence');out.mkdir(parents=True)
    profile,pins,before=M.baseline(S);prefix=profile['native_run_prefix'];tag=profile.get('actor_tag','cove-lighting:v1');component_tag=profile.get('component_tag_prefix','cove-lighting:');saved=mode in ['AUDIT','CLOSE'];expected=S.read(ROOT/f'gates/mcp/{prefix}-scene-save-1/result.json')['packages'] if saved else pins;S.require(A.packages()==expected,'Pinned saved scene')
    paths=[r['path'] for r in rows];S.require(set(O.dirty_package_names(U))<=set(paths)|({S.MAP} if mode!='PREVIEW' else set()),'Only scoped candidate dirt');level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);S.require(not level.is_in_play_in_editor(),'Editor preview only');level.editor_set_game_view(True)
    inspected=S.read(ROOT/f'gates/mcp/{prefix}-inspect-1/result.json');originals={g['name']:inspected['actors'][g['name']] for g in groups};meshes={r['path']:U.load_asset(r['path']) for r in rows};lookup={meshes[r['path']].get_path_name():r for r in rows}
    S.require(S.read(source/'native-verification.json')['status']=='PASS','All original/native surfaces and lighting layouts verified');S.require(all(m.get_num_lods()==1 and m.get_editor_property('light_map_coordinate_index')==2 and m.get_editor_property('light_map_resolution')==1024 for m in meshes.values()),'Verified surface allocation')
    if mode=='RESTORE':S.require(level.load_level(S.MAP),'Restore original saved scene');S.compare_world(O.observe(U,N),before,N.C)
    else:
        if mode=='PREVIEW':
            S.compare_world(O.observe(U,N),before,N.C);S.require(S.read(ROOT/profile.get('cost_review','gates/lightmap-allocation/cove-cost-review.json'))['status']=='ACCEPT_BOUNDED_GEOMETRY_COST','Combined measured cost reviewed')
            for view in ['beach','aerial']:
                cost=S.read(ROOT/f'gates/mcp/{prefix}-cost-{view}-1/result.json');S.require(cost['result']=='LIGHTING_SECTORS_COST_PASS' and not cost['restore_errors'],'Restored combined cost measurement')
            for i,g in enumerate(groups):
                original=U.find_object(None,originals[g['name']]);selected=[r for r in rows if r['group']==i]
                for row in selected[1:]:
                    clone=actors.duplicate_actor(original,N.world(U),U.Vector());S.require(clone is not None,'Copy original render properties');clone.set_actor_label('LightingSector_'+row['name']);clone.set_editor_property('tags',[tag]);c=clone.get_component_by_class(U.StaticMeshComponent);c.set_editor_property('component_tags',[component_tag+row['name']]);S.require(c.set_static_mesh(meshes[row['path']]),'Bind exact source section')
                original.modify();c=original.get_component_by_class(U.StaticMeshComponent);c.modify();S.require(c.set_static_mesh(meshes[selected[0]['path']]),'Bind first section to original actor')
        after=O.observe(U,N);normalized=copy.deepcopy(after);extras=set(after['actors'])-set(before['actors']);S.require(len(extras)==len(rows)-len(groups),'Exact additional section count');bound=[]
        for ap in extras:
            row=normalized['actors'].pop(ap);S.require(row['tags']==[tag],'Only owned additions');cp,c=next(iter(row['components'].items()));S.require(c['mesh'] in lookup,'Owned derivative');bound.append(c['mesh']);g=groups[lookup[c['mesh']]['group']];original_ap=originals[g['name']];original=before['actors'][original_ap];original_c=next(iter(original['components'].values()))
            c['actor']=original_ap;c['mesh']=original_c['mesh'];c['tags']=original_c['tags'];N.C.equal(c,original_c,'Exact original render/material/collision/transform properties');row['components']=original['components'];row['label']=original['label'];row['tags']=original['tags'];N.C.equal(row,original,'Exact original actor properties')
        for i,g in enumerate(groups):
            ap=originals[g['name']];cp=next(iter(normalized['actors'][ap]['components']));c=normalized['actors'][ap]['components'][cp];first=next(r for r in rows if r['group']==i);S.require(c['mesh']==meshes[first['path']].get_path_name(),'Exact original actor replacement');bound.append(c['mesh']);c['mesh']=before['actors'][ap]['components'][cp]['mesh']
        S.require(Counter(bound)==Counter(lookup.keys()),'Every original surface section occurs exactly once');S.compare_world(normalized,before,N.C);F.world_file(out/'world-after.json.gz',after)
        for ap in list(extras)+list(originals.values()):
            c=U.find_object(None,ap).get_component_by_class(U.StaticMeshComponent);S.require(c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and not c.get_editor_property('override_light_map_res') and c.get_editor_property('lightmap_type')==U.LightmapType.DEFAULT,'Preserve separate collision and verified surface lightmap policy')
    if mode=='SAVE':
        S.require(S.read(ROOT/profile.get('scene_review','gates/lightmap-allocation/cove-scene-review.json'))['status']=='ACCEPT_PREPARATION_ONLY','Actual held-view review before save')
        for m in meshes.values():S.require(U.EditorAssetLibrary.save_loaded_asset(m,False),'Explicit mesh save')
        S.require(level.save_current_level(),'Explicit production map save')
    current=A.packages()
    if mode=='SAVE':
        additions={M.DEST.removeprefix('/Game/')+'/'+r['name']+'.uasset' for r in rows};S.require(set(current)-set(pins)==additions and set(pins)<=set(current),'Exactly the verified new section packages');S.require(all(current[k]==v for k,v in pins.items() if k!=A.MAPFILE),'Preserve all unrelated saved content')
    else:S.require(current==expected,'Only SAVE changes saved content')
    if saved or mode=='SAVE':S.require(not O.dirty_package_names(U),'Clean saved scene')
    if saved:
        C=module('_cove_loaded_facts','cliff_lightmap_native.py')
        for i,g in enumerate(groups):
            facts=S.read(ROOT/f'gates/mcp/{prefix}-import-{i}/result.json')['imported']
            for path,f in facts.items():N.C.equal(C.facts(meshes[path]),f,'Fresh native asset metadata')
    result=dict(result=M.RESULT_PREFIX+'_SCENE_'+mode+'_PASS',pid=os.getpid(),packages=current,actors=len(O.observe(U,N)['actors']),dirty=O.dirty_package_names(U),bake_attempted=False);F.write(out/'result.json',result)
    if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    return json.dumps({k:v for k,v in result.items() if k!='packages'})
