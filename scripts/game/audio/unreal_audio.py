"""Fixed MCP audio import and audit. Never saves or modifies the open map."""
from pathlib import Path
import hashlib,json,re
import unreal as U
ROOT=Path(__file__).resolve().parents[3]
DEST='/Game/SeaplaneVR/Audio/Island_V1'
def require(v,m):
    if not v: raise RuntimeError(m)
def main(mode,run_id):
    if mode=='CAPABILITIES':
        return json.dumps({'subsystem_helpers':[x for x in dir(U) if 'subsystem' in x.lower()],
                           'object_iterator':hasattr(U,'ObjectIterator'),'audio_helpers':[x for x in dir(U) if 'Mixer' in x or 'RecordingExport' in x]})
    require(mode in ('PREFLIGHT','IMPORT','AUDIT','RUNTIME','RECORD_START','RECORD_STOP'),'Unknown audio operation')
    manifest=json.loads((ROOT/'artifacts/audio/island-v1/manifest.json').read_text())
    es=U.get_editor_subsystem(U.UnrealEditorSubsystem)
    runtime=mode in ('RUNTIME','RECORD_START','RECORD_STOP')
    world=es.get_game_world() if runtime else es.get_editor_world()
    require(world is not None,'Expected active world')
    before={'world':world.get_path_name(),'dirty_maps':[x.get_path_name() for x in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()]}
    map_package=re.sub(r'/UEDPIE_\d+_','/',world.get_path_name().split('.')[0])
    map_file=ROOT/'unreal/SeaplaneVR/Content'/(map_package.removeprefix('/Game/')+'.umap')
    map_sha=hashlib.sha256(map_file.read_bytes()).hexdigest() if map_file.exists() else None
    assets=[]
    if mode in ('RUNTIME','RECORD_START','RECORD_STOP'):
        game=es.get_game_world();require(game is not None,'Start PIE first')
        matches=[s for s in U.ObjectIterator(U.WorldSubsystem) if s.get_outer()==game and s.get_class().get_name()=='SeaplaneIslandAudioSubsystem']
        require(len(matches)==1,'Expected one island audio subsystem');sub=matches[0]
        comps=[c for c in game.get_world_settings().get_components_by_class(U.AudioComponent)
               if c.get_editor_property('sound') and c.get_editor_property('sound').get_path_name().startswith(DEST+'/')]
        require(len(comps)==6,'Expected six runtime audio components')
        if mode=='RECORD_START': U.AudioMixerLibrary.start_recording_output(game,45.0)
        if mode=='RECORD_STOP': U.AudioMixerLibrary.stop_recording_output(game,U.AudioRecordingExportType.WAV_FILE,'Island_runtime',str(ROOT/'gates/island-audio'))
        result={'mode':mode,'subsystem':sub.get_path_name(),'game_seconds':U.GameplayStatics.get_time_seconds(game),
                'sources':[{'sound':c.get_editor_property('sound').get_path_name(),
                 'playing':c.is_playing(),'volume':c.get_editor_property('volume_multiplier'),
                 'pitch':c.get_editor_property('pitch_multiplier'),'location':str(c.get_world_location())} for c in comps]}
    else:
        for row in manifest['assets']:
            path=DEST+'/'+row['output']; source=ROOT/'artifacts/audio/island-v1'/(row['output']+'.wav')
            require(hashlib.sha256(source.read_bytes()).hexdigest()==row['wav_sha256'],'Source hash changed')
            sound=U.load_asset(path) if U.EditorAssetLibrary.does_asset_exist(path) else None
            if mode=='IMPORT' and sound is None:
                task=U.AssetImportTask();task.filename=str(source);task.destination_path=DEST
                task.destination_name=row['output'];task.automated=True;task.save=False;task.replace_existing=False
                task.factory=U.SoundFactory();U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
                require(len(task.imported_object_paths)==1,'Expected one imported wave')
                sound=U.load_asset(task.imported_object_paths[0]);require(isinstance(sound,U.SoundWave),'Expected SoundWave')
                sound.set_editor_property('looping',row['loop'])
                sound.set_editor_property('virtualization_mode',U.VirtualizationMode.PLAY_WHEN_SILENT if row['loop'] else U.VirtualizationMode.DISABLED)
                sound.set_editor_property('volume',1.0)
                U.EditorAssetLibrary.set_metadata_tag(sound,'AudioLicense',manifest['license'])
                U.EditorAssetLibrary.set_metadata_tag(sound,'AudioSource',row.get('url','derived from SW_EngineStart'))
                U.EditorAssetLibrary.set_metadata_tag(sound,'SourceSHA256',row['wav_sha256'])
                require(U.EditorAssetLibrary.save_loaded_asset(sound,False),'Audio save failed')
            facts={'asset':path,'exists':sound is not None}
            if sound:
                facts.update(looping=sound.get_editor_property('looping'),duration=sound.get_editor_property('duration'),
                             channels=sound.get_editor_property('num_channels'),license=U.EditorAssetLibrary.get_metadata_tag(sound,'AudioLicense'))
                require(U.EditorAssetLibrary.get_metadata_tag(sound,'SourceSHA256')==row['wav_sha256'],'Existing audio source hash differs')
                require(facts['looping']==row['loop'],'Loop flag differs')
                require(facts['channels']==1,'Spatial source must be mono')
                require(abs(facts['duration']-row['duration'])<.1,'Duration differs')
            elif mode=='AUDIT': raise RuntimeError('Missing audio asset '+path)
            assets.append(facts)
        result={'mode':mode,'assets':assets,'before':before}
    after={'world':world.get_path_name(),'dirty_maps':[x.get_path_name() for x in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()]}
    require(before==after,'Editor map or dirty-map state changed')
    require(map_sha is None or hashlib.sha256(map_file.read_bytes()).hexdigest()==map_sha,'Saved map bytes changed')
    result['map_sha256']=map_sha
    out=ROOT/'gates/island-audio'/run_id;out.mkdir(parents=True,exist_ok=True)
    (out/'receipt.json').write_text(json.dumps(result,indent=2)+'\n')
    return json.dumps(result)
