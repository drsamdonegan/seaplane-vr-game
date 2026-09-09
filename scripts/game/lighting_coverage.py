"""Explicit native importance and VLM volumes; never initiates a lighting bake."""
from pathlib import Path
import copy, gzip, importlib.util, json, math, os, re
import unreal as U
ROOT=Path(__file__).resolve().parents[2]

def main(mode,run_id):
    spec=importlib.util.spec_from_file_location('_coverage_shared',ROOT/'scripts/game/water_discontinuity.py')
    W=importlib.util.module_from_spec(spec);spec.loader.exec_module(W);A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
    S.require(mode in ['INSPECT','APPLY','SAVE','AUDIT','CLOSE'],'Fixed coverage operation')
    S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id),'Safe evidence ID')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Retain evidence');out.mkdir(parents=True)
    p=S.read(ROOT/'scripts/game/lighting_coverage.json');base=ROOT/p['baseline']
    baseline=json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()))
    pins=S.read(base/'result.json')['packages'];disk=A.packages();mapfile='SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    level=U.get_editor_subsystem(U.LevelEditorSubsystem);world=N.world(U)
    S.require(world.get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production editor required')
    S.require(set(disk)==set(pins) and all(disk[k]==v for k,v in pins.items() if k!=mapfile),'Preserve all asset packages')
    if mode in ['AUDIT','CLOSE']:
        S.require(disk==S.read(ROOT/'gates/mcp/lighting-coverage-save-1/result.json')['packages'],'Exact saved packages')
    else:S.require(disk==pins,'Preserve baseline before explicit save')
    dirty=O.dirty_package_names(U)
    S.require(not dirty or (mode=='SAVE' and set(dirty)=={S.MAP}),'Only scoped map may be dirty for save')
    before=O.observe(U,N);actor_sub=U.get_editor_subsystem(U.EditorActorSubsystem)
    existing=[a for a in actor_sub.get_all_level_actors() if isinstance(a,(U.LightmassImportanceVolume,U.VolumetricLightmapDensityVolume))]
    if mode in ['INSPECT','APPLY']:
        S.require(not existing,'Inspected empty lighting-volume inventory required')
        S.compare_world(before,baseline,N.C)
    else:
        applied=json.loads(gzip.decompress((ROOT/'gates/mcp/lighting-coverage-apply-1/world-after.json.gz').read_bytes()))
        S.compare_world(before,applied,N.C)
    settings=world.get_world_settings().get_editor_property('lightmass_settings')
    S.require(settings.volumetric_lightmap_detail_cell_size==p['detail_cell_cm'] and
        settings.volumetric_lightmap_maximum_brick_memory_mb==p['maximum_brick_memory_mb'] and
        settings.volume_lighting_method==U.VolumeLightingMethod.VLM_VOLUMETRIC_LIGHTMAP,'Preserve native volumetric budget and method')
    profile=[dict(p['importance'],class_name='LightmassImportanceVolume')]+[dict(v,class_name='VolumetricLightmapDensityVolume') for v in p['density']]
    default=U.get_default_object(U.VolumetricLightmapDensityVolume).get_editor_property('allowed_mip_level_range')
    api=dict(density_interval_type=type(default).__name__,density_interval_default=default.export_text(),
             importance_class=U.LightmassImportanceVolume.static_class().get_path_name())
    if mode=='APPLY':
        S.require(S.read(ROOT/'gates/mcp/lighting-coverage-inspect-1/result.json')['profile']==profile,'Previously inspected exact profile required')
        for row in profile:
            minimum,maximum=row['min_cm'],row['max_cm'];center=[(a+b)/2 for a,b in zip(minimum,maximum)]
            cls=getattr(U,row['class_name']);actor=actor_sub.spawn_actor_from_class(cls,U.Vector(*center),U.Rotator())
            S.require(actor is not None,'Native volume factory failed')
            actor.set_actor_label(row['label']);actor.set_editor_property('tags',['environment-lighting:coverage-v1'])
            actor.set_actor_hidden_in_game(True);actor.set_editor_property('is_editor_only_actor',True)
            origin,extent=actor.get_actor_bounds(False)
            S.require(min(extent.x,extent.y,extent.z)>0,'Native factory must produce a real brush, not an empty actor')
            actor.set_actor_scale3d(U.Vector(*[(b-a)/(2*e) for a,b,e in zip(minimum,maximum,[extent.x,extent.y,extent.z])]))
            actor.set_actor_location(U.Vector(*center),False,False)
            if 'mips' in row:
                interval=actor.get_editor_property('allowed_mip_level_range')
                interval.set_editor_property('min',row['mips'][0]);interval.set_editor_property('max',row['mips'][1])
                actor.set_editor_property('allowed_mip_level_range',interval)
        level.editor_set_game_view(True)
        existing=[a for a in actor_sub.get_all_level_actors() if isinstance(a,(U.LightmassImportanceVolume,U.VolumetricLightmapDensityVolume))]
    rows={}
    if mode!='INSPECT':
        S.require(len(existing)==len(profile),'Exact coverage volume count')
        for row in profile:
            matches=[a for a in existing if a.get_actor_label()==row['label']]
            S.require(len(matches)==1,'Exact volume identity');actor=matches[0]
            S.require(actor.get_class().get_name()==row['class_name'],'Native volume class')
            origin,extent=actor.get_actor_bounds(False);v=[origin.x,origin.y,origin.z];e=[extent.x,extent.y,extent.z]
            minimum=[a-b for a,b in zip(v,e)];maximum=[a+b for a,b in zip(v,e)]
            S.require(max(abs(a-b) for a,b in zip(minimum+maximum,row['min_cm']+row['max_cm']))<.05,'Exact native brush coverage')
            components=actor.get_components_by_class(U.PrimitiveComponent)
            S.require(components and all(c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION for c in components),'Volumes must not obstruct gameplay')
            S.require(actor.get_editor_property('hidden') and actor.get_editor_property('is_editor_only_actor'),'Coverage actors must be editor-only and hidden in game')
            result=dict(path=actor.get_path_name(),min_cm=minimum,max_cm=maximum,collision='NO_COLLISION')
            if 'mips' in row:
                interval=actor.get_editor_property('allowed_mip_level_range')
                result['mips']=[interval.get_editor_property('min'),interval.get_editor_property('max')]
                S.require(result['mips']==row['mips'],'Native mip range')
            rows[row['label']]=result
    if mode=='SAVE':S.require(level.save_current_level(),'Explicit coverage map save')
    after=O.observe(U,N);original=copy.deepcopy(after)
    for a in existing:original['actors'].pop(a.get_path_name())
    S.compare_world(original,baseline,N.C)
    if mode!='APPLY':S.compare_world(after,before,N.C)
    current=A.packages();S.require(set(current)==set(pins) and all(current[k]==v for k,v in pins.items() if k!=mapfile),'No asset changes')
    if mode!='SAVE':S.require(current==disk,'No implicit save')
    dirty=O.dirty_package_names(U);S.require(set(dirty)<=({S.MAP} if mode=='APPLY' else set()),'Expected dirty state')
    F.world_file(out/'world-after.json.gz',after)
    result=dict(result='LIGHTING_COVERAGE_'+mode+'_PASS',pid=os.getpid(),profile=profile,api=api,volumes=rows,
                actors=len(after['actors']),packages=current,dirty=dirty,settings_unchanged=True,bake_attempted=False)
    F.write(out/'result.json',result)
    if mode=='CLOSE':U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR')
    if mode=='AUDIT':level.editor_set_game_view(True)
    return json.dumps({k:v for k,v in result.items() if k not in ['profile','api','volumes','packages']})
