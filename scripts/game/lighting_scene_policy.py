"""Scoped foliage/water lighting policy, dispatched through serial Unreal MCP."""
from pathlib import Path
import copy, gzip, importlib.util, json, os, re
import unreal as U

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT/'gates/mcp/pier-lm-save-1'
TREE_LABELS = {'EF4_Coastal_%02d' % i for i in range(16) if i != 3}

def main(mode, run_id, baseline=None, prefix="lighting-policy", target_labels=None):
    base=Path(baseline) if baseline is not None else BASE
    wanted_labels=set(target_labels) if target_labels is not None else TREE_LABELS|{"GEN_Sea"}
    spec = importlib.util.spec_from_file_location('_lighting_policy_shared', ROOT/'scripts/game/water_discontinuity.py')
    W = importlib.util.module_from_spec(spec); spec.loader.exec_module(W)
    A,S,N,O,F = W.A,W.S,W.N,W.O,W.F
    S.require(mode in ['INSPECT','APPLY','SAVE','AUDIT','CLOSE'], 'Fixed scoped policy operation')
    S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id), 'Safe evidence ID')
    out = ROOT/'gates/mcp'/run_id
    S.require(not out.exists(), 'Retain previous receipts'); out.mkdir(parents=True)
    expected = json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()))
    pins = S.read(base/'result.json')['packages']
    before = O.observe(U,N)
    applied = mode in ['SAVE','AUDIT','CLOSE']
    if applied:
        for row in expected['actors'].values():
            if row['label'] in wanted_labels:
                for c in row['components'].values():
                    S.require(c['class']=='/Script/Engine.StaticMeshComponent', 'Only root mesh components')
                    c['mobility']=str(U.ComponentMobility.MOVABLE)
    S.compare_world(before,expected,N.C)
    level = U.get_editor_subsystem(U.LevelEditorSubsystem)
    S.require(not level.is_in_play_in_editor() and N.world(U).get_outermost().get_path_name()==S.MAP,
              'Production editor without PIE required')
    disk=A.packages(); mapfile='SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    if mode in ['AUDIT','CLOSE']:
        S.require(disk==S.read(ROOT/f'gates/mcp/{prefix}-save-1/result.json')['packages'], 'Exact saved policy packages')
    else:S.require(disk==pins, 'Saved baseline required before explicit save')
    S.require(set(disk)==set(pins) and all(disk[k]==v for k,v in pins.items() if k!=mapfile), 'Preserve every asset')
    dirty=O.dirty_package_names(U)
    S.require(not dirty or (mode=='SAVE' and set(dirty)=={S.MAP}), 'Only the scoped map may be dirty for save')
    def props(obj, names):
        return {k:str(obj.get_editor_property(k)) for k in names}
    def xyz(v): return [v.x,v.y,v.z]
    actors = list(U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors())
    targets = {a.get_actor_label():a for a in actors if a.get_actor_label() in wanted_labels}
    S.require(set(targets)==wanted_labels, 'Exact coastal foliage and sea inventory')
    rows = {}
    for label,actor in targets.items():
        c = actor.get_component_by_class(U.StaticMeshComponent)
        origin,extent = actor.get_actor_bounds(False)
        rows[label] = dict(actor=actor.get_path_name(), component=c.get_path_name(),
                          origin_cm=xyz(origin),extent_cm=xyz(extent),
                          properties=props(c,['mobility','lightmap_type','cast_shadow','cast_static_shadow',
                                              'cast_dynamic_shadow','cast_inset_shadow','affect_dynamic_indirect_lighting',
                                              'affect_distance_field_lighting','indirect_lighting_cache_quality']))
        rows[label]['materials'] = []
        for i in range(c.get_num_materials()):
            material = c.get_material(i); chain=[material.get_path_name()]
            while isinstance(material,U.MaterialInstance):
                material=material.get_editor_property('parent');chain.append(material.get_path_name())
            rows[label]['materials'].append(dict(chain=chain,properties=props(material,
                 ['blend_mode','shading_model','two_sided','use_material_attributes'])))
    if mode!='INSPECT':
        prior=S.read(ROOT/f'gates/mcp/{prefix}-inspect-1/result.json')['targets']
        wanted=copy.deepcopy(prior)
        if applied:
            for row in wanted.values():row['properties']['mobility']=str(U.ComponentMobility.MOVABLE)
        N.C.equal(rows,wanted,'Exact inspected target transforms, shading and lighting properties')
    if mode=='APPLY':
        for label,actor in targets.items():
            c=actor.get_component_by_class(U.StaticMeshComponent)
            S.require(c.get_attach_parent() is None and not c.is_simulating_physics(), 'Unattached non-simulated root required')
            actor.modify();c.modify();c.set_mobility(U.ComponentMobility.MOVABLE)
            S.require(c.get_editor_property('mobility')==U.ComponentMobility.MOVABLE, 'Explicit movable policy readback')
            expected['actors'][actor.get_path_name()]['components'][c.get_path_name()]['mobility']=str(U.ComponentMobility.MOVABLE)
            rows[label]['properties']['mobility']=str(U.ComponentMobility.MOVABLE)
        level.editor_set_game_view(True)
    if mode=='SAVE':S.require(level.save_current_level(),'Explicit map save failed')
    settings=N.world(U).get_world_settings()
    volumes=[]
    bounds=[]
    for actor in actors:
        if actor.get_class().get_name() in ['LightmassImportanceVolume','VolumetricLightmapDensityVolume']:
            origin,extent=actor.get_actor_bounds(False)
            volumes.append(dict(label=actor.get_actor_label(),class_name=actor.get_class().get_name(),origin_cm=xyz(origin),extent_cm=xyz(extent)))
        if actor.get_actor_label()!='GEN_Sea' and not before['actors'][actor.get_path_name()]['hidden']:
            origin,extent=actor.get_actor_bounds(False)
            if extent.length()>0:bounds.append(dict(label=actor.get_actor_label(),origin_cm=xyz(origin),extent_cm=xyz(extent)))
    result=dict(result='LIGHTING_POLICY_'+mode+'_PASS',pid=os.getpid(),targets=rows,volumes=volumes,bounds=bounds,
        lightmass=props(settings.get_editor_property('lightmass_settings'),['volume_lighting_method','volumetric_lightmap_detail_cell_size',
            'volumetric_lightmap_maximum_brick_memory_mb','volumetric_lightmap_spherical_harmonic_smoothing',
            'static_lighting_level_scale','num_indirect_lighting_bounces','num_sky_lighting_bounces']))
    after=O.observe(U,N); S.compare_world(after,expected,N.C)
    current=A.packages();S.require(set(current)==set(pins) and all(current[k]==v for k,v in pins.items() if k!=mapfile),'No asset changes')
    if mode!='SAVE':S.require(current==disk,'No implicit save')
    dirty=O.dirty_package_names(U)
    S.require(set(dirty)<=({S.MAP} if mode=='APPLY' else set()), 'Expected final dirty state')
    F.world_file(out/'world-after.json.gz',after)
    result.update(packages=current,dirty=dirty)
    U.log('LIGHTING_POLICY_UNBUILT_BEGIN '+run_id)
    U.SystemLibrary.execute_console_command(N.world(U),'DumpUnbuiltLightInteractions')
    U.log('LIGHTING_POLICY_UNBUILT_END '+run_id)
    F.write(out/'result.json',result)
    if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    if mode=='AUDIT':level.editor_set_game_view(True)
    return json.dumps(dict(result=result['result'],receipt=str(out/'result.json'),targets=len(rows),volumes=volumes))
