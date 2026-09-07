"""Serial Unreal MCP preparation of six unassigned pine assets, with explicit receipts."""
from pathlib import Path
import gzip
import importlib.util
import json
import os
import re
import traceback
import unreal as U

ROOT = Path(__file__).resolve().parents[2]
MATERIAL_MODES = {'MATERIAL_BARK':'Bark','MATERIAL_DEAD':'Dead','MATERIAL_LEAVES':'Leaves','MATERIAL_TRUNK':'Trunk'}
MUTATIONS = {'IMPORT_MASK','IMPORT_MESH',*MATERIAL_MODES}
MODES = {'PREFLIGHT','STATUS','AUDIT','READBACK0','READBACK1','READBACK2','READBACK3',*MUTATIONS}


def module(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT/'scripts/game'/file)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


S = module('_pine_prepare_shared','environment_shore_rocks.py')
A = module('_pine_prepare_assets','pine_material_assets.py')


def helper_hashes():
    return {name:S.sha(ROOT/'scripts/game'/name) for name in
            ['pine_material_preparation.py','pine_material_assets.py','build_pine_parity_materials.py']}


def main(mode, run_id):
    S.require(mode in MODES and re.fullmatch('[A-Za-z0-9_-]{1,70}',run_id), 'Fixed preparation mode and fresh run ID required')
    out = ROOT/'gates/mcp'/run_id
    S.require(not out.exists(), 'Preserve prior native receipt')
    out.mkdir(parents=True)
    result = {'result':'FAIL','mode':mode,'pid':os.getpid(),'mutation_started':False,
              'AAA_accepted':False,'production_rollout':False}
    try:
        profile = S.read(ROOT/'scripts/game/pine_material_parity.json')
        S.require(profile['phase']=='PREPARE_UNASSIGNED_NATIVE_MATERIALS'
                  and profile['native_production_rollout_authorized_by_this_profile'] is False, 'Preparation scope differs')
        source = ROOT/profile['source_directory']
        manifest = S.read(source/'manifest.json')
        S.require(all(S.sha(source/name)==value for name,value in manifest['files'].items()), 'Prepared source hashes changed')
        result['source_manifest_sha256'] = S.sha(source/'manifest.json')
        result['helper_sha256'] = helper_hashes()
        N = module('_pine_prepare_world','make_navigation_scene.py')
        O = module('_pine_prepare_observer','assign_production_cockpit.py')
        C = module('_pine_prepare_contract','navigation_scene_contract.py')
        world = N.world(U)
        S.require(world.get_outermost().get_path_name()==S.MAP
                  and not U.get_editor_subsystem(U.LevelEditorSubsystem).is_in_play_in_editor(), 'Production editor without PIE required')
        before = O.observe(U,N)
        baseline = json.loads(gzip.decompress((ROOT/'gates/mcp/ef3-transition-fresh-restored-1/world-after.json.gz').read_bytes()))
        S.compare_world(before,baseline,C)
        with gzip.open(out/'world-before.json.gz','wt',encoding='utf-8') as stream:
            json.dump(before,stream)
        result['actors'] = len(before['actors'])
        result['dirty_before'] = O.dirty_package_names(U)
        allowed = A.allowed_packages(profile)
        S.require(set(result['dirty_before']) <= (allowed if mode=='STATUS' else set()), 'Inspect unrelated or unfinished dirty packages')
        result['selection'] = [a.get_path_name() for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_selected_level_actors()]
        result['assets_before'] = list(U.EditorAssetLibrary.list_assets(profile['destination'],True,False))
        S.require({path.split('.')[0] for path in result['assets_before']} <= allowed, 'Unexpected candidate assets; inspect before editing')
        if mode in MUTATIONS:
            S.require(profile.get('native_asset_preparation_enabled') is True, 'Native preparation remains disabled pending preflight')
            preflight_id = profile.get('native_preflight_run_id','')
            S.require(re.fullmatch('[A-Za-z0-9_-]{1,70}',preflight_id), 'Recorded native preflight required')
            receipt = S.read(ROOT/'gates/mcp'/preflight_id/'result.json')
            S.require(receipt['result']=='PINE_NATIVE_PREFLIGHT_PASS'
                      and receipt['helper_sha256']==result['helper_sha256']
                      and receipt['source_manifest_sha256']==result['source_manifest_sha256'], 'Preflight does not cover the current source/helpers')
        if mode=='PREFLIGHT':
            result['preflight'] = A.preflight()
        elif mode=='IMPORT_MASK':
            result['mutation_started'] = True
            result['mask'] = A.import_mask(profile,manifest,world)
        elif mode in MATERIAL_MODES:
            result['mask'] = A.mask_facts(profile)
            builder = module('_pine_prepare_material_builder','build_pine_parity_materials.py')
            result['mutation_started'] = True
            role = MATERIAL_MODES[mode]
            result['compiled'] = builder.build(profile,manifest,A.mask_path(profile),role)
            result['material'] = A.material_facts(profile,role)
        elif mode=='IMPORT_MESH':
            result['mutation_started'] = True
            result['import'] = A.import_mesh(profile,manifest)
            result['mesh'] = A.mesh_facts(profile,manifest)
        elif mode.startswith('READBACK'):
            result['readback'] = A.export_readback(profile,manifest,int(mode[-1]),out)
            result['readback']['sha256'] = S.sha(Path(result['readback']['path']))
        elif mode=='AUDIT':
            S.require({p.split('.')[0] for p in result['assets_before']}==allowed, 'Six complete candidate packages required')
            result['mask'] = A.mask_facts(profile)
            result['materials'] = {role:A.material_facts(profile,role) for role in A.ROLES.values()}
            result['mesh'] = A.mesh_facts(profile,manifest)
            result['referencers'] = {}
            for package in sorted(allowed):
                references = list(U.EditorAssetLibrary.find_package_referencers_for_asset(package,True))
                S.require(set(references)<=allowed, 'Candidate has an external saved referencer: '+package)
                result['referencers'][package] = references
        elif mode=='STATUS':
            result['candidate_classes'] = {}
            for path in result['assets_before']:
                asset = U.load_asset(path)
                result['candidate_classes'][path] = asset.get_class().get_path_name() if asset else None
        after = O.observe(U,N)
        S.compare_world(after,before,C)
        with gzip.open(out/'world-after.json.gz','wt',encoding='utf-8') as stream:
            json.dump(after,stream)
        result['dirty_after'] = O.dirty_package_names(U)
        S.require(set(result['dirty_after']) <= (set(result['dirty_before']) if mode=='STATUS' else set()),
                  'Explicit asset saves did not leave clean packages')
        result['assets_after'] = list(U.EditorAssetLibrary.list_assets(profile['destination'],True,False))
        S.require({path.split('.')[0] for path in result['assets_after']}<=allowed, 'Unexpected imported package')
        result['result'] = 'PINE_NATIVE_'+mode+'_PASS'
    except Exception as error:
        result.update(error=str(error),traceback=traceback.format_exc())
        try:
            result['dirty_on_failure'] = O.dirty_package_names(U)
            result['assets_on_failure'] = list(U.EditorAssetLibrary.list_assets(profile['destination'],True,False))
        except Exception as observation_error:
            result['failure_observation_error'] = str(observation_error)
    (out/'result.json').write_text(json.dumps(result,indent=2,default=str),encoding='utf-8')
    S.require(result['result']!='FAIL',result.get('error','Pine preparation failed'))
    return json.dumps({'result':result['result'],'receipt':str(out/'result.json'),'pid':result['pid'],
                       'actors':result['actors'],'assets':len(result['assets_after']),
                       'mutation_started':result['mutation_started'],'production_rollout':False})
