"""Scoped native inspection for the source-reviewed coastal stone pilot."""
from pathlib import Path
import copy, gzip, importlib.util, json, os, re, traceback
import unreal as U
ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('_stone_shared', ROOT/'scripts/game/water_discontinuity.py')
W = importlib.util.module_from_spec(spec); spec.loader.exec_module(W)
A,S,N,O,F,P = W.A,W.S,W.N,W.O,W.F,W.P

def main(mode, run_id):
    S.require(mode in ['INSPECT', 'COLOR_API', 'PREPARE', 'READBACK', 'VIEW', 'PREVIEW', 'FIX_NORMAL', 'RESTORE', 'CLOSE'] and re.fullmatch('[a-z0-9-]{1,70}', run_id), 'Scoped inspection required')
    out=ROOT/'gates/mcp'/run_id; S.require(not out.exists(), 'Preserve receipts'); out.mkdir(parents=True)
    r=dict(result='FAIL', mode=mode, pid=os.getpid(), saved=False)
    try:
        p=S.read(ROOT/'scripts/game/beach_stone_patch.json')
        level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(), 'Production NoPIE required')
        before=O.observe(U,N); base=json.loads(gzip.decompress((ROOT/p['baseline_world']).read_bytes()))
        comparison=copy.deepcopy(before)
        if p['stage']=='PREVIEW':del comparison['actors'][p['pilot_actor']]
        S.compare_world(comparison,base,N.C)
        pins=S.read(ROOT/p.get('prepared_receipt',p['baseline_receipt']))['packages']
        S.require(A.packages()==pins and set(O.dirty_package_names(U))<=({S.MAP} if p['stage']=='PREVIEW' else set()), 'Expected current baseline required')
        if mode=='INSPECT':
            r['destination_assets']=list(U.EditorAssetLibrary.list_assets(p['destination'],True,False))
            S.require(not r['destination_assets'], 'Inspect existing candidate before preparation')
            r['selection']=[a.get_path_name() for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_selected_level_actors()]
            paths=[v for v in U.EditorAssetLibrary.list_assets('/Game/SeaplaneVR/Environment',True,False) if 'CoastSand' in v and '/M' in v]
            errors=[]; graphs={}; textures={}; tracked=set()
            r['materials']={v:P.material(U,U.load_asset(v),errors,tracked,graphs,textures) for v in paths}
            r.update(graphs=graphs,textures=textures,observation_errors=errors)
            # Discover public colour access on the native mesh-description API.
            r['mesh_description_types']={name:[x for x in dir(getattr(U,name)) if any(k in x.lower() for k in ['color','colour','vertex_instance','attribute'])] for name in ['MeshDescription','StaticMeshDescription'] if hasattr(U,name)}
            r['static_mesh_description_methods']={x:str(getattr(U.StaticMesh,x).__doc__) for x in dir(U.StaticMesh) if 'mesh_description' in x}
            r['vertex_color_expression']=str(U.MaterialExpressionVertexColor.__doc__)
        if mode=='COLOR_API':
            names=['GeometryScript_VertexColors','GeometryScript_AssetUtils','GeometryScript_ListUtilityFunctions','GeometryScript_MeshQueryFunctions']
            r['api']={name:{k:str(getattr(getattr(U,name),k).__doc__) for k in dir(getattr(U,name)) if any(w in k for w in ['color','copy_mesh_from_static_mesh','triangle','position'])} for name in names if hasattr(U,name)}
            r['available_types']=[name for name in dir(U) if name.startswith('GeometryScript') and any(w in name.lower() for w in ['list','query','color','copy','lod'])]
        if mode=='PREPARE':
            S.require(p['stage']=='NATIVE_BASELINE_INSPECTED' and p['inspection_pid']==os.getpid(),'Same inspected editor required')
            r['prepared']=W.module('_prepare_stone','prepare_beach_stone.py').main(p,W)
            current=A.packages();S.require(all(current.get(k)==v for k,v in pins.items()),'Original package changed')
            added=set(current)-set(pins);S.require(len(added)==6 and all(k.startswith('SeaplaneVR/Environment/BeachStonePatch_V1/') for k in added),'Six scoped assets required')
            pins=current;p.update(stage='PREPARED',prepared_receipt=(out/'result.json').relative_to(ROOT).as_posix());F.write(ROOT/'scripts/game/beach_stone_patch.json',p)
        if mode=='VIEW':level.editor_set_game_view(True)
        if mode=='PREVIEW':
            S.require(p['stage']=='PREPARED' and p['native_visual_cycles_used']<3,'Bounded prepared pilot required')
            S.require(S.read(ROOT/'gates/beach-scatter/native-correspondence.json')['result']=='BEACH_STONE_NATIVE_CORRESPONDENCE_PASS','Native correspondence required')
            sub=U.get_editor_subsystem(U.EditorActorSubsystem)
            actor=sub.spawn_actor_from_class(U.StaticMeshActor,U.Vector(*p['actor_location_cm']),U.Rotator(),False);S.require(actor,'Pilot spawn failed')
            actor.set_actor_label('Beach_Stone_Pilot_01');actor.set_editor_property('tags',[U.Name('beach_stone_pilot_01')])
            c=actor.static_mesh_component;c.set_static_mesh(U.load_asset(p['destination']+'/SM_BeachStonePatch'))
            c.set_editor_property('use_default_collision',False);c.set_collision_profile_name(U.Name('NoCollision'),True)
            S.require(c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION,'Render-only pilot required')
            p.update(stage='PREVIEW',native_visual_cycles_used=p['native_visual_cycles_used']+1,pilot_actor=actor.get_path_name());F.write(ROOT/'scripts/game/beach_stone_patch.json',p)
            level.editor_set_game_view(True)
        if mode=='FIX_NORMAL':
            S.require(p['stage']=='PREVIEW' and p['native_visual_cycles_used']==1,'First preview normal diagnosis required')
            E=U.MaterialEditingLibrary;mat=U.load_asset(p['destination']+'/M_BeachStone')
            G=W.module('_stone_basis_graph','build_forest_floor_materials.py');g=G.Graph(mat)
            normal=E.get_material_property_input_node(mat,U.MaterialProperty.MP_NORMAL)
            # The current output is Normalize(Lerp(sand,scan,mask)). Inspect exact links.
            S.require(isinstance(normal,U.MaterialExpressionNormalize),'Expected normal output required')
            lerp=E.get_inputs_for_material_expression(mat,normal)[0]
            S.require(isinstance(lerp,U.MaterialExpressionLinearInterpolate),'Expected normal blend required')
            inputs=list(E.get_inputs_for_material_expression(mat,lerp));S.require(len(inputs)==3,'Sand, scan and mask required')
            sand,scan,mask=inputs
            S.require(isinstance(scan,U.MaterialExpressionTextureSample) and scan.get_editor_property('texture').get_name()=='T_BeachStone_Normal','Expected scan normal required')
            geom=g.node('VertexNormalWS')
            sand_world=g.custom('Ground normal in the world XY texture basis','float3 gn=normalize(N),tx=normalize(float3(gn.z,0,-gn.x)),ty=cross(gn,tx);return normalize(tx*T.x+ty*T.y+gn*T.z);',dict(N=geom,T=sand),3)
            scan_world=g.node('Transform',transform_source_type=U.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT,transform_type=U.MaterialVectorCoordTransform.TRANSFORM_WORLD);g.link(scan,scan_world,'','RGB')
            blend=g.lerp(sand_world,scan_world,mask);normalized=g.node('Normalize');g.link(blend,normalized,'VectorInput');g.out(normalized,'NORMAL');mat.set_editor_property('tangent_space_normal',False)
            errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Basis shader compile failed')
            S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Candidate material save failed')
            current=A.packages();owned='SeaplaneVR/Environment/BeachStonePatch_V1/M_BeachStone.uasset'
            S.require(all(current.get(k)==v for k,v in pins.items() if k!=owned) and set(current)==set(pins),'Only candidate material may change')
            pins=current;p.update(native_visual_cycles_used=2,prepared_receipt=(out/'result.json').relative_to(ROOT).as_posix());F.write(ROOT/'scripts/game/beach_stone_patch.json',p);r['compile_errors']=list(errors)
        if mode=='RESTORE':
            S.require(p['stage']=='PREVIEW','Existing unsaved pilot required')
            S.require(U.EditorLoadingAndSavingUtils.load_map(S.MAP),'Reload saved production map failed')
            p.update(stage='PARKED',native_accepted=False,visual_verdict='REJECTED: ridged scanned sand base and isolated mound remain after world-normal correction; no production save.',next='Keep stone source/native study at 3/2. Inspect broad beach composition and cliff-to-beach transitions before defining a distinct solution; no further unchanged patch tuning.')
            F.write(ROOT/'scripts/game/beach_stone_patch.json',p);level.editor_set_game_view(False)
        if mode=='READBACK':
            S.require(p['stage']=='PREPARED','Prepared candidate required')
            r['readback']=W.module('_read_stone','read_beach_stone.py').main(p,W,out)
        after=O.observe(U,N);normalized=copy.deepcopy(after)
        if mode=='PREVIEW':del normalized['actors'][p['pilot_actor']]
        S.compare_world(normalized,base if mode=='RESTORE' else before,N.C)
        dirty=O.dirty_package_names(U)
        S.require(A.packages()==pins and set(dirty)<=({S.MAP} if p['stage']=='PREVIEW' else set()), 'Unexpected native state change')
        F.world_file(out/'world-after.json.gz',after)
        r.update(result='BEACH_STONE_'+mode+'_PASS',actors=len(after['actors']),packages=pins,dirty_after=dirty)
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r)
    S.require(r['result']!='FAIL',r.get('error','Inspection failed'))
    if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=os.getpid()))
