"""Versioned distance LODs with exact near render data and collision preservation."""
from pathlib import Path
import runpy,json,math,gc,hashlib,array
H=Path(__file__).parent
SOURCE='/Game/SeaplaneVR/Islands/Island02/ShoreGrade_V1Trial/SM_Island02_ShoreGrade01'
DEST='/Game/SeaplaneVR/Islands/Island02/ShoreDistance_V1Trial/SM_Island02_ShoreGrade01'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def run(N,mode,out):
 U=N.U;V=N.module('make_navigation_scene');M=runpy.run_path(str(H/'mesh-tools.py'));sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);source=U.load_asset(SOURCE);assert source
 if mode=='GENERATE_LODS':
  assert not U.EditorAssetLibrary.does_asset_exist(DEST);cfg=read(H/'lod-config.json');before=M['facts'](N,source);assert before['triangles']==[3045530]
  mesh=U.EditorAssetLibrary.duplicate_asset(SOURCE,DEST);assert mesh;N.write(out/'generation-progress.json',dict(result='DUPLICATED_UNASSIGNED',mesh=DEST))
  options=U.StaticMeshReductionOptions();settings=U.Array(U.StaticMeshReductionSettings)
  for fraction in cfg['triangle_fractions']:
   item=U.StaticMeshReductionSettings();item.percent_triangles=fraction;settings.append(item)
  options.reduction_settings=settings;options.auto_compute_lod_screen_size=False;N.write(out/'generation-progress.json',dict(result='GENERATING_LODS',config=cfg))
  assert sub.set_lods(mesh,options)==3;assert sub.set_lod_screen_sizes(mesh,cfg['screen_sizes']);after=M['facts'](N,mesh)
  for key in ('collision','collision_lod','body_flags','materials','material_slots','nanite_enabled'):assert before[key]==after[key],key
  for key in ('triangles','build','sections','uv_channels'):assert before[key][0]==after[key][0],key
  assert all(a<=b for a,b in zip(after['bounds']['min_cm'],before['bounds']['min_cm'])) and all(a>=b for a,b in zip(after['bounds']['max_cm'],before['bounds']['max_cm']))
  assert after['triangles'][0]>after['triangles'][1]>after['triangles'][2]>0
  r=dict(result='SHORE_DISTANCE_GENERATED_PENDING_FINGERPRINT',original=before,candidate=after,config=cfg,bounds_scope='Aggregate bounds include reduced LODs; original bounds enclosed. Exact LOD0 must independently pass before save.',saved=False);N.write(H/'lod-generated.json',r);return r
 if mode in ('FINGERPRINT_BASE','FINGERPRINT_CANDIDATE'):
  mesh=source if mode.endswith('BASE') else U.load_asset(DEST);assert mesh;proof=M['fingerprint'](N,mesh,out);N.write(H/(mode.lower()+'.json'),proof)
  if mode.endswith('CANDIDATE'):
   V.C.equal(proof,read(H/'fingerprint_base.json'),'All LOD0 render positions/indices/normal/UV0/tangent/colors exact');N.write(H/'lod0-proof.json',dict(result='SHORE_DISTANCE_LOD0_EXACT',source=SOURCE,candidate=DEST,collision_lod=0,arrays=['positions','indices','normals','uv0','tangents','colors']))
  return dict(result='SHORE_DISTANCE_LOD0_FINGERPRINTED',mesh=mesh.get_path_name(),sections=len(proof['sections']))
 if mode=='SAVE_LODS':
  mesh=U.load_asset(DEST);generated=read(H/'lod-generated.json');assert read(H/'lod0-proof.json')['result']=='SHORE_DISTANCE_LOD0_EXACT';V.C.equal(M['facts'](N,source),generated['original'],'Source facts unchanged');V.C.equal(M['facts'](N,mesh),generated['candidate'],'Generated facts unchanged');uvs=[]
  for lod in (1,2):
   for section in range(mesh.get_num_sections(lod)):
    values=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,section);uv=values[3];assert len(uv)==len(values[0])>0;payload=array.array('f',(v for p in uv for v in (p.x,p.y)));assert all(math.isfinite(x) for x in payload) and max(payload)>min(payload);uvs.append(dict(lod=lod,section=section,triangles=len(values[1])//3,sha256=hashlib.sha256(payload.tobytes()).hexdigest(),range=[min(payload),max(payload)]));del values,uv,payload;gc.collect()
  assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);path=N.ROOT/'unreal/SeaplaneVR/Content'/(DEST[6:]+'.uasset');r={**generated,'result':'SHORE_DISTANCE_SAVED_UNASSIGNED','saved':True,'render_uvs':uvs,'packages':{path.relative_to(N.ROOT).as_posix():N.sha(path)},'lod0_exact':True,'fresh_editor_reopen':False};N.write(H/'lod-saved.json',r);return r
 if mode=='VERIFY_LODS':
  q=read(H/'lod-saved.json');mesh=U.load_asset(DEST);assert U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==read(H/'export-manifest.json')['fbx_sha256']
  for file,digest in q['packages'].items():assert N.sha(N.ROOT/file)==digest
  V.C.equal(M['facts'](N,mesh),q['candidate'],'Saved distance mesh facts exact');return dict(result='SAVED_SHORE_DISTANCE_VERIFIED',mesh=mesh.get_path_name(),triangles=q['candidate']['triangles'])
 raise ValueError(mode)
