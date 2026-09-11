"""Serial native inspection for the user-requested clear lagoon shallows."""
from pathlib import Path
import gzip,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
def module(name,file):
    spec=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
B=module('_shallow_binding_shared','cliff_material_finish.py');A,S,N,O,F=B.A,B.S,B.N,B.O,B.F
P=module('_shallow_graph_reader','probe_production_water.py')
PROFILE=ROOT/'scripts/game/shallow_water_native.json'

def main(mode,run_id):
    if mode.startswith('MOTION_'):return module('_shallow_motion','cliff_material_motion.py').main(mode[7:],run_id,PROFILE)
    if mode in ['COST_BEACH','COST_CLOSE']:
        p=S.read(PROFILE);baseline=json.loads(gzip.decompress((ROOT/p['baseline']/'world-after.json.gz').read_bytes()))
        out=Path(p['native_evidence_storage_root'])/run_id;S.require(not out.exists(),'Fresh cost evidence');out.mkdir(parents=True)
        return module('_shallow_cost','cliff_material_cost.py').main(mode.split('_')[1].lower(),run_id,p,baseline,out)
    if mode!='INSPECT':return edit(mode,run_id)
    S.require(mode=='INSPECT' and re.fullmatch('[a-z0-9-]{1,75}',run_id),'Read-only shallow-water inspection')
    p=S.read(PROFILE);out=Path(p['native_evidence_storage_root'])/run_id;S.require(not out.exists(),'Fresh inspection evidence');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False)
    try:
        baseline=ROOT/p['baseline'];expected=json.loads(gzip.decompress((baseline/'world-after.json.gz').read_bytes()));pins=S.read(baseline/'result.json')['packages']
        level=U.get_editor_subsystem(U.LevelEditorSubsystem);S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production map without PIE')
        before=O.observe(U,N);S.compare_world(before,expected,N.C);S.require(not O.dirty_package_names(U) and A.packages()==pins,'Exact clean saved baseline');F.world_file(out/'world-before.json.gz',before)
        errors=[];graphs={};textures={};tracked=set();materials={};surfaces=[]
        P.NODE_PROPERTIES.update(MaterialExpressionDepthFade=('fade_distance_default','opacity_default'),MaterialExpressionCustom=('description','code'),MaterialExpressionDepthBiasBlend=('bias_scale','bias'))
        P.PROPERTIES+=('bComputeFogPerPixel','bUseTranslucencyVertexFog','bApplyCloudFogging','refraction_depth_bias');P.OUTPUTS+=('MP_EMISSIVE_COLOR',)
        for ap,a in before['actors'].items():
            for cp,c in a.get('components',{}).items():
                if not c.get('observable_render_eligible'):continue
                if cp==p['component'] or any(w in str(c.get('mesh','')) for w in ['LagoonFloor','OuterShelf','NAV_Beach','DeepSeabed','WaterBacking','NAV_Dock']):
                    centre,extent,_=U.SystemLibrary.get_component_bounds(U.load_object(None,cp))
                    surfaces.append(dict(actor=ap,component=cp,mesh=c.get('mesh'),materials=c.get('materials'),transform=c.get('world_transform'),bounds=dict(centre_cm=P.encode(centre),extent_cm=P.encode(extent))))
                    for path in c.get('materials',[]):
                        if path not in materials:materials[path]=P.material(U,U.load_asset(path),errors,tracked,graphs,textures)
        sea=U.load_object(None,p['component']);S.require(sea and sea.get_num_materials()==1 and sea.get_material(0).get_path_name()==p['input_material'],'Exact current water slot')
        ap=sea.get_owner().get_path_name();row=before['actors'][ap]['components'][p['component']]
        p['targets']=[dict(actor=ap,component=p['component'],materials=row['materials'],overrides=row['override_materials'],candidate='MI_ShallowWater')]
        world=N.world(U);mpc=U.load_asset('/Game/SeaplaneVR/Water/MPC_Water');values={}
        for kind in ['scalar','vector']:
            getter=getattr(U.MaterialLibrary,'get_'+kind+'_parameter_value')
            for param in mpc.get_editor_property(kind+'_parameters'):
                name=param.get_editor_property('parameter_name');values[str(name)]=P.encode(getter(world,mpc,name))
        providers=[s.get_active_provider_object() for s in U.ObjectIterator(U.WaterSurfaceSubsystem) if s.get_outer()==world]
        r.update(surfaces=surfaces,materials=materials,graphs=graphs,textures=textures,observation_errors=errors,water_mpc=values,providers=[dict(path=v.get_path_name(),class_name=v.get_class().get_path_name(),sea_level_cm=v.get_editor_property('sea_level_cm')) for v in providers if isinstance(v,U.FlatWaterProvider)])
        S.require(not errors,'Complete exposed material inspection: '+str(errors));S.compare_world(O.observe(U,N),before,N.C);S.require(A.packages()==pins and not O.dirty_package_names(U),'Inspection preserves saved state');level.editor_set_game_view(True)
        F.world_file(out/'world-after.json.gz',before);r.update(result='SHALLOW_WATER_INSPECT_PASS',actors=len(before['actors']),packages=pins);p.update(stage='INSPECTED',inspection=str(out));F.write(PROFILE,p)
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Shallow inspection failed'));return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid']))

def edit(mode,run_id):
    S.require(mode in ['BUILD','PREVIEW','RESTORE','SAVE','AUDIT','CLOSE','SEABED_SURVEY','REFINE_FOAM'] and re.fullmatch('[a-z0-9-]{1,75}',run_id),'Fixed shallow material operation')
    p=S.read(PROFILE);out=Path(p['native_evidence_storage_root'])/run_id;S.require(not out.exists(),'Fresh evidence');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False)
    try:
        baseline=ROOT/p['baseline'];expected=json.loads(gzip.decompress((baseline/'world-after.json.gz').read_bytes()));pins=S.read(baseline/'result.json')['packages']
        packages=A.packages();S.require(all(packages.get(k)==v for k,v in p.get('saved_packages',pins).items()),'Saved scene content preserved')
        S.require(all(k.startswith(p['destination'][len('/Game/'):]+ '/') for k in set(packages)-set(pins)),'Only declared water assets')
        level=U.get_editor_subsystem(U.LevelEditorSubsystem);S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production map without PIE')
        S.require(set(O.dirty_package_names(U))<=({S.MAP} if p['stage']=='PREVIEW' else set()),'Only declared water preview dirty')
        F.world_file(out/'world-before.json.gz',B.verify(p,expected))
        if mode=='SEABED_SURVEY':
            inspection=S.read(Path(p['inspection'])/'result.json');surfaces=[]
            for row in inspection['surfaces']:
                if not any(name in row['mesh'] for name in ['NAV_Beach','LagoonFloor','OuterShelf','DeepSeabed']):continue
                c=U.load_object(None,row['component']);mesh=c.static_mesh;transform=c.get_world_transform();sections=[]
                S.require(mesh.get_path_name()==row['mesh'],'Previously inspected substrate')
                for index in range(mesh.get_num_sections(0)):
                    vertices,indices,normals,uv,tangents=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,index)
                    world_vertices=[transform.transform_location(v) for v in vertices]
                    sections.append(dict(vertices_cm=[[v.x,v.y,v.z] for v in world_vertices],indices=list(indices)))
                surfaces.append(dict(component=row['component'],mesh=row['mesh'],sections=sections))
            F.world_file(out/'seabed.json.gz',surfaces)
            rocks=[]
            for path,a in O.observe(U,N)['actors'].items():
                for cp,c in a.get('components',{}).items():
                    if c.get('observable_render_eligible') and any(name in str(c.get('mesh','')) for name in ['SM_ShoreLedge','SM_ShoreBoulder']):
                        obj=U.load_object(None,cp);rocks.append(dict(component=cp,mesh=c['mesh'],materials=c['materials'],bounds=A.I.common.mesh_bounds(obj.static_mesh),lod_triangles=[obj.static_mesh.get_num_triangles(i) for i in range(obj.static_mesh.get_num_lods())]))
            r.update(surfaces=len(surfaces),existing_rocks=rocks)
        elif mode=='REFINE_FOAM':
            S.require(p['stage']=='PREVIEW' and not p.get('foam_refined'),'One inspected foam refinement');r['material']=module('_clear_water_refine','build_shallow_water_material.py').refine_foam(p,S);p['foam_refined']=True;p['reviews']=p.get('reviews',0)+1
        elif mode=='BUILD':
            S.require(p['stage']=='INSPECTED' and p.get('targets'),'Inspected current water')
            r['material']=module('_clear_water_build','build_shallow_water_material.py').main(p,S,F);p['stage']='BUILT'
        elif mode=='PREVIEW':
            S.require(p['stage']=='BUILT','Compiled candidate required');c=U.load_object(None,p['component']);c.modify();c.set_material(0,U.load_asset(p['destination']+'/MI_ShallowWater'));p.update(stage='PREVIEW',reviews=p.get('reviews',0)+1);level.editor_set_game_view(True)
        elif mode=='RESTORE':
            S.require(p['stage']=='PREVIEW','Existing preview');c=U.load_object(None,p['component']);c.modify();c.set_editor_property('override_materials',[U.load_asset(x) if x else None for x in p['targets'][0]['overrides']]);p['stage']='RESTORED';S.require(level.save_current_level(),'Restore original water binding');p['saved_packages']=A.packages()
        elif mode=='SAVE':
            S.require(p['stage']=='PREVIEW' and p.get('visual_improved') and p.get('cost_verified'),'Reviewed visual and cost evidence');S.require(level.save_current_level(),'Save selected water');p.update(stage='SAVED',saved_packages=A.packages(),save_pid=os.getpid())
        elif mode=='AUDIT':
            S.require(p['stage']=='SAVED' and p['save_pid']!=os.getpid(),'Fresh saved session');level.editor_set_game_view(True);U.SystemLibrary.execute_console_command(N.world(U),'DumpUnbuiltLightInteractions')
        elif mode=='CLOSE':S.require(not O.dirty_package_names(U),'Clean close only')
        F.world_file(out/'world-after.json.gz',B.verify(p,expected));F.write(PROFILE,p);r.update(result='SHALLOW_WATER_'+mode+'_PASS',packages=A.packages(),dirty=O.dirty_package_names(U),actors=len(expected['actors']),stage=p['stage'])
        if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Shallow material operation failed'));return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid']))
