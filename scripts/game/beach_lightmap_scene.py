"""Bind the already verified beach UV derivative at a bounded 1024 allocation."""
from pathlib import Path
import copy,gzip,json,os,re
import unreal as U
from importlib.util import spec_from_file_location,module_from_spec
ROOT=Path(__file__).resolve().parents[2]
PATH='/Game/SeaplaneVR/Environment/LightmapPilot_V1/SM_NAV_Beach'
OLD='/Game/SeaplaneVR/Island/NavRuntime_V1/SM_NAV_Beach'
def module(name,file):
    s=spec_from_file_location(name,ROOT/'scripts/game'/file);m=module_from_spec(s);s.loader.exec_module(m);return m
def main(mode,run_id):
    W=module('_beach_scene_world','water_discontinuity.py');A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
    S.require(mode in ['INSPECT','PREVIEW','CHECK','SAVE','AUDIT','CLOSE'] or re.fullmatch('READ_[0-3]',mode),'Bounded beach binding operation')
    S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id),'Safe receipt name');out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Keep earlier evidence');out.mkdir(parents=True)
    profile=S.read(ROOT/'scripts/game/beach_lightmap_scene.json');base=ROOT/profile['baseline'];pins=S.read(base/'result.json')['packages'];before=json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()))
    saved=mode in ['AUDIT','CLOSE'];expected=S.read(ROOT/'gates/mcp/beach-lm-scene-save-1/result.json')['packages'] if saved else pins
    S.require(A.packages()==expected,'Pinned current scene');S.require(set(O.dirty_package_names(U))<={PATH,S.MAP},'Only owned beach/map dirt')
    level=U.get_editor_subsystem(U.LevelEditorSubsystem);S.require(not level.is_in_play_in_editor(),'Editor preview only');level.editor_set_game_view(True)
    original=U.load_asset(OLD);mesh=U.load_asset(PATH);C=module('_beach_scene_facts','cliff_lightmap_native.py');sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    targets=[(ap,cp) for ap,a in before['actors'].items() for cp,c in a['components'].items() if c.get('mesh')==OLD+'.SM_NAV_Beach'];S.require(len(targets)==1,'Exactly one original beach renderer');ap,cp=targets[0];actor=U.find_object(None,ap);component=U.find_object(None,cp)
    S.require(component.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION,'Dedicated collision meshes remain authoritative')
    S.require(mesh.get_num_lods()==4 and [mesh.get_num_triangles(i) for i in range(4)]==[47441,23719,11859,4743],'Original authored geometry')
    S.require(mesh.get_editor_property('light_map_coordinate_index')==2,'Verified lightmap channel')
    S.require(list(sub.get_lod_screen_sizes(mesh))==list(sub.get_lod_screen_sizes(original)),'Original LOD transitions')
    def verify(candidate):
        observed=O.observe(U,N);normal=copy.deepcopy(observed);S.require(component.static_mesh.get_path_name()==(PATH if candidate else OLD)+'.SM_NAV_Beach','Exact beach binding')
        normal['actors'][ap]['components'][cp]['mesh']=OLD+'.SM_NAV_Beach';S.compare_world(normal,before,N.C);return observed
    result=dict(mode=mode,pid=os.getpid(),mesh=C.facts(mesh),original=C.facts(original),bake_attempted=False)
    if mode in ['INSPECT','PREVIEW']:
        verify(False);S.require(mesh.get_editor_property('light_map_resolution')==2048,'Original provisional allocation')
    if mode=='PREVIEW':
        layout=S.read(ROOT/'gates/lightmap-allocation/beach-1024-native-layout/result.json');S.require(all(r['passes_layout'] for r in layout['lods']) and len(layout['lods'])==4,'Actual native 1024 layout proof')
        mesh.modify();mesh.set_editor_property('light_map_resolution',1024);actor.modify();component.modify();S.require(component.set_static_mesh(mesh),'Bind reviewed derivative')
    if mode!='INSPECT':S.require(mesh.get_editor_property('light_map_resolution')==1024,'Bounded production candidate')
    observed=verify(mode!='INSPECT');F.world_file(out/'world-after.json.gz',observed)
    if mode.startswith('READ_'):
        lod=int(mode[-1]);module('_beach_scene_lod_read','cliff_lightmap_lods_native.py').read_lod(mesh,lod,out,S,F,3)
        for file in ['source.json.gz','render.json.gz']:
            N.C.equal(json.loads(gzip.decompress((out/file).read_bytes())),json.loads(gzip.decompress((ROOT/f'gates/mcp/beach-lm-read-{lod}'/file).read_bytes())),'Exact saved pilot payload after allocation/binding')
    if mode=='SAVE':
        for i in range(4):S.require(S.read(ROOT/f'gates/mcp/beach-lm-scene-read-{i}/result.json')['result']=='BEACH_LIGHTMAP_SCENE_READ_'+str(i)+'_PASS','All four native payloads verified')
        S.require(S.read(ROOT/'gates/lightmap-allocation/beach-scene-review.json')['status']=='ACCEPT_LIGHTING_PREPARATION','Held views and explicit allocation review')
        S.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Explicit beach mesh save');S.require(level.save_current_level(),'Explicit production map save')
    current=A.packages()
    if mode=='SAVE':
        allowed={A.MAPFILE,'SeaplaneVR/Environment/LightmapPilot_V1/SM_NAV_Beach.uasset'};S.require(set(current)==set(pins) and all(current[k]==v for k,v in pins.items() if k not in allowed),'Only two reviewed packages may change')
    else:S.require(current==expected,'Only SAVE changes saved bytes')
    if saved or mode=='SAVE':S.require(not O.dirty_package_names(U),'Clean saved content')
    result.update(result='BEACH_LIGHTMAP_SCENE_'+mode+'_PASS',mesh=C.facts(mesh),packages=current,actors=len(observed['actors']),dirty=O.dirty_package_names(U));F.write(out/'result.json',result)
    if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    return json.dumps({k:v for k,v in result.items() if k not in ['packages','mesh','original']})
