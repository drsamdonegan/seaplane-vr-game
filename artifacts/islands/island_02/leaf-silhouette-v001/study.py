"""Save/reopen the complete working scene and verify versioned leaf materials."""
from pathlib import Path
import json,gzip,re,os
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(x):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(x)))
def main(N,s,mode,observe):
 U=N.U;V=N.module('make_navigation_scene');W=N.module('new_island_water_native');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);content=N.ROOT/'unreal/SeaplaneVR/Content'
 destination='/Game/SeaplaneVR/Islands/Island02/LeafSilhouette_V1Trial/L_Island02LeafSilhouette01';file=content/(destination[6:]+'.umap')
 if mode=='SAVE_COMPILED':
  manifests={name:read(H/name) for name in ('coverage-prepared.json','edge-prepared.json')};allowed={row['candidate'].split('.')[0] for proof in manifests.values() for row in proof.values()};dirty=[p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()];assert set(dirty)<=allowed,dirty
  receipts=[]
  for name,proof in manifests.items():
   for src,row in proof.items():
    mat=U.load_asset(row['candidate']);sig,graph=W.graph_proof(N,mat);assert sig==row['signature'];V.C.equal(graph,row['graph'],'Recompile leaves original saved graph exact');assert U.EditorAssetLibrary.save_loaded_asset(mat,False);new_sha=N.sha(content/(row['candidate'].split('.')[0][6:]+'.uasset'));receipts.append(dict(path=row['candidate'],previous_sha256=row['sha256'],sha256=new_sha));row['sha256']=new_sha
   N.write(H/name,proof)
  assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages();report=dict(result='LEAF_RECOMPILED_ASSETS_SAVED',packages=receipts,dirty_before=dirty);N.write(H/'recompile-save.json',report);return dict(result=report['result'],packages=len(receipts))
 if mode=='VERIFY_ASSETS':
  rows=[]
  for name in ('coverage-prepared.json','edge-prepared.json'):
   for src,row in read(H/name).items():
    mat=U.load_asset(row['candidate']);assert mat;assetfile=content/(row['candidate'].split('.')[0][6:]+'.uasset');assert N.sha(assetfile)==row['sha256'];sig,graph=W.graph_proof(N,mat);assert sig==row['signature'];V.C.equal(graph,row['graph'],'Saved material graph exact');assert mat.get_editor_property('use_alpha_to_coverage')
    errors=row['compile_errors'];assert not errors,errors
    rows.append(dict(path=row['candidate'],sha256=row['sha256'],signature=sig,compile_errors=errors))
  assert len(rows)==20;assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
  report=dict(result='LEAF_MATERIALS_VERIFIED',pid=os.getpid(),packages=rows);N.write(H/('asset-verification-'+str(os.getpid())+'.json'),report);return dict(result=report['result'],pid=os.getpid(),packages=20)
 if mode=='SAVE_STUDY':
  assert s.get('selected')=='CoverageEdge02';assert not U.EditorAssetLibrary.does_asset_exist(destination);old=s['active_map'];expected=json.loads(json.dumps(s['after']).replace(old,destination).replace('.'+old.split('/')[-1],'.'+destination.split('/')[-1]));assert U.EditorLoadingAndSavingUtils.save_map(ed.get_editor_world(),destination);assert U.EditorLoadingAndSavingUtils.load_map(destination);actual=observe();V.C.equal(norm(actual),norm(expected),'Saved complete leaf working scene exact')
  (H/'study-world.json.gz').write_bytes(gzip.compress(json.dumps(actual).encode(),mtime=0));report=dict(result='LEAF_WORKING_MAP_SAVED_REOPENED',map=destination,map_sha256=N.sha(file),world_sha256=N.sha(H/'study-world.json.gz'),actors=len(actual['actors']),leaf_bindings_changed=39,plants=1337,production_promoted=False,whole_goal_accepted=False);N.write(H/'study-manifest.json',report)
 elif mode=='VERIFY_STUDY':
  saved=read(H/'study-manifest.json');assert N.sha(file)==saved['map_sha256'];assert N.sha(H/'study-world.json.gz')==saved['world_sha256'];assert U.EditorLoadingAndSavingUtils.load_map(destination);actual=observe();V.C.equal(norm(actual),norm(json.loads(gzip.decompress((H/'study-world.json.gz').read_bytes()))),'Fresh full working scene exact');report=dict(result='LEAF_WORKING_MAP_FRESH_VERIFIED',pid=os.getpid(),map=destination,map_sha256=N.sha(file),actors=len(actual['actors']),whole_goal_accepted=False);N.write(H/'study-fresh.json',report)
 else:raise ValueError(mode)
 assert len(actual['actors'])==607;assert not U.EditorLoadingAndSavingUtils.get_dirty_map_packages() and not U.EditorLoadingAndSavingUtils.get_dirty_content_packages();s.update(active_map=destination,after=actual);return report
