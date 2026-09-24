"""Review and persist the UV-only rock bindings, including real physics traces."""
from pathlib import Path
import copy,gzip,json,os,re
import unreal as U
from importlib.util import spec_from_file_location,module_from_spec
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'gates/mcp/lighting-sector-scene-fresh-close-1'
DEST='/Game/SeaplaneVR/Environment/ShoreRockLightmaps_V1'
OLD='/Game/SeaplaneVR/Environment/ShoreRocks_V1'
def module(name,file):
    s=spec_from_file_location(name,ROOT/'scripts/game'/file);m=module_from_spec(s);s.loader.exec_module(m);return m
def main(mode,run_id):
    W=module('_rock_scene_world','water_discontinuity.py');A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
    S.require(mode in ['BASE_TRACES','PREVIEW','CHECK','SAVE','AUDIT','CLOSE'],'Bounded rock scene operation')
    S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id),'Safe receipt name');out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Keep prior evidence');out.mkdir(parents=True)
    profile=S.read(ROOT/'scripts/game/shore_rock_lightmaps.json');base=ROOT/profile.get('native_baseline',str(BASE.relative_to(ROOT)));world_file=base/'world-after.json.gz'
    before=json.loads(gzip.decompress(world_file.read_bytes())) if world_file.exists() else S.read(base/'world-after.json')
    pins=S.read(base/'packages.json') if (base/'packages.json').exists() else S.read(base/'result.json')['packages'];names=list(profile['assets']);paths=[DEST+'/'+n for n in names]
    saved=mode in ['AUDIT','CLOSE'];expected=S.read(ROOT/'gates/mcp/shore-rock-lm-scene-save-1/result.json')['packages'] if saved else pins
    S.require(A.packages()==expected,'Pinned current saved packages');S.require(set(O.dirty_package_names(U))<=set(paths)|{S.MAP},'Only owned mesh/map dirt')
    level=U.get_editor_subsystem(U.LevelEditorSubsystem);S.require(not level.is_in_play_in_editor(),'Editor only');level.editor_set_game_view(True)
    targets=[]
    for ap,row in before['actors'].items():
        for cp,c in row['components'].items():
            if c.get('mesh') in [OLD+'/'+n+'.'+n for n in names]:
                a=U.find_object(None,ap);component=U.find_object(None,cp);S.require(component and a.get_editor_property('root_component')==component,'Inspected root mesh component')
                targets.append((a,component,c['mesh'].split('.')[-1]))
    S.require(len(targets)==39,'All original shore rocks')
    for name in names:S.require(sum(n==name for a,c,n in targets)==profile['assets'][name]['instances'],'Exact instance inventory')
    for a,c,n in targets:S.require(not c.get_editor_property('override_light_map_res') and c.get_editor_property('lightmap_type')==U.LightmapType.DEFAULT,'Inspected per-mesh surface lightmap policy')
    def verify(candidate):
        observed=O.observe(U,N);normal=copy.deepcopy(observed)
        for a,c,n in targets:
            S.require(c.static_mesh.get_path_name()==(DEST if candidate else OLD)+'/'+n+'.'+n,'Exact current rock binding')
            normal['actors'][a.get_path_name()]['components'][c.get_path_name()]['mesh']=OLD+'/'+n+'.'+n
        S.compare_world(normal,before,N.C);return observed
    def traces():
        plan=S.read(ROOT/'gates/shore-rock-lightmaps/collision-rays.json');rows=[]
        for a,c,n in targets:
            transform=a.get_actor_transform();hits=0;tests=[]
            for complex_trace in [False,True]:
                for ray in plan[n]:
                    value=c.line_trace_component(transform.transform_location(U.Vector(*ray[0])),transform.transform_location(U.Vector(*ray[1])),complex_trace,False,False)
                    if value is None:tests.append(None)
                    else:
                        p,normal,bone,hit=value;tests.append([p.x,p.y,p.z,normal.x,normal.y,normal.z,str(bone)]);hits+=1
            S.require(hits>=2,'Positive collision controls for '+a.get_actor_label());rows.append(dict(actor=a.get_path_name(),tests=tests,hits=hits))
        return rows
    if mode in ['BASE_TRACES','PREVIEW']:verify(False)
    if mode=='PREVIEW':
        proof=S.read(ROOT/profile.get('native_verification','gates/shore-rock-lightmaps/native-v1/integration.json'));S.require(proof['status']=='PASS' and len(proof['lods'])==8,'All native LODs verified')
        for a,c,n in targets:a.modify();c.modify();S.require(c.set_static_mesh(U.load_asset(DEST+'/'+n)),'Bind exact verified derivative')
    observed=verify(mode!='BASE_TRACES');F.world_file(out/'world-after.json.gz',observed)
    if saved:
        prior=S.read(ROOT/'gates/mcp/shore-rock-lm-guard-import-1/result.json')['imported'];C=module('_rock_scene_facts','cliff_lightmap_native.py');sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);facts={}
        for name,path in zip(names,paths):
            mesh=U.load_asset(path);actual=C.facts(mesh);N.C.equal(actual,{k:prior[name][k] for k in actual},'Fresh persisted mesh settings and topology')
            N.C.equal([mesh.get_num_vertices(i) for i in range(4)],prior[name]['render_vertices'],'Fresh rendered vertex counts');N.C.equal(list(sub.get_lod_screen_sizes(mesh)),prior[name]['screens'],'Fresh LOD screen sizes');facts[name]=actual
        F.write(out/'mesh-facts.json',facts)
    if mode in ['BASE_TRACES','PREVIEW','CHECK','AUDIT']:
        current_traces=traces();F.write(out/'traces.json',current_traces)
        if mode!='BASE_TRACES':
            baseline=S.read(ROOT/'gates/mcp/shore-rock-lm-base-traces-2/traces.json')
            S.require(len(current_traces)==len(baseline),'All fixed-ray actors retained');position_error=0.;normal_error=0.
            prior_by_actor={row['actor']:row for row in baseline};S.require(len(prior_by_actor)==len(baseline),'Unique baseline actors')
            S.require({row['actor'] for row in current_traces}==set(prior_by_actor),'Same fixed-ray actors')
            for actual in current_traces:
                old=prior_by_actor[actual['actor']]
                S.require(actual['actor']==old['actor'] and len(actual['tests'])==len(old['tests']) and actual['hits']==old['hits'],'Identical fixed-ray inventory and hit counts')
                for hit,prior in zip(actual['tests'],old['tests']):
                    S.require((hit is None)==(prior is None),'Identical simple/complex hit masks')
                    if hit is None:continue
                    S.require(hit[6]==prior[6],'Same hit bone')
                    position_error=max(position_error,max(abs(hit[i]-prior[i]) for i in range(3)))
                    normal_error=max(normal_error,max(abs(hit[i]-prior[i]) for i in range(3,6)))
            # Physics cooks may reorder identical triangles. Permit 0.1mm query
            # roundoff while the separate native geometry comparison stays exact.
            S.require(position_error<=.01 and normal_error<=1e-5,'Physics surface preservation')
            F.write(out/'trace-comparison.json',dict(status='PASS',rays=4212,hit_masks_exact=True,max_position_error_cm=position_error,max_normal_component_error=normal_error,position_tolerance_cm=.01,normal_tolerance=1e-5))
    if mode=='CHECK':U.SystemLibrary.execute_console_command(N.world(U),'DumpUnbuiltLightInteractions')
    if mode=='SAVE':
        S.require(S.read(ROOT/'gates/mcp/shore-rock-lm-scene-check-1/result.json')['result']=='SHORE_ROCK_SCENE_CHECK_PASS','Verified production traces')
        S.require(S.read(ROOT/'gates/shore-rock-lightmaps/scene-review.json')['status']=='ACCEPT_LIGHTING_PREPARATION','Actual held-view review and allocation decision')
        for path in paths:S.require(U.EditorAssetLibrary.save_asset(path,False),'Explicit mesh save')
        S.require(level.save_current_level(),'Explicit map save')
    current=A.packages()
    if mode=='SAVE':
        additions={'SeaplaneVR/Environment/ShoreRockLightmaps_V1/'+n+'.uasset' for n in names}
        S.require(set(current)-set(pins)==additions and set(pins)<=set(current),'Exactly two added packages')
        S.require(all(current[k]==v for k,v in pins.items() if k!=A.MAPFILE),'Unrelated saved packages unchanged')
    else:S.require(current==expected,'Only SAVE changes saved packages')
    if saved or mode=='SAVE':S.require(not O.dirty_package_names(U),'Clean saved state')
    result=dict(result='SHORE_ROCK_SCENE_'+mode+'_PASS',pid=os.getpid(),actors=len(observed['actors']),packages=current,dirty=O.dirty_package_names(U),bake_attempted=False)
    F.write(out/'result.json',result)
    if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    return json.dumps({k:v for k,v in result.items() if k!='packages'})
