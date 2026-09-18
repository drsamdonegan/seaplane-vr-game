"""Preview shelf sediment on slopes while retaining submerged limestone walls."""
from pathlib import Path
import json,gzip,os,traceback,runpy
H=Path(__file__).parent;P=H.with_name('lagoon-water-v001');B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');KEY='_island02_lagoon_shore1'

def main(N,mode,run_id):
    U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');observe=lambda:O.observe(U,V);editor=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);canonical=N.MAP;study=json.loads((P/'study-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None);sun_state=runpy.run_path(str(P/'caustic-study.py'))['light_state']
    def clean():
        assert not level.is_in_play_in_editor() and not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
        dirty=[p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()];assert set(dirty)<=({s['active_map']} if s and s.get('applied') else set()),dirty
    def verify():
        assert s and s['pid']==os.getpid() and editor.get_editor_world().get_outermost().get_path_name()==s['active_map'];V.C.equal(observe(),s['after'],'Current shore review world exact');V.C.equal(sun_state(U,s['sun_component']),s['sun_before'],'Corrected caustic light unchanged');clean()
    if mode in ('MOTION_STATUS','MOTION_CANCEL'):
        assert s and s['pid']==os.getpid() and s.get('motion',{}).get('run_id')==run_id
        if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
        return json.dumps(s['motion']['record'])
    assert not s or not s.get('motion',{}).get('active'),'Motion callback still active'
    out=B/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
    try:
        if mode=='OPEN':
            N.clean_world();assert not s;before=observe();V.C.equal(before,json.loads(gzip.decompress((B/'aaa03-continuous69-inspect-1/world-before.json.gz').read_bytes())),'Canonical before shore review')
            for rel,digest in study['retained_packages'].items():assert N.sha(content/rel)==digest,rel
            assert U.EditorLoadingAndSavingUtils.load_map(study['map']);after=observe();V.C.equal(after,json.loads(gzip.decompress((P/'study-world.json.gz').read_bytes())),'Saved LagoonWater01 exact')
            actor=next(k for k,v in after['actors'].items() if v['label']=='Island02_Continuous69_Diagnostic');component=next(k for k,v in after['actors'][actor]['components'].items() if v['class'].endswith('.StaticMeshComponent'));sun=next(k for k,v in after['actors'].items() if v['label']=='Sun');sun_component=next(k for k,v in after['actors'][sun]['components'].items() if v['class'].endswith('.DirectionalLightComponent'));light=sun_state(U,sun_component);assert light['material']=='/Game/SeaplaneVR/Islands/Island02/LagoonWater_V1Trial/M_LagoonCaustics01.M_LagoonCaustics01'
            s=dict(pid=os.getpid(),canonical=before,before=after,after=after,active_map=study['map'],applied=False,actor=actor,component=component,sun_component=sun_component,sun_before=light);setattr(U,KEY,s);verify();(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(after).encode()));N.write(H/'sun-before.json',light);r.update(result='LAGOON_SHORE1_CURRENT_MAP_OPENED',actors=len(after['actors']),map=study['map'])
        else:
            verify();N.MAP=s['active_map']
            if mode=='INSPECT':
                c=U.find_object(None,s['component']);assert c;mi=c.get_material(0);assert mi.get_path_name()=='/Game/SeaplaneVR/Islands/Island02/Limestone_V1Trial/MI_Limestone01.MI_Limestone01';parent=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,parent);r.update(result='LAGOON_SHORE1_ROCK_INSPECTED',signature=sig,viewport_mode=str(U.AutomationLibrary.get_editor_active_viewport_view_mode()));N.write(H/'inspection.json',dict(component=c.get_path_name(),actor=s['actor'],material=mi.get_path_name(),parent=parent.get_path_name(),signature=sig,graph=graph,bindings=[m.get_path_name() if m else None for m in c.get_materials()]))
            elif mode=='MOTION_START':
                helper=H/'motion.py';(out/'executed-motion.py').write_bytes(helper.read_bytes());return runpy.run_path(str(helper))['start'](N,s,out,run_id,observe)
            elif mode in ('PREPARE','APPLY','REVISE','SAVE','REOPEN','RESTORE'):
                helper=H/'material-study.py';(out/'executed-study.py').write_bytes(helper.read_bytes());r.update(runpy.run_path(str(helper))['main'](N,s,mode,out,study))
            elif mode.startswith('VIEW_'):
                assert U.AutomationLibrary.get_editor_active_viewport_view_mode()==U.ViewModeIndex.VMI_LIT
                p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views['shore_close']=dict(position=[38,164,2.6],target=[60,171,-2]);p['review_cameras_local_m']=views;name=dict(VIEW_ARCH='arch_passage',VIEW_JETTY='jetty_float_height',VIEW_BEACH='beach_to_water',VIEW_OVERHEAD='lagoon_overhead',VIEW_CLOSE='shore_close')[mode];r.update(N.capture_view(p,out,name));r['view_definition']=views[name]
            elif mode=='CLOSE':
                assert not s['applied'];assert U.EditorLoadingAndSavingUtils.load_map(canonical);N.MAP=canonical;clean();V.C.equal(observe(),s['canonical'],'Canonical restored after shore review');setattr(U,KEY,None);r.update(result='LAGOON_SHORE1_CANONICAL_RESTORED')
            else:raise ValueError(mode)
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
    finally:N.MAP=canonical
