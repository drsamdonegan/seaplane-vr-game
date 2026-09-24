"""Versioned terrain distance-detail trial, through serial Unreal MCP."""
from pathlib import Path
import json,gzip,re,os,runpy,traceback,copy
H=Path(__file__).parent;P=H.with_name('shallow-colour-v001');KEY='_island02_terrain_distance1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(v):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(v)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None);M=runpy.run_path(str(H/'mesh-tools.py'))
 assert os.getpid() in {read(p)['pid'] for p in (N.ROOT/'gates/mcp').glob('aaa135-terrain-distance-native-*/editor-process.json')}
 if mode in ('STATUS','CANCEL','MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode in ('CANCEL','MOTION_CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world();V.C.equal(observe(),s['after'],'Only declared terrain mesh preview');saved=read(P/'production-manifest.json')
  for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==saved[key]
 def select(name):
  assert name in ('Candidate','Original');candidate=name=='Candidate'
  if candidate:assert read(H/'lod0-proof.json')['result']=='TERRAIN_DISTANCE_RENDER_LOD0_EXACT'
  c=U.find_object(None,s['component']);mesh=U.load_asset(M['DEST'] if candidate else s['original'])
  if c.static_mesh!=mesh:assert c.set_static_mesh(mesh)
  s['after']=copy.deepcopy(s['before']);ak=next(k for k,a in s['after']['actors'].items() if s['component'] in a['components']);s['after']['actors'][ak]['components'][s['component']]['mesh']=c.static_mesh.get_path_name();s['selected']=name;verify()
 if mode in ('INSPECT_PARTIAL','FINGERPRINT_PARTIAL','QUALIFY_SAVE'):
  assert s and s['selected']=='Original';N.clean_world(False);V.C.equal(observe(),s['before'],'Production unchanged after generation failure')
  dirty=[p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()];assert set(dirty)<={M['DEST']},dirty
  original=U.load_asset(s['original']);candidate=U.load_asset(M['DEST']);assert candidate
  if mode=='QUALIFY_SAVE':
   assert read(H/'lod0-proof.json')['result']=='TERRAIN_DISTANCE_RENDER_LOD0_EXACT';before=M['facts'](N,original);after=M['facts'](N,candidate);seen=read(H/'partial-inspection.json');assert after==seen['candidate'] and before==seen['original'];assert (H/'DECISIONS.md').exists()
   for key in ('collision','collision_lod','body_flags','materials','material_slots','nanite_enabled'):assert before[key]==after[key],key
   for key in ('triangles','build','sections','uv_channels'):assert before[key][0]==after[key][0],key
   assert all(a<=b for a,b in zip(after['bounds']['min_cm'],before['bounds']['min_cm'])) and all(a>=b for a,b in zip(after['bounds']['max_cm'],before['bounds']['max_cm']))
   import math,gc,hashlib,array
   render_uvs=[]
   for lod in (1,2):
    for section in range(candidate.get_num_sections(lod)):
     values=U.ProceduralMeshLibrary.get_section_from_static_mesh(candidate,lod,section);uvs=values[3];assert len(uvs)==len(values[0])>0;payload=array.array('f',(x for uv in uvs for x in (uv.x,uv.y)));assert all(math.isfinite(x) for x in payload);assert max(payload)>min(payload)
     render_uvs.append(dict(lod=lod,section=section,vertices=len(uvs),triangles=len(values[1])//3,uv_sha256=hashlib.sha256(payload.tobytes()).hexdigest(),range=[min(payload),max(payload)]));del values,uvs,payload;gc.collect()
   assert U.EditorAssetLibrary.save_loaded_asset(candidate,False);package=N.ROOT/'unreal/SeaplaneVR/Content'/(M['DEST'][6:]+'.uasset');r.update(result='TERRAIN_DISTANCE_QUALIFIED_SAVED_UNASSIGNED',original=before,candidate=after,render_uvs=render_uvs,config=read(H/'lod-config.json'),packages={package.relative_to(N.ROOT).as_posix():N.sha(package)},lod0_fingerprint_exact=True,aggregate_bounds_identical=False,bounds_decision='DECISIONS.md',production_accepted=False);N.write(H/'generated.json',r);verify()
  elif mode=='FINGERPRINT_PARTIAL':
   proof=M['fingerprint'](N,candidate,out);N.write(H/'fingerprint_candidate.json',proof);V.C.equal(proof,read(H/'fingerprint_base.json'),'Original render LOD0 positions/indices/UV0/normals/tangents/colors exact');N.write(H/'lod0-proof.json',dict(result='TERRAIN_DISTANCE_RENDER_LOD0_EXACT',arrays=['positions','indices','normals','uv0','tangents','vertex_colors'],collision_lod=0,whole_goal_accepted=False));r.update(result='PARTIAL_LOD0_EXACT',still_unsaved=True)
  else:r.update(result='PARTIAL_GENERATED_ASSET_INSPECTED',original=M['facts'](N,original),candidate=M['facts'](N,candidate),dirty_packages=dirty);N.write(H/'partial-inspection.json',r)
  N.write(out/'result.json',r);return json.dumps(r)
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(actual,norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Current625world exact');saved=read(P/'production-manifest.json')
   for name,digest in saved['packages'].items():assert N.sha(N.ROOT/name)==digest
   row=read(H.with_name('aerial-cost-v001')/'terrain-lods.json')[0];c=U.find_object(None,row['component']);assert c.static_mesh.get_path_name()==row['mesh'];s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),component=row['component'],original=row['mesh'],selected='Original');setattr(U,KEY,s);r.update(result='TERRAIN_DISTANCE_CURRENT_INSPECTED',actors=len(actual['actors']),terrain=M['facts'](N,c.static_mesh));N.write(H/'inspection.json',r)
  else:
   assert s;verify();original=U.load_asset(s['original'])
   if mode=='GENERATE':r.update(M['generate'](N,H,original,out))
   elif mode=='VERIFY_SAVED':
    generated=read(H/'generated.json')
    for name,digest in generated['packages'].items():assert N.sha(N.ROOT/name)==digest
    candidate=U.load_asset(M['DEST']);V.C.equal(M['facts'](N,candidate),generated['candidate'],'Saved candidate LODs/materials/collision/bounds exact');V.C.equal(M['facts'](N,original),generated['original'],'Original asset facts exact');r.update(result='TERRAIN_DISTANCE_SAVED_ASSET_VERIFIED',package_hashes=generated['packages'],candidate_bound=False);N.write(H/('asset-verification-'+str(os.getpid())+'.json'),r)
   elif mode in ('FINGERPRINT_BASE','FINGERPRINT_CANDIDATE'):
    target=original if mode.endswith('BASE') else U.load_asset(M['DEST']);assert target
    proof=M['fingerprint'](N,target,out);N.write(H/(mode.lower()+'.json'),proof);r.update(result='TERRAIN_DISTANCE_LOD0_FINGERPRINTED',mesh=target.get_path_name(),sections=len(proof['sections']))
    if mode.endswith('CANDIDATE'):
     V.C.equal(proof,read(H/'fingerprint_base.json'),'Original render LOD0 positions/indices/UV0/normals/tangents/colors exact');N.write(H/'lod0-proof.json',dict(result='TERRAIN_DISTANCE_RENDER_LOD0_EXACT',arrays=['positions','indices','normals','uv0','tangents','vertex_colors'],collision_lod=0,whole_goal_accepted=False))
   elif mode.startswith('SELECT_'):
    assert mode in ('SELECT_CANDIDATE','SELECT_ORIGINAL');select('Candidate' if mode=='SELECT_CANDIDATE' else 'Original');r.update(result='TERRAIN_DISTANCE_PREVIEW_SELECTED',selected=s['selected'])
   elif mode=='TIMING':return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select)
   elif mode=='MOTION_START_DISTANCE':
    s['motion_kind']='distance';return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();cfg=read(H.with_name('massing-v035')/'runtime-config.json');cfg['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(cfg,out,name));r['selected']=s['selected']
   elif mode=='CLOSE':
    assert s['selected']=='Original';ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='TERRAIN_DISTANCE_UNCHANGED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
