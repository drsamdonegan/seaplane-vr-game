"""Serial Unreal MCP inspection of the current water and opaque depth contributors."""
from pathlib import Path
import copy,gzip,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
def module(name,file):
    spec=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
A=module('_water_current_shared','aircraft_fittings_native.py');S,N,O,F=A.S,A.N,A.O,A.F
P=module('_water_graph_reader','probe_production_water.py')
BASELINE=ROOT/'gates/mcp/aircraft-fittings-fresh-audit-1'
LABELS=['GEN_Sea','GEN_DeepOcean','NavRuntime_SM_NAV_LagoonFloor','NavRuntime_SM_NAV_OuterShelf','NavRuntime_SM_NAV_Beach']

def main(mode,run_id):
    if mode.startswith('MATCH_'):return module('_shore_material_continuity','shore_material_continuity.py').main(mode[6:],run_id)
    if mode!='INSPECT':return control(mode,run_id)
    S.require(mode=='INSPECT' and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Read-only fixed inspection required')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve prior evidence');out.mkdir(parents=True);r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False,helper_sha256=S.sha(Path(__file__)))
    try:
        level=U.get_editor_subsystem(U.LevelEditorSubsystem);S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production NoPIE editor required')
        before=O.observe(U,N);F.world_file(out/'world-before.json.gz',before);S.require(not O.dirty_package_names(U),'Clean current scene required');S.compare_world(before,json.loads(gzip.decompress((BASELINE/'world-after.json.gz').read_bytes())),N.C)
        packages=A.packages();S.require(packages==S.read(BASELINE/'result.json')['packages'],'Current saved baseline differs');F.write(out/'packages.json',packages)
        errors=[];P.NODE_PROPERTIES.update(MaterialExpressionDepthFade=('fade_distance_default','opacity_default'),MaterialExpressionDepthBiasBlend=('bias_scale','bias'),MaterialExpressionCameraDepthFade=('fade_length','fade_offset'))
        P.PROPERTIES+=('bComputeFogPerPixel','bUseTranslucencyVertexFog','bApplyCloudFogging','refraction_depth_bias');P.OUTPUTS+=('MP_EMISSIVE_COLOR',)
        actors=N.actors(U)[0];targets={a.get_actor_label():a for a in actors.values() if a.get_actor_label() in LABELS};S.require(set(targets)==set(LABELS),'Inspect missing surface contributor')
        rows={};meshes={};materials={};graphs={};textures={};tracked=set()
        for label,a in targets.items():
            cs=a.get_components_by_class(U.StaticMeshComponent);S.require(len(cs)==1,'Single surface component required');c=cs[0];mesh=c.static_mesh;meshes[label]=mesh
            rows[label]=dict(actor=a.get_path_name(),component=c.get_path_name(),mesh=mesh.get_path_name(),world_transform=P.transform(c),mesh_bounds=A.I.common.mesh_bounds(mesh),flags=P.properties(c,('visible','hidden_in_game','render_in_main_pass','render_in_depth_pass','render_custom_depth','cast_shadow','translucency_sort_priority','translucency_sort_distance_offset'),errors,c.get_path_name()),materials=[c.get_material(i).get_path_name() for i in range(c.get_num_materials())])
            for i in range(c.get_num_materials()):
                mat=c.get_material(i)
                if mat.get_path_name() not in materials:materials[mat.get_path_name()]=P.material(U,mat,errors,tracked,graphs,textures)
        depth_only=[]
        for a in actors.values():
            for c in a.get_components_by_class(U.StaticMeshComponent):
                if c.get_editor_property('visible') and not c.get_editor_property('hidden_in_game') and not c.get_editor_property('render_in_main_pass'):
                    depth_only.append(dict(actor=a.get_path_name(),component=c.get_path_name(),render_in_depth_pass=c.get_editor_property('render_in_depth_pass')))
        r.update(surfaces=rows,meshes=A.dump_meshes(meshes,out),materials=materials,graphs=graphs,textures=textures,observation_errors=errors,depth_only_visible_components=depth_only,cvars=P.cvars(U,errors),original_game_view=bool(level.editor_get_game_view()))
        after=O.observe(U,N);S.compare_world(after,before,N.C);S.require(A.packages()==packages and not O.dirty_package_names(U),'Inspection changed saved state');F.world_file(out/'world-after.json.gz',after)
        r.update(result='WATER_DISCONTINUITY_INSPECTED',actors=len(after['actors']),dirty_after=O.dirty_package_names(U),inspection_only=True)
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Water inspection failed'));return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid']))

def control(mode,run_id):
    S.require(mode in ['VIEW','HIDE_WATER','RESTORE','FINISH'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Fixed diagnostic mode required')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve evidence');out.mkdir(parents=True);r=dict(result='FAIL',mode=mode,pid=os.getpid(),helper_sha256=S.sha(Path(__file__)),saved=False)
    try:
        profile=ROOT/'scripts/game/water_discontinuity.json';p=S.read(profile);inspection=ROOT/p['inspection'];original=S.read(inspection/'result.json');base=json.loads(gzip.decompress((inspection/'world-before.json.gz').read_bytes()))
        S.require(original['pid']==os.getpid(),'Same inspected editor required');level=U.get_editor_subsystem(U.LevelEditorSubsystem);S.require(not level.is_in_play_in_editor() and N.world(U).get_outermost().get_path_name()==S.MAP,'Production NoPIE required')
        row=original['surfaces']['GEN_Sea'];actor=N.actors(U)[0][row['actor']];c=actor.get_components_by_class(U.StaticMeshComponent)[0]
        def verify():
            expected=copy.deepcopy(base)
            if p['stage']=='WATER_HIDDEN':expected['actors'][row['actor']]['components'][row['component']].update(visible=False,observable_render_eligible=False)
            observed=O.observe(U,N);S.compare_world(observed,expected,N.C);S.require(A.packages()==S.read(inspection/'packages.json') and not O.dirty_package_names(U),'Diagnostic changed saved data');return observed
        F.world_file(out/'world-before.json.gz',verify())
        if mode=='VIEW':
            S.require(p['stage']=='INSPECTED','Initial view requires original surface');level.editor_set_game_view(True)
        elif mode=='HIDE_WATER':
            S.require(p['stage']=='INSPECTED','Single initial hidden-water control required');c.set_visibility(False,False);p['stage']='WATER_HIDDEN'
        elif mode=='RESTORE':
            S.require(p['stage']=='WATER_HIDDEN','Existing control required');c.set_visibility(True,False);p['stage']='RESTORED'
        elif mode=='FINISH':
            S.require(p['stage']=='RESTORED','Restore water before finish');level.editor_set_game_view(original['original_game_view'])
        F.write(profile,p);F.world_file(out/'world-after.json.gz',verify());r.update(result='WATER_DISCONTINUITY_'+mode+'_PASS',stage=p['stage'],dirty_after=O.dirty_package_names(U))
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Water control failed'));return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid']))
