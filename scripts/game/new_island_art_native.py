"""Versioned island_02 art operations, reached through the serial Unreal MCP tool."""
from pathlib import Path
import importlib.util
import json
import os
import re
import shutil
import traceback

ROOT = Path(__file__).resolve().parents[2]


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
    if 'parent_name' not in row:return source.get_editor_property('parent')
    path=settings['native_directory']+'/'+row['parent_name']
    parent=U.load_asset(path) if U.EditorAssetLibrary.does_asset_exist(path) else None
    edits=settings['parent_code_edits']
    if parent is None and mode=='PREVIEW':
        parent=U.EditorAssetLibrary.duplicate_asset(expected['parent'],path)
        if not parent:raise RuntimeError('Island material parent copy failed')
        nodes=[n for n in E.get_material_expressions(parent) if isinstance(n,U.MaterialExpressionCustom)]
        for description,code in edits.items():
            matches=[n for n in nodes if n.get_editor_property('description')==description]
            original=[n for n in expected['nodes'] if n.get('description')==description]
            if len(matches)!=1 or len(original)!=1 or str(matches[0].get_editor_property('code'))!=original[0]['code']:
                raise RuntimeError('Inspected material expression changed: '+description)
            matches[0].set_editor_property('code',code)
        U.EditorAssetLibrary.set_metadata_tag(parent,'SeaplaneVR.SourceParent',expected['parent'])
        E.recompile_material(parent)
        if not U.EditorAssetLibrary.save_loaded_asset(parent,False):raise RuntimeError('Island material parent save failed')
    if not parent or U.EditorAssetLibrary.get_metadata_tag(parent,'SeaplaneVR.SourceParent')!=expected['parent']:
        raise RuntimeError('Island material parent provenance differs')
    codes={str(n.get_editor_property('description')):str(n.get_editor_property('code')) for n in E.get_material_expressions(parent) if isinstance(n,U.MaterialExpressionCustom)}
    if any(codes.get(description)!=code for description,code in edits.items()):raise RuntimeError('Island material mapping differs')
    stats=E.get_statistics(parent)
    N.write(out/(row['parent_name']+'.json'),dict(parent=parent.get_path_name(),origin=expected['parent'],edits=edits,
            pixel_instructions=int(stats.get_editor_property('num_pixel_shader_instructions')),samplers=int(stats.get_editor_property('num_samplers'))))
    return parent


def surface(N,mode,out):
    U=N.U;E=U.MaterialEditingLibrary
    N.clean_world(mode=='PREVIEW' or mode=='AUDIT')
    pipeline=json.loads((ROOT/'scripts/game/new_island_art_pipeline.json').read_text())
    if not re.fullmatch(r'new_island_massing(?:_v[0-9]+)?\.json',pipeline['candidate_config']):raise ValueError('Declared art source config required')
    p=json.loads((ROOT/'scripts/game'/pipeline['candidate_config']).read_text())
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
        targets[role]=mi
    actors=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if p['actor_tag'] in [str(t) for t in a.tags]]
    records=[]
    for a in actors:
        component=a.static_mesh_component
        for i,slot in enumerate(component.static_mesh.get_editor_property('static_materials')):
            slot_name=str(slot.get_editor_property('material_slot_name')).lower()
            matches=[role for role in targets if slot_name.endswith(role)]
            if not matches:continue
            if len(matches)!=1:raise RuntimeError('Ambiguous source surface role')
            target=targets[matches[0]];before=component.get_material(i)
            if mode=='PREVIEW':component.set_material(i,target)
            if component.get_material(i)!=target:raise RuntimeError('Incomplete surface binding')
            records.append(dict(actor=a.get_path_name(),slot=i,role=matches[0],before=before.get_path_name(),after=target.get_path_name()))
    if len(records)!=32:raise RuntimeError('Expected two roles on sixteen cliff sectors')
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
    if any(not re.fullmatch(r'new_island(?:_massing(?:_v[0-9]+)?)?\.json', pipeline[k]) for k in ('candidate_config','previous_config')):
        raise ValueError('Declared versioned terrain configs required')
    p = json.loads((ROOT/'scripts/game'/pipeline['candidate_config']).read_text())
    old = json.loads((ROOT/'scripts/game'/pipeline['previous_config']).read_text())
    if mode in ('IMPORT_PILOT','IMPORT'):
        return N.import_meshes(p,out,mode=='IMPORT_PILOT')
    if mode == 'REPLACE':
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
        if len(actors)!=len(meshes):raise RuntimeError('Exact old terrain set required')
        previous = [dict(actor=a.get_path_name(),mesh=a.static_mesh_component.static_mesh.get_path_name(),
                         tags=[str(t) for t in a.tags],transform=N.pose(a.get_actor_transform())) for a in actors]
        N.write(out/'previous-bindings.json',previous)
        map_file = ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
        shutil.copy2(map_file,out/'L_IslandJourney_V1-before.umap')
        # Keep actor identities, transforms and collision profiles. Change only the owned
        # terrain bindings/tag; the jetty and every home actor remain exactly as inspected.
        with U.ScopedEditorTransaction('Island02 limestone massing revision 1'):
            for a in actors:
                component = a.static_mesh_component
                component.set_static_mesh(meshes[component.static_mesh.get_name()])
                a.set_editor_property('tags',[U.Name('island_02'),U.Name(p['actor_tag'])])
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
        if preserved['destination_actors']!=18:raise RuntimeError('Undeclared destination actors')
        if mode=='SAVE' and not U.get_editor_subsystem(U.LevelEditorSubsystem).save_current_level():
            raise RuntimeError('Map save failed')
        if mode in ('SAVE','AUDIT'):
            N.clean_world()
            N.write(out/'packages.json',N.packages())
        return dict(result='MASSING_'+mode+'_PASS',preservation=preserved,collision=check,jetty=jetty,
                    map_sha256=N.sha(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),
                    scope='Source/native terrain and static contact checks; art, played and performance gates are separate')
    raise ValueError('Declared massing operation required')


def main(mode, run_id):
    spec = importlib.util.spec_from_file_location('_island02_art_base', ROOT / 'scripts/game/new_island_native.py')
    N = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(N)
    if mode.startswith('LAGOON_'):
        return N.module('new_island_lagoon_native').main(N,mode[7:],run_id)
    if mode.startswith('CANOPY_'):
        return N.module('new_island_canopy_native').main(N,mode[7:],run_id)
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
