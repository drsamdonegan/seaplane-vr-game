"""Narrow Unreal MCP diagnostics, restricted to the actual production PIE aircraft.

HIDE/RESTORE use the native runtime setter without PostEdit reconstruction.
No assets, inputs, physics, attachments or needle readings are changed.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import unreal as U

ROOT=Path(__file__).resolve().parents[3]
CONTENT=ROOT/'unreal/SeaplaneVR/Content'
MAP='SeaplaneVR/Maps/L_IslandJourney_V1.umap'
DEST='/Game/SeaplaneVR/Aircraft/Instruments_V1/'


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def xyz(v): return [v.x,v.y,v.z]


def main(mode,run_id):
    assert mode in ('CAPABILITIES','HIDE_PANEL','RESTORE_PANEL','ISOLATE_NEEDLES','RESTORE_AIRCRAFT',
                    'HIDE_WELL','RESTORE_WELL','OCCLUSION_OFF','OCCLUSION_RESTORE','GAME_VIEW')
    assert re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}',run_id or '')
    run=ROOT/'gates/mcp'/run_id;assert not run.exists();run.mkdir(parents=True)
    world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_game_world()
    assert world is not None and 'UEDPIE_' in world.get_path_name() and 'L_IslandJourney_V1' in world.get_path_name()
    actors=[a for a in U.GameplayStatics.get_all_actors_of_class(world,U.SeaplaneJourneyAircraft)
            if 'navruntime:aircraft' in [str(t) for t in a.get_editor_property('tags')]]
    assert len(actors)==1
    actor=actors[0]
    panel=[c for c in actor.get_components_by_class(U.StaticMeshComponent)
           if 'seaplane-part:Panel' in [str(t) for t in c.get_editor_property('component_tags')]]
    assert len(panel)==1;panel=panel[0]
    presenters=list(actor.get_components_by_class(U.SeaplaneInstrumentComponent))
    assert len(presenters)==1
    presenter=presenters[0]
    assert presenter.get_editor_property('instruments_ready') and presenter.get_editor_property('instrument_data_valid')
    assert panel.get_attach_parent()==actor.get_editor_property('physics_body')
    panel_path=panel.get_editor_property('static_mesh').get_path_name()
    assert panel_path in (DEST+'Panel.Panel','/Game/SeaplaneVR/Aircraft/InstrumentLettering_V1/Panel.Panel','/Game/SeaplaneVR/Aircraft/Tachometer_V1/Panel.Panel')
    assets=[CONTENT/MAP]+sorted((CONTENT/DEST[6:]).glob('*.uasset'))
    if 'InstrumentLettering_V1' in panel_path:
        assets.append(CONTENT/'SeaplaneVR/Aircraft/InstrumentLettering_V1/Panel.uasset')
    if 'Tachometer_V1' in panel_path:
        assets.extend(sorted((CONTENT/'SeaplaneVR/Aircraft/Tachometer_V1').glob('*.uasset')))
    before={str(p.relative_to(CONTENT)):sha(p) for p in assets}
    def state():
        return {'panel':panel.get_path_name(),'parent':panel.get_attach_parent().get_path_name(),
                'hidden_in_game':bool(panel.get_editor_property('hidden_in_game')),
                'visible':bool(panel.get_editor_property('visible')),
                'presenter_ready':bool(presenter.get_editor_property('instruments_ready')),
                'presenter_valid':bool(presenter.get_editor_property('instrument_data_valid')),
                'error':str(presenter.get_editor_property('instrument_error'))}
    result={'schema':'instrument-render-probe-v1','mode':mode,'pid':os.getpid(),
            'acceptance_eligible':False,'before':state(),'saved_hashes':before}
    if mode=='CAPABILITIES':
        result['capabilities']={name:hasattr(U,name) for name in
                              ('KismetProceduralMeshLibrary','GeometryScriptLibrary_StaticMeshFunctions','SystemLibrary')}
        result['runtime_set_hidden_doc']=panel.set_hidden_in_game.__doc__
        if hasattr(U,'KismetProceduralMeshLibrary'):
            result['native_mesh_read_doc']=U.KismetProceduralMeshLibrary.get_section_from_static_mesh.__doc__
    elif mode in ('HIDE_PANEL','RESTORE_PANEL'):
        desired=mode=='HIDE_PANEL'
        assert bool(panel.get_editor_property('hidden_in_game'))!=desired
        panel.set_hidden_in_game(desired,False)
        assert bool(panel.get_editor_property('hidden_in_game'))==desired
    elif mode=='GAME_VIEW':
        editor=U.get_editor_subsystem(U.LevelEditorSubsystem)
        result['game_view_before']=bool(editor.editor_get_game_view())
        editor.editor_set_game_view(True)
        result['game_view_after']=bool(editor.editor_get_game_view())
        assert result['game_view_after']
    elif mode in ('OCCLUSION_OFF','OCCLUSION_RESTORE'):
        old=U.SystemLibrary.get_console_variable_bool_value('r.AllowOcclusionQueries')
        desired=mode=='OCCLUSION_RESTORE'
        assert old!=desired
        U.SystemLibrary.execute_console_command(world,'r.AllowOcclusionQueries '+str(int(desired)),None)
        result['occlusion_queries']={'before':old,'after':U.SystemLibrary.get_console_variable_bool_value('r.AllowOcclusionQueries')}
        assert result['occlusion_queries']['after']==desired
    elif mode in ('HIDE_WELL','RESTORE_WELL'):
        well=[c for c in actor.get_components_by_class(U.StaticMeshComponent)
              if 'seaplane-part:CockpitWell' in [str(t) for t in c.get_editor_property('component_tags')]]
        assert len(well)==1;well=well[0]
        desired=mode=='HIDE_WELL'
        assert bool(well.get_editor_property('hidden_in_game'))!=desired
        result['well']={'path':well.get_path_name(),'mesh':well.get_editor_property('static_mesh').get_path_name()}
        well.set_hidden_in_game(desired,False)
        result['well']['hidden_after']=bool(well.get_editor_property('hidden_in_game'))
    elif mode in ('ISOLATE_NEEDLES','RESTORE_AIRCRAFT'):
        others={c.get_path_name():c for c in actor.get_components_by_class(U.StaticMeshComponent)
                if not any(str(t).startswith('seaplane-instrument:') for t in c.get_editor_property('component_tags'))}
        result['other_hidden_before']={p:bool(c.get_editor_property('hidden_in_game')) for p,c in others.items()}
        if mode=='ISOLATE_NEEDLES':
            assert run_id=='p2-instrument-render-isolate'
            for c in others.values(): c.set_hidden_in_game(True,False)
        else:
            isolated=json.loads((ROOT/'gates/mcp/p2-instrument-render-isolate/result.json').read_text())
            assert isolated['pid']==os.getpid() and isolated['other_hidden_before'].keys()==others.keys()
            for path,c in others.items(): c.set_hidden_in_game(isolated['other_hidden_before'][path],False)
        result['other_hidden_after']={p:bool(c.get_editor_property('hidden_in_game')) for p,c in others.items()}
    assert {str(p.relative_to(CONTENT)):sha(p) for p in assets}==before
    result.update(after=state(),saved_unchanged=True)
    (run/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    return json.dumps(result)
