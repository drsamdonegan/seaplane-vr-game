"""Restore authored data on nine legacy plateau LODs without changing their source."""
from pathlib import Path
import copy,gzip,importlib.util,json,os,re
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'gates/mcp/outer-rear-l-lm-scene-fresh-audit-1'
PREFIX='plateau-lod-correction'
NAMES=['SM_NAV_Plateau_L','SM_NAV_Plateau_R','SM_NAV_Plateau_Rear']
PATHS=['/Game/SeaplaneVR/Environment/LagoonReshape_V1/'+n for n in NAMES]


def module(name,file):
    spec=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


def main(mode,run_id):
    W=module('_plateau_world','water_discontinuity.py');A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
    C=module('_plateau_facts','cliff_lightmap_native.py');L=module('_plateau_read','cliff_lightmap_lods_native.py');M=module('_plateau_flat','flat_lighting_native.py')
    S.require(mode in ['INSPECT','APPLY','SAVE'] or re.fullmatch(r'VIEW_[0-3]|READ_[0-8]',mode),'Bounded settings correction')
    S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id),'Safe receipt');out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Keep evidence');out.mkdir(parents=True)
    pins=S.read(BASE/'result.json')['packages'];before=json.loads(gzip.decompress((BASE/'world-after.json.gz').read_bytes()));S.require(A.packages()==pins,'Original saved baseline')
    groups,_=M.inventory();flat_paths={g['path'] for g in groups};S.require(set(O.dirty_package_names(U))<=flat_paths|set(PATHS)|{S.MAP},'Only inspected mesh/view dirt')
    S.compare_world(O.observe(U,N),before,N.C);level=U.get_editor_subsystem(U.LevelEditorSubsystem);S.require(not level.is_in_play_in_editor(),'Editor only');sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    meshes=[U.load_asset(p) for p in PATHS];components=[]
    for mesh in meshes:
        matches=[U.find_object(None,cp) for a in before['actors'].values() for cp,c in a['components'].items() if c.get('mesh')==mesh.get_path_name()]
        S.require(len(matches)==1,'One original plateau renderer');components.append(matches[0])
    facts={n:C.facts(m) for n,m in zip(NAMES,meshes)};r=dict(mode=mode,pid=os.getpid(),before=facts,bake_attempted=False)
    if mode=='INSPECT':
        S.require(not set(O.dirty_package_names(U))&set(PATHS),'Originals clean before correction')
        S.require(all(c.get_editor_property('forced_lod_model')==0 for c in components),'Original automatic LOD policy')
        for f in facts.values():
            S.require(f['lods']==4 and f['uv_channels']==[2]*4,'Original four LODs/two UVs')
            for b in f['build'][1:]:S.require(b==dict(generate_lightmap_u_vs=True,recompute_normals=True,recompute_tangents=True,use_full_precision_u_vs=False),'Exact diagnosed legacy settings')
    else:
        inspected=S.read(ROOT/f'gates/mcp/{PREFIX}-inspect-1/result.json');S.require(inspected['result']=='PLATEAU_LOD_INSPECT_PASS','Inspect before editing')
        if mode.startswith('VIEW_'):
            lod=int(mode[-1]);forced=lod+1 if lod else 0
            for c in components:c.set_forced_lod_model(forced);S.require(c.get_editor_property('forced_lod_model')==forced,'Explicit temporary LOD state')
            level.editor_set_game_view(True);r['forced_lod_model']=forced
            if lod==0:S.require(level.load_level(S.MAP),'Restore saved actor state after view control')
        if mode=='APPLY':
            S.require(all(c.get_editor_property('forced_lod_model')==0 for c in components),'Automatic LOD before asset correction');N.C.equal(facts,inspected['before'],'Original assets unchanged')
            for mesh in meshes:
                for lod in range(1,4):
                    b=sub.get_lod_build_settings(mesh,lod);b.generate_lightmap_u_vs=False;b.recompute_normals=False;b.recompute_tangents=False;b.use_full_precision_u_vs=True;sub.set_lod_build_settings(mesh,lod,b)
        if mode=='APPLY' or mode.startswith('READ_') or mode=='SAVE':
            expected=copy.deepcopy(inspected['before'])
            for f in expected.values():
                for b in f['build'][1:]:b.update(generate_lightmap_u_vs=False,recompute_normals=False,recompute_tangents=False,use_full_precision_u_vs=True)
            N.C.equal({n:C.facts(m) for n,m in zip(NAMES,meshes)},expected,'Only nine authored-data build settings corrected')
        if mode.startswith('READ_'):
            i=int(mode[-1]);mesh=meshes[i//3];lod=1+i%3;r.update(readback=L.read_lod(mesh,lod,out,S,F,2),mesh=mesh.get_path_name(),lod=lod)
            M.write_colors(mesh,lod,NAMES[i//3]+'_LOD'+str(lod),out,S,F)
        if mode=='SAVE':
            S.require(all(c.get_editor_property('forced_lod_model')==0 for c in components),'Restore automatic LODs before save')
            S.require(S.read(ROOT/'gates/lightmap-allocation/plateau-lod-correction-proof.json')['status']=='PASS','All nine corrected native LODs verified')
            S.require(S.read(ROOT/'gates/lightmap-allocation/plateau-lod-correction-review.json')['status']=='ACCEPT_SOURCE_DATA_CORRECTION','Actual forced-LOD comparison reviewed')
            for mesh in meshes:S.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Explicit corrected source asset save')
    S.compare_world(O.observe(U,N),before,N.C);current=A.packages()
    if mode=='SAVE':
        changed={k for k in pins if current.get(k)!=pins[k]};allowed={p.removeprefix('/Game/')+'.uasset' for p in PATHS}
        S.require(set(current)==set(pins) and changed==allowed,'Only three original plateau assets changed; map/aircraft unchanged')
        S.require(set(O.dirty_package_names(U))<=flat_paths,'Only pending flat imports remain dirty')
    else:S.require(current==pins,'No implicit saved changes')
    F.world_file(out/'world-after.json.gz',before);r.update(result='PLATEAU_LOD_'+mode+'_PASS',after={n:C.facts(m) for n,m in zip(NAMES,meshes)},packages=current,dirty=O.dirty_package_names(U));F.write(out/'result.json',r)
    return json.dumps({k:r[k] for k in ['result','pid']})
