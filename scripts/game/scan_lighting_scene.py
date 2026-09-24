"""Integrate verified scan lighting derivatives with unchanged native collision."""
from pathlib import Path
import copy,gzip,importlib.util,json,os,re
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'gates/mcp/flat-lm-fresh-audit-1'
SOURCE=ROOT/'artifacts/environment/scanned-lighting-v1'
DEST='/Game/SeaplaneVR/Environment/ScannedLighting_V1'
OLD='/Game/SeaplaneVR/Environment/LagoonReshape_V1'
NAMES=['SM_ScannedLagoon_0'+str(i) for i in [1,2,3]]
def module(name,file):
    s=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def main(mode,run_id):
    W=module('_scan_scene_world','water_discontinuity.py');A,S,N,O,F=W.A,W.S,W.N,W.O,W.F;C=module('_scan_scene_facts','cliff_lightmap_native.py')
    S.require(mode in ['VIEW','BASE_TRACES','COST_BEACH','COST_AERIAL','PREVIEW','CHECK','SAVE','AUDIT','CLOSE'],'Bounded scan scene operation');S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id),'Safe run')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve receipts');out.mkdir(parents=True)
    before=json.loads(gzip.decompress((BASE/'world-after.json.gz').read_bytes()));pins=S.read(BASE/'result.json')['packages'];paths=[DEST+'/SM_LM_Scan_0'+str(i) for i in [1,2,3]]
    saved=mode in ['AUDIT','CLOSE'];expected=S.read(ROOT/'gates/mcp/scan-lm-scene-save-1/result.json')['packages'] if saved else pins
    S.require(A.packages()==expected,'Exact saved baseline');S.require(set(O.dirty_package_names(U))<=set(paths)|{S.MAP},'Only scan/map dirt')
    level=U.get_editor_subsystem(U.LevelEditorSubsystem);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);S.require(not level.is_in_play_in_editor(),'Editor only');targets=[]
    for name,path in zip(NAMES,paths):
        matches=[(ap,cp) for ap,a in before['actors'].items() for cp,c in a['components'].items() if c.get('mesh')==OLD+'/'+name+'.'+name];S.require(len(matches)==1,'Exactly one original instance');ap,cp=matches[0];actor=U.find_object(None,ap);component=U.find_object(None,cp)
        S.require(actor and component and actor.get_editor_property('root_component')==component,'Inspected root component');S.require(component.get_collision_enabled()==U.CollisionEnabled.QUERY_AND_PHYSICS,'Preserve query and physics');targets.append((actor,component,name,path))
    def observe(candidate):
        world=O.observe(U,N);normal=copy.deepcopy(world)
        for a,c,name,path in targets:
            desired=path+'.'+path.split('/')[-1] if candidate else OLD+'/'+name+'.'+name;S.require(c.static_mesh.get_path_name()==desired,'Exact current binding');normal['actors'][a.get_path_name()]['components'][c.get_path_name()]['mesh']=OLD+'/'+name+'.'+name
        S.compare_world(normal,before,N.C);return world
    bound=mode in ['CHECK','SAVE','AUDIT','CLOSE'];observe(bound)
    def traces():
        rays=S.read(ROOT/'gates/lightmap-allocation/scan-collision-rays.json');records=[]
        for a,c,name,path in targets:
            t=a.get_actor_transform();tests=[]
            for complex_trace in [False,True]:
                for start,end in rays[name]:
                    hit=c.line_trace_component(t.transform_location(U.Vector(*start)),t.transform_location(U.Vector(*end)),complex_trace,False,False)
                    if hit is None:tests.append(None)
                    else:
                        p,n,bone,data=hit;tests.append([p.x,p.y,p.z,n.x,n.y,n.z,str(bone)])
            S.require(sum(h is not None for h in tests)>=256,'Positive collision controls');records.append(dict(actor=a.get_path_name(),tests=tests))
        return records
    r=dict(mode=mode,pid=os.getpid(),bake_attempted=False)
    if mode in ['VIEW','AUDIT']:level.editor_set_game_view(True);S.require(level.editor_get_game_view(),'Actual Game View')
    if mode!='VIEW' and mode!='BASE_TRACES':
        proof=S.read(SOURCE/'native-verification.json');S.require(proof['status']=='PASS' and len(proof['lods'])==12,'All12 native LODs verified')
        for i,(a,c,name,path) in enumerate(targets):
            S.require(S.read(ROOT/f'gates/mcp/scan-lm-colors-{i}/result.json')['result']==f'SCAN_LIGHTING_COLORS_{i}_PASS','All native colour overlays verified')
            original=U.load_asset(OLD+'/'+name);mesh=U.load_asset(path);facts=C.facts(mesh);prior=S.read(ROOT/f'gates/mcp/scan-lm-import-{i}/result.json')['imported'];N.C.equal(facts,prior,'Exact verified asset metadata')
            S.require(list(sub.get_lod_screen_sizes(mesh))==list(sub.get_lod_screen_sizes(original)),'Original LOD transitions');S.require(not c.get_editor_property('override_light_map_res') and c.get_editor_property('lightmap_type')==U.LightmapType.DEFAULT,'Declared surface allocation')
        r['meshes']={path:C.facts(U.load_asset(path)) for path in paths}
    if mode.startswith('COST_'):
        return module('_scan_cost','lighting_sectors_cost.py').start(run_id,out,r,N.world(U),level,targets[0][0],[U.load_asset(p) for p in paths],before,pins,mode[5:].lower(),882418,[t[0] for t in targets],candidate_description='scan lighting derivatives preserving all four runtime LODs',scanned_collision=True)
    if mode=='PREVIEW':
        S.require(S.read(ROOT/'gates/lightmap-allocation/scan-cost-review.json')['status']=='ACCEPT_BOUNDED_GEOMETRY_COST','Measured cost review');S.require(S.read(ROOT/'gates/lightmap-allocation/scan-allocation-review.json')['status']=='ACCEPT_BOUNDED_PREBAKE_ALLOCATION','Explicit allocation review')
        for a,c,name,path in targets:a.modify();c.modify();S.require(c.set_static_mesh(U.load_asset(path)),'Bind exact verified derivative')
        bound=True;level.editor_set_game_view(True)
    if mode in ['BASE_TRACES','PREVIEW','CHECK','AUDIT']:
        current=traces();F.write(out/'traces.json',current)
        if mode!='BASE_TRACES':
            previous=S.read(ROOT/'gates/mcp/scan-lm-base-traces-1/traces.json');position_error=0.;normal_error=0.;count=0
            for old,new in zip(previous,current):
                S.require(old['actor']==new['actor'] and len(old['tests'])==len(new['tests']),'Same collision ray inventory')
                for p,q in zip(old['tests'],new['tests']):
                    count+=1;S.require((p is None)==(q is None),'Exact simple/complex hit masks')
                    if p is not None:
                        S.require(p[6]==q[6],'Same hit bone');position_error=max(position_error,max(abs(p[j]-q[j]) for j in range(3)));normal_error=max(normal_error,max(abs(p[j]-q[j]) for j in range(3,6)))
            S.require(count==3108 and position_error<=.01 and normal_error<=1e-5,'Native collision surface preserved');F.write(out/'trace-comparison.json',dict(status='PASS',rays=count,max_position_error_cm=position_error,max_normal_error=normal_error,hit_masks_exact=True))
    if mode=='SAVE':
        S.require(S.read(ROOT/'gates/lightmap-allocation/scan-scene-review.json')['status']=='ACCEPT_PREPARATION_ONLY','Actual matching views reviewed');S.require(S.read(ROOT/'gates/mcp/scan-lm-scene-check-1/result.json')['result']=='SCAN_SCENE_CHECK_PASS','Native collision check')
        for path in paths:S.require(U.EditorAssetLibrary.save_loaded_asset(U.load_asset(path),False),'Explicit mesh save')
        S.require(level.save_current_level(),'Explicit map save')
    world=observe(bound);F.world_file(out/'world-after.json.gz',world);current=A.packages()
    if mode=='SAVE':
        S.require(set(current)-set(pins)=={p.removeprefix('/Game/')+'.uasset' for p in paths} and set(pins)<=set(current),'Exactly three added assets');S.require(all(current[k]==v for k,v in pins.items() if k!=A.MAPFILE),'Preserve unrelated packages')
    else:S.require(current==expected,'Only explicit save changes packages')
    if saved or mode=='SAVE':S.require(not O.dirty_package_names(U),'Clean saved scene')
    r.update(result='SCAN_SCENE_'+mode+'_PASS',actors=len(world['actors']),packages=current,dirty=O.dirty_package_names(U));F.write(out/'result.json',r)
    if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    return json.dumps({k:r[k] for k in ['result','pid','actors','dirty']})
