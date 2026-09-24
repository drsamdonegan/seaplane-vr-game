"""Versioned island_02 art operations, reached through the serial Unreal MCP tool."""
from pathlib import Path
import importlib.util
import json
import os
import re
import shutil
import traceback

ROOT = Path(__file__).resolve().parents[2]


def terrain_config(name,base=False):
    pattern=r'new_island(?:_massing(?:_v[0-9]+)?)?\.json' if base else r'new_island_massing(?:_v[0-9]+)?\.json'
    if re.fullmatch(pattern,name):path=ROOT/'scripts/game'/name
    elif re.fullmatch(r'massing-v[0-9]{3}',name):path=ROOT/'artifacts/islands/island_02'/name/'runtime-config.json'
    else:raise ValueError('Declared versioned terrain config required')
    return json.loads(path.read_text())


def surface_inspect(N,out):
    N.clean_world()
    U=N.U;E=U.MaterialEditingLibrary;rows=[]
    for name in ('MI_CliffFront','MI_PlateauLimestone'):
        path='/Game/SeaplaneVR/Environment/CliffMaterialCost_V1/'+name
        mi=U.load_asset(path)
        if not isinstance(mi,U.MaterialInstanceConstant):raise RuntimeError('Expected existing limestone instance')
        parent=mi.get_editor_property('parent');nodes=[]
        for n in E.get_material_expressions(parent):
            row=dict(name=n.get_name(),kind=n.get_class().get_name())
            if isinstance(n,U.MaterialExpressionCustom):
                row.update(description=str(n.get_editor_property('description')),code=str(n.get_editor_property('code')))
            if isinstance(n,(U.MaterialExpressionTextureObject,U.MaterialExpressionTextureSample)):
                t=n.get_editor_property('texture');row['texture']=t.get_path_name() if t else None
            nodes.append(row)
        stats=E.get_statistics(parent)
        rows.append(dict(instance=mi.get_path_name(),parent=parent.get_path_name(),nodes=nodes,
                         pixel_instructions=int(stats.get_editor_property('num_pixel_shader_instructions')),
                         samplers=int(stats.get_editor_property('num_samplers'))))
    N.write(out/'existing-limestone.json',rows)
    return dict(result='SURFACE_INSPECT_PASS',materials=[{k:v for k,v in row.items() if k!='nodes'} for row in rows],scope='Read-only existing home material inspection; no assets or bindings changed')


def surface_parent(N,settings,row,source,expected,mode,out):
    U=N.U;E=U.MaterialEditingLibrary
    for relative,digest in row.get('source_packages',{}).items():
        if N.sha(ROOT/relative)!=digest:raise RuntimeError('Inspected source surface package changed')
    if row.get('source_parent_signature'):
        signature,_=N.module('new_island_water_native').graph_proof(N,source.get_editor_property('parent'))
        if signature!=row['source_parent_signature']:raise RuntimeError('Qualified surface parent graph changed')
    if 'parent_name' not in row:return source.get_editor_property('parent')
    path=settings['native_directory']+'/'+row['parent_name']
    parent=U.load_asset(path) if U.EditorAssetLibrary.does_asset_exist(path) else None
    edits={**settings['parent_code_edits'],**row.get('parent_code_edits',{})}
    bindings=settings.get('parent_input_bindings',{})
    if parent is None and mode=='PREVIEW':
        parent=U.EditorAssetLibrary.duplicate_asset(expected['parent'],path)
        if not parent:raise RuntimeError('Island material parent copy failed')
        nodes=[n for n in E.get_material_expressions(parent) if isinstance(n,U.MaterialExpressionCustom)]
        all_nodes={n.get_name():n for n in E.get_material_expressions(parent)}
        for description,pins in bindings.items():
            target=next(n for n in nodes if n.get_editor_property('description')==description)
            original=next(n for n in expected['nodes'] if n.get('description')==description)
            old_inputs=list(target.get_editor_property('inputs'))
            if [str(x.get_editor_property('input_name')) for x in old_inputs]!=original['pins']:
                raise RuntimeError('Inspected custom input layout changed')
            for pin,source_node in pins.items():
                if pin in original['pins'] or source_node not in all_nodes:raise RuntimeError('Expected new input and inspected source node')
                entry=U.CustomInput();entry.set_editor_property('input_name',U.Name(pin));old_inputs.append(entry)
            target.set_editor_property('inputs',old_inputs)
            for pin,source_node in pins.items():
                if not E.connect_material_expressions(all_nodes[source_node],'',target,pin):raise RuntimeError('Surface input connection failed')
        for description,code in edits.items():
            matches=[n for n in nodes if n.get_editor_property('description')==description]
            original=[n for n in expected['nodes'] if n.get('description')==description]
            if len(matches)!=1 or len(original)!=1 or str(matches[0].get_editor_property('code'))!=original[0]['code']:
                raise RuntimeError('Inspected material expression changed: '+description)
            matches[0].set_editor_property('code',code)
        if settings.get('soffit_projection'):
            N.module('new_island_soffit_surface').extend(N,parent,settings,row,out)
        U.EditorAssetLibrary.set_metadata_tag(parent,'SeaplaneVR.SourceParent',expected['parent'])
        errors=E.recompile_material(parent)
        if errors is None or list(errors):raise RuntimeError('Island surface compile failed: '+str(errors))
        if not U.EditorAssetLibrary.save_loaded_asset(parent,False):raise RuntimeError('Island material parent save failed')
    if not parent or U.EditorAssetLibrary.get_metadata_tag(parent,'SeaplaneVR.SourceParent')!=expected['parent']:
        raise RuntimeError('Island material parent provenance differs')
    codes={str(n.get_editor_property('description')):str(n.get_editor_property('code')) for n in E.get_material_expressions(parent) if isinstance(n,U.MaterialExpressionCustom)}
    if any(codes.get(description)!=code for description,code in edits.items()):raise RuntimeError('Island material mapping differs')
    if settings.get('soffit_projection'):
        N.module('new_island_soffit_surface').verify_extension(N,parent,source.get_editor_property('parent'),settings,row,out)
    if bindings:
        # Compare every represented node, output and setting against the actual source
        # graph, permitting only the declared custom code and added input connections.
        W=N.module('new_island_water_native');origin=source.get_editor_property('parent')
        _,original_graph=W.graph_proof(N,origin);signature,actual_graph=W.graph_proof(N,parent)
        wanted=json.loads(json.dumps(original_graph).replace(origin.get_path_name(),parent.get_path_name()))
        for node in wanted['nodes']:
            description=node.get('properties',{}).get('description')
            if description in edits:node['properties']['code']=edits[description]
            if description in bindings:
                for pin,source_node in bindings[description].items():
                    path=parent.get_path_name()+':'+source_node
                    node['input_pin_names'].append(pin);node['input_nodes_in_native_order'].append(path)
                    node['input_source_outputs'].append(dict(node=path,output='',status='NATIVE_HELPER_RETURN'))
        if actual_graph!=wanted:
            N.write(out/'expected-surface-graph.json',wanted);N.write(out/'actual-surface-graph.json',actual_graph)
            raise RuntimeError('Surface graph changed beyond declared downward colour treatment')
        N.write(out/(row['parent_name']+'-graph.json'),actual_graph)
    stats=E.get_statistics(parent)
    N.write(out/(row['parent_name']+'.json'),dict(parent=parent.get_path_name(),origin=expected['parent'],edits=edits,
            pixel_instructions=int(stats.get_editor_property('num_pixel_shader_instructions')),samplers=int(stats.get_editor_property('num_samplers'))))
    return parent


def surface(N,mode,out):
    U=N.U;E=U.MaterialEditingLibrary
    N.clean_world(mode=='PREVIEW' or mode=='AUDIT')
    pipeline=json.loads((ROOT/'scripts/game/new_island_art_pipeline.json').read_text())
    p=terrain_config(pipeline['candidate_config'])
    settings=json.loads((ROOT/'scripts/game/new_island_surfaces.json').read_text())
    inspected=json.loads(Path(settings['inspection_receipt']).read_text())
    N.verify_destination(p);N.preserve_home(p,True)
    targets={}
    for role,row in settings['materials'].items():
        source=U.load_asset(row['source'])
        if not isinstance(source,U.MaterialInstanceConstant):raise RuntimeError('Inspected source instance required')
        expected=next((r for r in inspected if r['instance']==source.get_path_name()),None)
        if not expected or source.get_editor_property('parent').get_path_name()!=expected['parent']:
            raise RuntimeError('Material parent changed since inspection')
        parent=surface_parent(N,settings,row,source,expected,mode,out)
        path=settings['native_directory']+'/'+row['name']
        mi=U.load_asset(path) if U.EditorAssetLibrary.does_asset_exist(path) else None
        if mi is None and mode=='PREVIEW':
            mi=U.EditorAssetLibrary.duplicate_asset(source.get_path_name(),path)
            if not mi:raise RuntimeError('Destination material instance copy failed')
            U.EditorAssetLibrary.set_metadata_tag(mi,'SeaplaneVR.IslandId','island_02')
            U.EditorAssetLibrary.set_metadata_tag(mi,'SeaplaneVR.SourceMaterial',source.get_path_name())
            E.set_material_instance_parent(mi,parent)
            E.update_material_instance(mi)
            if not U.EditorAssetLibrary.save_loaded_asset(mi,False):raise RuntimeError('Destination material save failed')
        if not mi or U.EditorAssetLibrary.get_metadata_tag(mi,'SeaplaneVR.SourceMaterial')!=source.get_path_name():
            raise RuntimeError('Destination material provenance differs')
        if mi.get_editor_property('parent')!=parent:raise RuntimeError('Destination material parent differs')
        if row.get('source_parent_signature') and 'parameters' in expected:
            R=N.module('probe_production_water');parameters={}
            for kind in ('scalar','vector','texture'):
                getter=getattr(E,'get_material_instance_'+kind+'_parameter_value')
                parameters[kind]={str(n):R.encode(getter(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)}
            if parameters!=expected['parameters']:raise RuntimeError('Retained surface parameters differ from qualified instance')
        targets[role]=mi
    local_targets=N.module('new_island_shore_transition_native').targets(N,p,settings)
    actors=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if p['actor_tag'] in [str(t) for t in a.tags]]
    records=[]
    for a in actors:
        component=a.static_mesh_component
        for i,slot in enumerate(component.static_mesh.get_editor_property('static_materials')):
            slot_name=str(slot.get_editor_property('material_slot_name')).lower()
            matches=[role for role in targets if slot_name.endswith(role)]
            if not matches:continue
            if len(matches)!=1:raise RuntimeError('Ambiguous source surface role')
            target=local_targets.get((component.static_mesh.get_name(),matches[0]),targets[matches[0]]);before=component.get_material(i)
            if mode=='PREVIEW':component.set_material(i,target)
            if component.get_material(i)!=target:raise RuntimeError('Incomplete surface binding')
            records.append(dict(actor=a.get_path_name(),slot=i,role=matches[0],before=before.get_path_name(),after=target.get_path_name()))
    if len(records)!=2*(p['terrain']['sectors']+len(p.get('extra_meshes',[]))):raise RuntimeError('Expected two surface roles per declared cliff/arch mesh')
    N.write(out/'surface-bindings.json',records)
    preserved,_=N.preserve_home(p,True)
    if mode in ('SAVE','AUDIT'):
        checks=massing(N,'CHECK',out)
        if mode=='SAVE' and not U.get_editor_subsystem(U.LevelEditorSubsystem).save_current_level():raise RuntimeError('Surface map save failed')
        N.clean_world();N.write(out/'packages.json',N.packages())
        return dict(result='SURFACE_'+mode+'_PASS',preservation=preserved,checks=checks,bindings=len(records),
                    map_sha256=N.sha(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'))
    return dict(result='SURFACE_PREVIEW_UNSAVED',preservation=preserved,bindings=len(records),
                scope='Destination-only limestone instances. Inspect fresh pixels; no visual/performance acceptance implied.')


def massing(N, mode, out):
    U = N.U
    world = N.clean_world(mode not in ('CHECK','SAVE'))
    pipeline_file = ROOT/'scripts/game/new_island_art_pipeline.json'
    pipeline = json.loads(pipeline_file.read_text()) if pipeline_file.exists() else dict(candidate_config='new_island_massing.json',previous_config='new_island.json')
    p=terrain_config(pipeline['candidate_config'],True)
    old=terrain_config(pipeline['previous_config'],True)
    if mode in ('IMPORT_PILOT','IMPORT'):
        return N.import_meshes(p,out,mode=='IMPORT_PILOT')
    if mode == 'REPLACE':
        # Refuse incomplete collision provenance before changing any live bindings.
        if p.get('cliff_revision'):
            trace_file=ROOT/p['source_directory']/'native-trace-expectations.json'
            if not trace_file.is_file() or p.get('native_trace_expectations_sha256')!=N.sha(trace_file):
                raise RuntimeError('Pin verified source trace expectations before terrain replacement')
        N.verify_destination(old)
        N.preserve_home(old,True)
        J = N.module('new_island_jetty_native')
        J.verify_optional(world,out)
        directory, report = N.source(p)
        meshes = {}
        for row in report['meshes']:
            mesh = U.EditorAssetLibrary.load_asset(p['native_directory']+'/'+row['name'])
            if not mesh:raise RuntimeError('Import every verified candidate mesh before replacement')
            N.verify_mesh(mesh,row,directory)
            meshes[row['name']] = mesh
        actors = [a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors()
                  if old.get('actor_tag','island_02:blockout_v1') in [str(t) for t in a.tags]]
        _,old_report=N.source(old)
        old_names={r['name'] for r in old_report['meshes']}
        if {a.static_mesh_component.static_mesh.get_name() for a in actors}!=old_names or len(actors)!=len(old_names):raise RuntimeError('Exact old terrain set required')
        added_names=set(meshes)-old_names
        if old_names-set(meshes) or added_names!=set(p.get('extra_meshes',[]))-set(old.get('extra_meshes',[])):raise RuntimeError('Only declared extra source meshes may be added')
        role_materials={}
        for a in actors:
            c=a.static_mesh_component
            for i,slot in enumerate(c.static_mesh.get_editor_property('static_materials')):
                matches=[role for role in p['materials'] if str(slot.get_editor_property('material_slot_name')).lower().endswith(role)]
                if len(matches)!=1:raise RuntimeError('Inspected terrain material role required')
                role=matches[0];material=c.get_material(i)
                if role in role_materials and role_materials[role]!=material:raise RuntimeError('Inconsistent existing terrain role material')
                role_materials[role]=material
        previous = [dict(actor=a.get_path_name(),mesh=a.static_mesh_component.static_mesh.get_path_name(),
                         tags=[str(t) for t in a.tags],transform=N.pose(a.get_actor_transform()),materials=[m.get_path_name() if m else None for m in a.static_mesh_component.get_materials()]) for a in actors]
        N.write(out/'previous-bindings.json',previous)
        map_file = ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
        shutil.copy2(map_file,out/'L_IslandJourney_V1-before.umap')
        # Keep actor identities, transforms and collision profiles. Change only the owned
        # terrain bindings/tag; the jetty and every home actor remain exactly as inspected.
        with U.ScopedEditorTransaction('Island02 versioned limestone massing'):
            for a in actors:
                component = a.static_mesh_component
                component.set_static_mesh(meshes[component.static_mesh.get_name()])
                a.set_editor_property('tags',[U.Name('island_02'),U.Name(p['actor_tag'])])
            added=[]
            for name in sorted(added_names):
                a=U.get_editor_subsystem(U.EditorActorSubsystem).spawn_actor_from_class(U.StaticMeshActor,N.local_world(p,[0,0,0]),U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg'],roll=0))
                a.set_actor_label('Island02_'+name);a.set_folder_path('Islands/Island02')
                a.set_editor_property('tags',[U.Name('island_02'),U.Name(p['actor_tag'])])
                c=a.static_mesh_component;c.set_static_mesh(meshes[name]);c.set_collision_profile_name('BlockAll');c.set_editor_property('mobility',U.ComponentMobility.STATIC)
                for i,slot in enumerate(c.static_mesh.get_editor_property('static_materials')):
                    matches=[r for r in role_materials if str(slot.get_editor_property('material_slot_name')).lower().endswith(r)]
                    if len(matches)!=1:raise RuntimeError('Declared added mesh material role required')
                    c.set_material(i,role_materials[matches[0]])
                added.append(dict(actor=a.get_path_name(),mesh=name))
            N.write(out/'added-bindings.json',added)
        N.write(out/'geometry.json',N.verify_destination(p))
        check = N.check_collision(world,p,out)
        jetty = J.verify_optional(world,out)
        preserved,_ = N.preserve_home(p,True)
        return dict(result='MASSING_REPLACED_UNSAVED',preservation=preserved,collision=check,jetty=jetty,
                    rollback_map=str(out/'L_IslandJourney_V1-before.umap'),scope='Reversible geometry candidate. Inspect native views before SAVE.')
    if mode in ('CHECK','SAVE','AUDIT'):
        N.write(out/'geometry.json',N.verify_destination(p))
        check = N.check_collision(world,p,out)
        jetty = N.module('new_island_jetty_native').verify_optional(world,out)
        preserved, observed = N.preserve_home(p,True)
        _,report=N.source(p)
        canopy=N.module('new_island_canopy_placement').verify_optional(N,p,out)
        water=N.module('new_island_water_native').verify_optional(N,p,out)
        if preserved['destination_actors']!=len(report['meshes'])+1+canopy['actor_count']+water['actor_count']:raise RuntimeError('Undeclared destination actors')
        if mode=='SAVE' and not U.get_editor_subsystem(U.LevelEditorSubsystem).save_current_level():
            raise RuntimeError('Map save failed')
        if mode in ('SAVE','AUDIT'):
            N.clean_world()
            N.write(out/'packages.json',N.packages())
        return dict(result='MASSING_'+mode+'_PASS',preservation=preserved,collision=check,jetty=jetty,canopy=canopy,water=water,
                    map_sha256=N.sha(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),
                    scope='Source/native terrain and static contact checks; art, played and performance gates are separate')
    raise ValueError('Declared massing operation required')


def main(mode, run_id):
    spec = importlib.util.spec_from_file_location('_island02_art_base', ROOT / 'scripts/game/new_island_native.py')
    N = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(N)
    if mode.startswith('ROCK_PATCH_'):
        return N.module('new_island_rock_patch_native').main(N,mode.removeprefix('ROCK_PATCH_'),run_id)
    if mode.startswith('CLIFF_FORM_'):
        return N.module('new_island_cliff_form_native').main(N,mode.removeprefix('CLIFF_FORM_'),run_id)
    if mode.startswith('SOFFIT_'):
        return N.module('new_island_soffit_surface').main(N,mode[7:],run_id)
    if mode.startswith('GEOLOGY_'):
        return N.module('new_island_geology_review').main(N,mode[8:],run_id)
    if mode.startswith('GROUND_STREAK_'):
        return N.module('new_island_ground_streak_native').main(N,mode.removeprefix('GROUND_STREAK_'),run_id)
    if mode.startswith('TRANSITION_'):
        return N.module('new_island_surface_transition').main(N,mode[11:],run_id)
    if mode.startswith('WATER_'):
        return N.module('new_island_water_native').main(N,mode[6:],run_id)
    if mode.startswith('LAGOON_'):
        return N.module('new_island_lagoon_native').main(N,mode[7:],run_id)
    if mode.startswith('CANOPY_'):
        return N.module('new_island_canopy_native').main(N,mode[7:],run_id)
    if mode.startswith('TREE_'):
        return N.module('new_island_tree_native').main(N,mode[5:],run_id)
    if mode.startswith('SMALL_PLANTS_RETAIN_'):
        return N.module('new_island_bough_family_retention_native').main(N,mode.removeprefix('SMALL_PLANTS_RETAIN_'),run_id,N.ROOT/'scripts/game/new_island_small_plants_retention_v1.json')
    if mode.startswith('SMALL_PLANTS_'):
        return N.module('new_island_tree_native').main(N,mode.removeprefix('SMALL_PLANTS_'),run_id,N.ROOT/'scripts/game/new_island_small_plants_native_v1.json')
    if mode.startswith('CROWN_RETAINED_'):
        return N.module('new_island_tree_native').main(N,mode[15:],run_id,N.ROOT/'scripts/game/new_island_crown_review_v3.json')
    if mode.startswith('CROWN_CARDS_'):
        return N.module('new_island_tree_native').main(N,mode[12:],run_id,N.ROOT/'scripts/game/new_island_crown_cards_native_v3.json')
    if mode.startswith('CROWN_FAMILY_'):
        return N.module('new_island_tree_native').main(N,mode[13:],run_id,N.ROOT/'scripts/game/new_island_crown_family_native_v1.json')
    if mode.startswith('CROWN_BOUGH_FAMILY_'):
        return N.module('new_island_tree_native').main(N,mode.removeprefix('CROWN_BOUGH_FAMILY_'),run_id,N.ROOT/'scripts/game/new_island_bough_family_native_v1.json')
    if mode.startswith('CROWN_BOUGH_RIM_'):
        return N.module('new_island_tree_native').main(N,mode.removeprefix('CROWN_BOUGH_RIM_'),run_id,N.ROOT/'scripts/game/new_island_bough_rim_native_v1.json')
    if mode.startswith('CROWN_BOUGH_BROAD2_'):
        return N.module('new_island_tree_native').main(N,mode.removeprefix('CROWN_BOUGH_BROAD2_'),run_id,N.ROOT/'scripts/game/new_island_bough_broad_native_v2.json')
    if mode.startswith('CROWN_BOUGH_BROAD_'):
        return N.module('new_island_tree_native').main(N,mode.removeprefix('CROWN_BOUGH_BROAD_'),run_id,N.ROOT/'scripts/game/new_island_bough_broad_native_v1.json')
    if mode.startswith('CROWN_BOUGH_'):
        return N.module('new_island_tree_native').main(N,mode[12:],run_id,N.ROOT/'scripts/game/new_island_bough_crown_native_v1.json')
    if mode.startswith('CROWN_BOUGH2_'):
        return N.module('new_island_tree_native').main(N,mode[13:],run_id,N.ROOT/'scripts/game/new_island_bough_crown_native_v2.json')
    if mode.startswith('CROWN_BOUGH3_'):
        return N.module('new_island_tree_native').main(N,mode[13:],run_id,N.ROOT/'scripts/game/new_island_bough_crown_native_v3.json')
    if mode.startswith('CROWN_BOUGH4_'):
        return N.module('new_island_tree_native').main(N,mode[13:],run_id,N.ROOT/'scripts/game/new_island_bough_crown_native_v4.json')
    if mode.startswith('CROWN_BOUGH5_'):
        return N.module('new_island_tree_native').main(N,mode[13:],run_id,N.ROOT/'scripts/game/new_island_bough_crown_native_v5.json')
    if mode.startswith('CROWN_BOUGH6_'):
        return N.module('new_island_tree_native').main(N,mode[13:],run_id,N.ROOT/'scripts/game/new_island_bough_crown_native_v6.json')
    if mode.startswith('CROWN_BOUGH7_'):
        return N.module('new_island_tree_native').main(N,mode[13:],run_id,N.ROOT/'scripts/game/new_island_bough_crown_native_v7.json')
    if mode.startswith('BOUGH_BROAD_RETAIN_'):
        return N.module('new_island_bough_family_retention_native').main(N,mode.removeprefix('BOUGH_BROAD_RETAIN_'),run_id,N.ROOT/'scripts/game/new_island_bough_broad_retention_v1.json')
    if mode.startswith('BOUGH_RIM_RETAIN_'):
        return N.module('new_island_bough_family_retention_native').main(N,mode.removeprefix('BOUGH_RIM_RETAIN_'),run_id,N.ROOT/'scripts/game/new_island_bough_rim_retention_v1.json')
    if mode.startswith('BOUGH_FAMILY_RETAIN_'):
        return N.module('new_island_bough_family_retention_native').main(N,mode.removeprefix('BOUGH_FAMILY_RETAIN_'),run_id)
    if mode.startswith('BOUGH_RETAIN_'):
        return N.module('new_island_bough_retention_native').main(N,mode[13:],run_id)
    if mode.startswith('CROWN_'):
        return N.module('new_island_tree_native').main(N,mode[6:],run_id,N.ROOT/'scripts/game/new_island_crown_native.json')
    if mode.startswith('CROWN2_'):
        return N.module('new_island_tree_native').main(N,mode[7:],run_id,N.ROOT/'scripts/game/new_island_crown_native_v2.json')
    if mode.startswith('CLUSTERS_'):
        return N.module('new_island_tree_native').main(N,mode[9:],run_id,N.ROOT/'scripts/game/new_island_leaf_clusters_native.json')
    if mode.startswith('CLUSTERS4_'):
        return N.module('new_island_tree_native').main(N,mode[10:],run_id,N.ROOT/'scripts/game/new_island_leaf_clusters_native_v4.json')
    if mode.startswith('CLUSTERS5_'):
        return N.module('new_island_tree_native').main(N,mode[10:],run_id,N.ROOT/'scripts/game/new_island_leaf_clusters_native_v5.json')
    views_path = ROOT / 'scripts/game/new_island_art_views.json'
    views = json.loads(views_path.read_text())['views']
    name = mode.removeprefix('VIEW_').lower()
    massing_mode = mode.removeprefix('MASSING_') if mode.startswith('MASSING_') else None
    if ((not mode.startswith('VIEW_') or name not in views) and massing_mode not in ('IMPORT_PILOT','IMPORT','REPLACE','CHECK','SAVE','AUDIT') and mode not in ('SURFACE_INSPECT','SURFACE_PREVIEW','SURFACE_SAVE','SURFACE_AUDIT')) or not re.fullmatch(r'[a-z0-9-]{1,70}', run_id):
        raise ValueError('Declared bounded art view required')
    out = Path('D:/SeaplaneVR-Authoring/new-island/art-native') / run_id
    out.mkdir(parents=True, exist_ok=False)
    record = dict(mode=mode, pid=os.getpid(), result='FAIL', script_sha256=N.sha(Path(__file__)), views_sha256=N.sha(views_path))
    try:
        if mode=='SURFACE_INSPECT':
            record.update(surface_inspect(N,out))
            N.write(out / 'result.json',record)
            return json.dumps(record)
        if mode in ('SURFACE_PREVIEW','SURFACE_SAVE','SURFACE_AUDIT'):
            record.update(surface(N,mode[8:],out))
            N.write(out / 'result.json',record)
            return json.dumps(record)
        if massing_mode:
            record.update(massing(N,massing_mode,out))
            N.write(out / 'result.json', record)
            return json.dumps(record)
        N.clean_world(False)
        p = N.config()
        p['review_cameras_local_m'] = views
        record.update(N.capture_view(p, out, name))
        record['view_definition'] = views[name]
        record['camera_type'] = 'editor camera proxy; not played cockpit' if name == 'landing_final_proxy' else 'actual Unreal editor viewport'
        N.write(out / 'result.json', record)
        return json.dumps(record)
    except Exception:
        record['error'] = traceback.format_exc()
        N.write(out / 'result.json', record)
        raise
