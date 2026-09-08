"""Serial Unreal MCP beach inspection and bounded material review."""
from pathlib import Path
import copy, gzip, importlib.util, json, os, re, traceback
import unreal as U

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('_beach_shared', ROOT / 'scripts/game/understory_native.py')
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
A,S,N,O,F,D = B.A,B.S,B.N,B.O,B.F,B.D
E=U.MaterialEditingLibrary
PROFILE=ROOT/'scripts/game/beach_detail.json'


def expected(p,base):
    value=copy.deepcopy(base)
    if p['stage'] in ['PREVIEW','SAVED']:
        path=p['component'];row=value['actors'][path.rsplit('.',1)[0]]['components'][path]
        for field in ['materials','override_materials']:row[field][0]=p['destination']+'/MI_BeachGravel.MI_BeachGravel'
    return value


def main(mode,run_id):
    if mode=='COST_STATUS':return F.module('_beach_cost','beach_detail_cost.py').main('STATUS',run_id)
    S.require(not getattr(U,'_seaplane_beach_detail_material_cost',{}).get('active'),'Beach timing active')
    S.require(mode in ['INSPECT','TEXTURE_FACTS','ROCKS','CLIFF_FACTS','PREPARE','PREVIEW','RESTORE','SAVE','FRESH','COST','SHOW','CLOSE'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Known scoped operation required')
    out=ROOT/'gates/mcp'/run_id; S.require(not out.exists(),'Preserve receipts');out.mkdir(parents=True)
    (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False)
    try:
        p=S.read(PROFILE);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production editor required')
        S.require(set(O.dirty_package_names(U))<=({S.MAP} if p['stage']=='PREVIEW' else set()),'Unexpected dirty assets')
        before=O.observe(U,N);base=json.loads(gzip.decompress((ROOT/p['baseline_world']).read_bytes()))
        S.compare_world(before,expected(p,base),N.C)
        pins=S.read(ROOT/p.get('saved_receipt',p.get('prepared_receipt',p['baseline_receipt'])))['packages']; S.require(A.packages()==pins,'Current package bytes differ')
        policies=D.policies()
        if mode!='INSPECT':N.C.equal(policies,S.read(ROOT/'gates/mcp/beach-detail-inspect-1/result.json')['policies'],'Saved foliage policies')
        if mode=='INSPECT':
            r['selection']=[a.get_path_name() for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_selected_level_actors()]
            r['surfaces']={k:v for k,v in before['actors'].items() if any('CoastSand' in m or 'Rock_Island' in m or 'Cliff' in m for c in v['components'].values() for m in c.get('materials',[]) if m)}
            facts=F.module('_beach_material_facts','environment_beach_surface.py')
            r['sand']=facts.shader_facts(U.load_asset(p['material']).get_editor_property('parent'),U.load_asset(p['material']))
            r['texture_assets']=[x for x in U.EditorAssetLibrary.list_assets('/Game/SeaplaneVR/Environment',True,False) if any(w in x for w in ['Sand','Pebble','Gravel','Beach','RockFace'])]
            p.update(stage='INSPECTED',inspect_pid=os.getpid(),original_game_view=bool(level.editor_get_game_view()))
        elif mode=='TEXTURE_FACTS':
            r['textures']={}
            for role in ['Base','Normal','ARM']:
                path='/Game/SeaplaneVR/Environment/BeachSurface_V1/T_CoastSand_'+role
                t=U.load_asset(path);ad=U.AssetRegistryHelpers.get_asset_registry().get_asset_by_object_path(t.get_path_name())
                r['textures'][role]=dict(srgb=t.get_editor_property('srgb'),compression=str(t.get_editor_property('compression_settings')),source=t.get_editor_property('asset_import_data').extract_filenames(),methods=[k for k in dir(t) if any(x in k for x in ['format','source','pixel'])],tags={k:ad.get_tag_value(k) for k in ['Format','Dimensions','HasAlphaChannel','TextureGroup']})
        elif mode=='ROCKS':
            rows=[]
            for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
                if a.get_actor_label().startswith('EF11_Shore_'):
                    centre,extent=a.get_actor_bounds(False);pos=a.get_actor_location()
                    rows.append(dict(actor=a.get_path_name(),label=a.get_actor_label(),location_cm=[pos.x,pos.y,pos.z],centre_cm=[centre.x,centre.y,centre.z],extent_cm=[extent.x,extent.y,extent.z]))
            S.require(len(rows)==15,'Saved rock inventory differs')
            r['rocks']=rows;p['rock_receipt']=(out/'result.json').relative_to(ROOT).as_posix()
            p['component']='/Game/SeaplaneVR/Maps/L_IslandJourney_V1.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_216.StaticMeshComponent0'
            c=U.find_object(None,p['component']);S.require(c and c.get_material(0).get_path_name()==p['material'],'Saved beach binding differs')
        elif mode=='CLIFF_FACTS':
            facts=F.module('_cliff_material_facts','environment_beach_surface.py');rows=[];materials={}
            sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
            for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
                if a.get_actor_label().startswith(('NavRuntime_SM_NAV_InteriorCliff','EF3_Scan_')):
                    for c in a.get_components_by_class(U.StaticMeshComponent):
                        if not c.static_mesh:continue
                        mats=[c.get_material(i) for i in range(c.get_num_materials())]
                        rows.append(dict(label=a.get_actor_label(),component=c.get_path_name(),mesh=c.static_mesh.get_path_name(),triangles=c.static_mesh.get_num_triangles(0),uv_channels=sub.get_num_uv_channels(c.static_mesh,0),materials=[m.get_path_name() for m in mats],bounds=B.I.common.mesh_bounds(c.static_mesh)))
                        for mi in mats:
                            if isinstance(mi,U.MaterialInstanceConstant) and mi.get_path_name() not in materials:
                                materials[mi.get_path_name()]=facts.shader_facts(mi.get_editor_property('parent'),mi)
            r['cliff_components']=rows;r['cliff_materials']=materials
        elif mode=='PREPARE':
            S.require(p['stage']=='INSPECTED' and p.get('source_verdict') and p.get('rock_receipt'),'Source and native inspections required')
            r['prepared']=F.module('_beach_material','build_beach_detail_material.py').main(p,F)
            p.update(stage='PREPARED',prepared_receipt=(out/'result.json').relative_to(ROOT).as_posix())
        elif mode=='PREVIEW':
            S.require(p['stage']=='PREPARED' and p['native_visual_cycles_used']<3,'Prepared bounded candidate required')
            c=U.find_object(None,p['component']);S.require(c.get_material(0).get_path_name()==p['material'],'Inspected beach slot required')
            c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(p['destination']+'/MI_BeachGravel'))
            p.update(stage='PREVIEW',native_visual_cycles_used=p['native_visual_cycles_used']+1);level.editor_set_game_view(True)
        elif mode=='COST':
            S.require(p['stage']=='PREVIEW' and p.get('visual_verdict')=='IMPROVED','Improved preview required')
            return F.module('_beach_cost','beach_detail_cost.py').start(run_id,out,r,p,N.world(U),level,[U.find_object(None,p['component'])],before,pins)
        elif mode=='SAVE':
            S.require(p['stage']=='PREVIEW' and p.get('visual_verdict')=='IMPROVED' and S.read(ROOT/p['cost_receipt'])['result']=='BEACH_DETAIL_COST_PASS','Reviewed and costed beach required')
            S.require(level.save_current_level(),'Explicit map save failed')
            p.update(stage='SAVED',save_pid=os.getpid(),saved_receipt=(out/'result.json').relative_to(ROOT).as_posix())
        elif mode=='RESTORE':
            S.require(p['stage']=='PREVIEW','Preview required')
            c=U.find_object(None,p['component']);c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(p['material']))
            S.require(level.save_current_level(),'Restored map save failed');p.update(stage='REJECTED',saved_receipt=(out/'result.json').relative_to(ROOT).as_posix())
        elif mode=='FRESH':
            S.require(p['stage']=='SAVED' and p['save_pid']!=os.getpid(),'Fresh saved editor required')
            r['textures']={}
            for role in ['Base','Normal','ARM']:
                t=U.load_asset(p['destination']+'/T_Gravel_'+role);ad=U.AssetRegistryHelpers.get_asset_registry().get_asset_by_object_path(t.get_path_name())
                S.require(t.get_editor_property('srgb')==(role=='Base') and not t.get_editor_property('flip_green_channel'),'Texture encoding differs')
                r['textures'][role]=dict(size=[t.blueprint_get_size_x(),t.blueprint_get_size_y()],srgb=t.get_editor_property('srgb'),format=ad.get_tag_value('Format'))
            mi=U.load_asset(p['destination']+'/MI_BeachGravel');S.require(mi.get_editor_property('parent').get_path_name().split('.')[0]==p['destination']+'/M_BeachGravel','Saved parent differs')
            S.require(not mi.get_editor_property('parent').get_editor_property('tangent_space_normal'),'Saved world normal basis differs')
            p['fresh_receipt']=(out/'result.json').relative_to(ROOT).as_posix()
        elif mode=='SHOW':level.editor_set_game_view(True)
        elif mode=='CLOSE':level.editor_set_game_view(p['original_game_view'])
        after=O.observe(U,N);S.compare_world(after,expected(p,base),N.C)
        current=A.packages();allow={A.MAPFILE} if mode in ['SAVE','RESTORE'] else set()
        S.require(all(current[k]==v for k,v in pins.items() if k not in allow),'Previous package bytes changed')
        added=set(current)-set(pins)
        S.require(not added or mode=='PREPARE' and len(added)==5 and all(k.startswith(p['destination'].removeprefix('/Game/')+'/') for k in added),'Unexpected added native assets')
        N.C.equal(D.policies(),policies,'Foliage policies')
        S.require(set(O.dirty_package_names(U))<=({S.MAP} if p['stage']=='PREVIEW' else set()),'Unexpected final dirty assets')
        r.update(result='BEACH_DETAIL_'+mode+'_PASS',packages=current,actors=len(after['actors']),policies=policies,dirty_after=O.dirty_package_names(U))
        F.world_file(out/'world-after.json.gz',after);F.write(PROFILE,p)
    except Exception as error:r.update(error=str(error),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Beach review failed'))
    if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    return json.dumps(dict(result=r['result'],pid=r['pid'],receipt=str(out/'result.json')))
