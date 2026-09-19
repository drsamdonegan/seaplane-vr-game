from pathlib import Path
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('shore-pattern-v001')
text=(P/'native-pilot.py').read_text().replace("P=H.with_name('canopy-volume-v001')","P=H.with_name('weathered-stones-v001')").replace('_island02_shore_pattern1','_island02_sediment_mosaic1').replace('ShorePattern_V1Trial','SedimentMosaic_V1Trial').replace('SHORE_PATTERN','SEDIMENT_MOSAIC').replace('JourneyBeforeShorePattern','JourneyBeforeSedimentMosaic').replace('reef_stones=124','reef_stones=599').replace('tree_source_sha256=saved[\'tree_source_sha256\'],','tree_source_sha256=saved[\'tree_source_sha256\'],tree_derivatives=saved[\'tree_derivatives\'],').replace("runpy.run_path(str(H/'prepare3.py'))","runpy.run_path(str(H/'prepare.py'))")
text=text.replace("elif mode=='PREPARE2':r.update(runpy.run_path(str(H/'prepare2.py'))['run'](N,s,H,DEST));verify()", "elif mode=='RESTORE':\n    assert not s.get('saved');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=s['before'],selected='Original');verify();N.clean_world();r.update(result='SEDIMENT_MOSAIC_ORIGINAL_RESTORED')")
text=text.replace("shore_detail=dict(position=[16,221,1.5],target=[25,226,.6])","shore_detail=dict(position=[35,213,1.05],target=[37,217,-1])")
(H/'native-pilot.py').write_text(text)
print('Serial inspector prepared; no Unreal assets changed')
