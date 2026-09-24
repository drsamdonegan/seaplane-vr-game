"""Retain qualified current boundary and wooded-slope ground as SurfaceV9."""
from pathlib import Path
import gc,gzip,json,os,shutil,traceback
HERE=Path(__file__).parent;BASE=Path('D:/SeaplaneVR-Authoring/new-island/art-native');STATE='_island02_ground_coverage_retention'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def zipped(p,data):p.write_bytes(gzip.compress(json.dumps(data).encode()))
def main(N,mode,run_id):
    assert mode in ('INSPECT','APPLY','SAVE','AUDIT')
    U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');A=N.module('new_island_art_native')
    q=read(HERE/'config.json');settingsfile=N.ROOT/'scripts/game/new_island_surfaces.json';mapfile=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';mapkey='SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    out=BASE/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)))
    def observe():return N.module('assign_production_cockpit').observe(U,V)
    def normalize(data):
        return json.loads(json.dumps(data).replace('/Surface_V9/MI_Island02_RockyRidge.MI_Island02_RockyRidge','/Surface_V8/MI_Island02_RockyRidge.MI_Island02_RockyRidge').replace('/Surface_V9/MI_Island02_Limestone.MI_Island02_Limestone','/Surface_V8/MI_Island02_Limestone.MI_Island02_Limestone'))
    try:
        qualification=read(HERE/'qualification.json');assert qualification['decision']=='RETAIN_CURRENT_BOUNDARY_AND_WOODED_SLOPE_COVERAGE'
        for path,digest in qualification['pins'].items():assert N.sha(Path(path))==digest
        if mode=='INSPECT':
            N.clean_world();assert not getattr(U,STATE,None) and N.sha(mapfile)==q['expected_map_sha256'];before=observe();packages=N.packages();rows=[];config=read(settingsfile)
            for role,path in [('rock',config['materials']['rock']['source']),('ground','/Game/SeaplaneVR/Islands/Island02/GroundCoverage_V1/MI_RockyRidge')]:
                mi=U.load_asset(path);parent=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,parent)
                if role=='ground':assert sig==read(BASE/'aaa05-ground-coverage-prepare-1/result.json')['signature']
                params={};R=N.module('probe_production_water')
                for kind in ('scalar','vector','texture'):
                    getter=getattr(E,'get_material_instance_'+kind+'_parameter_value');params[kind]={str(n):R.encode(getter(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)}
                rows.append(dict(role=role,instance=mi.get_path_name(),parent=parent.get_path_name(),source_parent_signature=sig,parameters=params));N.write(out/(role+'-graph.json'),graph)
            N.write(HERE/'existing-limestone.json',rows);N.write(out/'existing-limestone.json',rows)
            s=dict(pid=os.getpid(),before=before,packages=packages,original_settings=settingsfile.read_bytes(),rows=rows);setattr(U,STATE,s)
            zipped(out/'world-before.json.gz',before);N.write(out/'packages-before.json',packages);shutil.copy2(mapfile,HERE/'L_IslandJourney_V1-before.umap');(HERE/'new_island_surfaces.json.before').write_bytes(s['original_settings'])
            N.clean_world();V.C.equal(observe(),before,'Read-only retention inspection');assert N.packages()==packages;r['result']='GROUND_RETENTION_INSPECTED'
        elif mode=='APPLY':
            N.clean_world();s=getattr(U,STATE,None);assert s and s['pid']==os.getpid() and N.sha(mapfile)==q['expected_map_sha256'] and N.packages()==s['packages'];V.C.equal(observe(),s['before'],'Inspected saved world')
            config=read(settingsfile);assert settingsfile.read_bytes()==s['original_settings'];config.update(revision=9,native_directory='/Game/SeaplaneVR/Islands/Island02/Surface_V9',inspection_receipt=str(HERE/'existing-limestone.json'),intent='Current V34 ground boundary and wooded-slope soil coverage, qualified GroundCoverageV1. Limestone unchanged. Terrain and all822approvedplants preserved.')
            ground=next(x for x in s['rows'] if x['role']=='ground');row=config['materials']['ground'];row.update(source=ground['instance'],source_parent_signature=ground['source_parent_signature'],source_packages={})
            for run in ('aaa05-ground-shape-prepare-1','aaa05-ground-coverage-prepare-1'):
                row['source_packages'].update({'unreal/SeaplaneVR/Content/'+k:v for k,v in read(BASE/run/'result.json')['packages'].items()})
            N.write(HERE/'surface-config.json',config);N.write(settingsfile,config)
            r['surfaces']=A.surface(N,'PREVIEW',out);s['after']=observe();V.C.equal(normalize(s['after']),s['before'],'Only corresponding SurfaceV9 material paths differ')
            after=N.packages();assert all(after.get(k)==v for k,v in s['packages'].items());added=sorted(set(after)-set(s['packages']));assert len(added)==2 and all(k.startswith('SeaplaneVR/Islands/Island02/Surface_V9/') for k in added)
            s['packages']=after;s['new_packages']=added;zipped(out/'world-preview.json.gz',s['after']);r.update(result='GROUND_SURFACE_V9_APPLIED_UNSAVED',new_packages=added,all822_plants_exact=True)
        elif mode=='SAVE':
            s=getattr(U,STATE,None);assert s and s['pid']==os.getpid() and s.get('after') and N.sha(mapfile)==q['expected_map_sha256'] and N.packages()==s['packages'];V.C.equal(observe(),s['after'],'Owned retention preview exact')
            assert read(settingsfile)==read(HERE/'surface-config.json');assert set(N.module('assign_production_cockpit').dirty_package_names(U))<={N.MAP}
            assert U.get_editor_subsystem(U.LevelEditorSubsystem).save_current_level();N.clean_world();after=N.packages();assert set(after)==set(s['packages']) and all(after[k]==v for k,v in s['packages'].items() if k!=mapkey)
            gc.collect();assert U.EditorLoadingAndSavingUtils.load_map(str(mapfile));N.clean_world();V.C.equal(observe(),s['after'],'Saved/reopened world exact');assert N.packages()==after
            N.write(HERE/'retained-packages.json',after);zipped(HERE/'retained-world.json.gz',observe());N.write(HERE/'retention.json',dict(result='GROUND_SURFACE_V9_SAVED_REOPENED',map_sha256=N.sha(mapfile),previous_map_sha256=q['expected_map_sha256'],qualification_sha256=N.sha(HERE/'qualification.json'),save_run=run_id,all822_plants_exact=True,terrain_water_jetty_home_exact=True,new_packages=s['new_packages']))
            setattr(U,STATE,None);r.update(result='GROUND_SURFACE_V9_SAVED_REOPENED',map_sha256=N.sha(mapfile),all822_plants_exact=True)
        else:
            N.clean_world();retained=read(HERE/'retention.json');assert N.sha(mapfile)==retained['map_sha256'] and N.packages()==read(HERE/'retained-packages.json');V.C.equal(observe(),json.loads(gzip.decompress((HERE/'retained-world.json.gz').read_bytes())),'Reopened retained world exact')
            r['layers']=N.module('new_island_lagoon_native').surfaces(N,'AUDIT',out);N.clean_world();assert N.packages()==read(HERE/'retained-packages.json');r.update(result='GROUND_SURFACE_V9_AUDIT_PASS',map_sha256=N.sha(mapfile))
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:r.update(error=traceback.format_exc());N.write(out/'result.json',r);raise
