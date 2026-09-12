"""Inspect the angular submerged shelf against the saved water3 world."""
from pathlib import Path
import copy,gzip,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
def module(name,file):
    spec=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
B=module('_shelf_shared','cliff_material_finish.py');A,S,N,O,F=B.A,B.S,B.N,B.O,B.F
P=module('_shelf_graph','probe_production_water.py')
PROFILE=ROOT/'scripts/game/shallow_shelf.json'
def main(mode,run_id,profile_path=None):
    if mode=='UPPERRIDGE_INSPECT':return module('_upper_ridge_inspect','inspect_upper_ridge.py').main(B,run_id)
    if mode.startswith('RIDGEMATERIAL_'):return B.main(mode[14:],run_id,ROOT/'scripts/game/upper_ridge_finish.json')
    if mode.startswith('DEPTHWATER_'):return B.main(mode[11:],run_id,ROOT/'scripts/game/lagoon_depth_water.json')
    if mode=='DEPTH_BOUNDARY_INSPECT':return module('_lagoon_depth_boundary','inspect_lagoon_depth_boundary.py').main(B,run_id)
    if mode=='WAVELETS_RECOVER_BUILD':return module('_wavelets_recovery','build_water_wavelets_finish.py').recover(B,run_id,ROOT/'scripts/game/water_wavelets_finish.json')
    if mode=='CLIFF_OWNERSHIP':return module('_cliff_ownership','inspect_cliff_render_ownership.py').main(B,run_id)
    if mode.startswith('CLIFFCOST_'):return B.main(mode[10:],run_id,ROOT/'scripts/game/cliff_material_cost_finish.json')
    if mode.startswith('WAVELETS_'):return B.main(mode[9:],run_id,ROOT/'scripts/game/water_wavelets_finish.json')
    if mode.startswith('SCATTER_'):return B.main(mode[8:],run_id,ROOT/'scripts/game/water_scatter_finish.json')
    if mode.startswith('SHADOW_'):return module('_contact_shadow','water_contact_shadow.py').main(mode[7:],run_id)
    if mode.startswith('PATCHES_'):return B.main(mode[8:],run_id,ROOT/'scripts/game/water_surface_finish.json')
    if mode.startswith('OPTICS_'):return B.main(mode[7:],run_id,ROOT/'scripts/game/shallow_optics_finish.json')
    if mode.startswith('FROTH_'):return B.main(mode[6:],run_id,ROOT/'scripts/game/shallow_froth_finish.json')
    if mode.startswith('FILTER_'):return B.main(mode[7:],run_id,ROOT/'scripts/game/water_shadow_filter.json')
    if mode.startswith('FOAM_'):return B.main(mode[5:],run_id,ROOT/'scripts/game/shallow_foam.json')
    if mode.startswith('CAUSTICS_'):return module('_shallow_caustics','shallow_caustics_native.py').main(mode[9:],run_id)
    if mode.startswith('DRESSING_'):return module('_shallow_dressing','shallow_dressing_native.py').main(mode[9:],run_id)
    if mode.startswith('CONTACT_'):return main(mode[8:],run_id,ROOT/'scripts/game/shallow_contact.json')
    profile_path=profile_path or PROFILE
    if mode.startswith('SURFACE_'):return B.main(mode[8:],run_id,ROOT/'scripts/game/water_contact_finish.json')
    if mode.startswith('SEDIMENT_'):return B.main(mode[9:],run_id,ROOT/'scripts/game/submerged_sediment.json')
    if mode.startswith('GEOMETRY_'):return module('_submerged_shelf_geometry','submerged_shelf_geometry.py').main(mode[9:],run_id)
    if mode.startswith('ROCK_'):return B.main(mode[5:],run_id,ROOT/'scripts/game/submerged_limestone.json')
    if mode.startswith('BENTHOS_'):return B.main(mode[8:],run_id,ROOT/'scripts/game/submerged_benthos_finish.json')
    if mode.startswith('RIPPLE_'):return B.main(mode[7:],run_id,ROOT/'scripts/game/water_ripple_finish.json')
    if mode.startswith('BED_'):return B.main(mode[4:],run_id,ROOT/'scripts/game/shallow_bed_finish.json')
    if mode.startswith('HIGHLIGHT_'):return B.main(mode[10:],run_id,ROOT/'scripts/game/water_highlight_finish.json')
    if mode.startswith('GROUND_'):return B.main(mode[7:],run_id,ROOT/'scripts/game/submerged_ground_spec.json')
    S.require(mode in ['INSPECT','HIDE_WATER','RESTORE','REFRACTION_OFF','RESTORE_REFRACTION','CLOSE'] and re.fullmatch('[a-z0-9-]{1,75}',run_id),'Fixed shelf inspection')
    p=S.read(profile_path);out=Path(p['native_evidence_storage_root'])/run_id;S.require(not out.exists(),'Fresh evidence');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False)
    try:
        base=json.loads(gzip.decompress((ROOT/p['baseline']/'world-after.json.gz').read_bytes()));pins=S.read(ROOT/p['baseline']/'result.json')['packages']
        level=U.get_editor_subsystem(U.LevelEditorSubsystem);S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production map without PIE')
        c=U.load_object(None,p['water']);ap=c.get_owner().get_path_name()
        def verify():
            expected=copy.deepcopy(base)
            if p['stage']=='WATER_HIDDEN':expected['actors'][ap]['components'][p['water']].update(visible=False,observable_render_eligible=False)
            now=O.observe(U,N);S.compare_world(now,expected,N.C);S.require(A.packages()==pins and not O.dirty_package_names(U),'Saved content unchanged');return now
        before=verify();F.world_file(out/'world-before.json.gz',before)
        if mode=='INSPECT':
            errors=[];graphs={};textures={};tracked=set();materials={};surfaces=[]
            for a in before['actors'].values():
                for cp,row in a.get('components',{}).items():
                    if row.get('observable_render_eligible') and any(w in str(row.get('mesh','')) for w in ['NAV_Beach','LagoonFloor','OuterShelf','DeepSeabed']):
                        surfaces.append(dict(component=cp,mesh=row['mesh'],materials=row['materials'],transform=row['world_transform']))
                        for path in row['materials']:
                            if path not in materials:materials[path]=P.material(U,U.load_asset(path),errors,tracked,graphs,textures)
            water_material=P.material(U,c.get_material(0),errors,tracked,graphs,textures)
            r.update(surfaces=surfaces,materials=materials,water_material=water_material,graphs=graphs,textures=textures,errors=errors);S.require(not errors,'Complete graph inspection');p['stage']='INSPECTED';p['inspection_pid']=os.getpid();level.editor_set_game_view(True)
        elif mode=='HIDE_WATER':
            S.require(p['stage']=='INSPECTED' and p['inspection_pid']==os.getpid(),'Same inspected session');c.set_visibility(False,False);p['stage']='WATER_HIDDEN'
        elif mode=='RESTORE':
            S.require(p['stage']=='WATER_HIDDEN','Existing water control');c.set_visibility(True,False);p['stage']='RESTORED'
        elif mode=='REFRACTION_OFF':
            S.require(p['stage']=='RESTORED','Restore hidden-water control first');p['refraction_original']=U.SystemLibrary.get_console_variable_string_value('r.RefractionQuality');S.require(p['refraction_original'] not in ['', '0'],'Existing enabled refraction')
            U.SystemLibrary.execute_console_command(N.world(U),'r.RefractionQuality 0');S.require(U.SystemLibrary.get_console_variable_int_value('r.RefractionQuality')==0,'Native refraction disabled');p['stage']='REFRACTION_DISABLED'
        elif mode=='RESTORE_REFRACTION':
            S.require(p['stage']=='REFRACTION_DISABLED','Existing refraction control');U.SystemLibrary.execute_console_command(N.world(U),'r.RefractionQuality '+p['refraction_original']);S.require(U.SystemLibrary.get_console_variable_string_value('r.RefractionQuality')==p['refraction_original'],'Restore exact refraction CVar');p['stage']='RESTORED'
        elif mode=='CLOSE':S.require(p['stage'] not in ['WATER_HIDDEN','REFRACTION_DISABLED'],'Restore water and refraction first')
        F.world_file(out/'world-after.json.gz',verify());F.write(profile_path,p);r.update(result='SHALLOW_SHELF_'+mode+'_PASS',packages=pins,stage=p['stage'])
        if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Shelf inspection failed'));return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid']))
