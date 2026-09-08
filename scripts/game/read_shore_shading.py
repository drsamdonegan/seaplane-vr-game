"""Read all saved shore-rock LOD render normals, tangents and UVs without mutation."""
from pathlib import Path
import importlib.util,json,gzip,os,re
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
def main(run_id,fix=False,state_only=False,postfix=False):
 spec=importlib.util.spec_from_file_location('_rock_read_shared',ROOT/'scripts/game/water_discontinuity.py');W=importlib.util.module_from_spec(spec);spec.loader.exec_module(W)
 A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
 S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id),'Safe run ID required');out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve evidence');out.mkdir(parents=True)
 baseline_path=ROOT/'gates/mcp/rock-normal-save-1/result.json'
 if not baseline_path.exists():baseline_path=ROOT/'gates/mcp/rock-shading-close-1/result.json'
 baseline=S.read(baseline_path);before=O.observe(U,N);pins=A.packages()
 if state_only:
  r=dict(dirty=O.dirty_package_names(U),changed_packages=[k for k,v in pins.items() if baseline['packages'].get(k)!=v]);F.write(out/'result.json',r);return json.dumps(r)
 expected=json.loads(gzip.decompress((baseline_path.parent/'world-after.json.gz').read_bytes()));S.compare_world(before,expected,N.C)
 allowed={'/Game/SeaplaneVR/Environment/ShoreRocks_V1/'+name for name in ['SM_ShoreLedge_01','SM_ShoreBoulder_01']}|{S.MAP} if postfix else set()
 S.require(pins==baseline['packages'] and set(O.dirty_package_names(U))<=allowed,'Expected saved baseline required')
 rows=[];sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
 for name in ['SM_ShoreLedge_01','SM_ShoreBoulder_01']:
  mesh=U.load_asset('/Game/SeaplaneVR/Environment/ShoreRocks_V1/'+name);S.require(mesh,'Saved mesh required')
  for lod in range(4):
   if fix and lod:
    settings=sub.get_lod_build_settings(mesh,lod)
    S.require(settings.recompute_normals and settings.recompute_tangents and not settings.use_full_precision_u_vs,'Only inspected lower LOD defaults may be corrected')
    settings.recompute_normals=False;settings.recompute_tangents=False;settings.use_full_precision_u_vs=True
    mesh.modify();sub.set_lod_build_settings(mesh,lod,settings)
   v,indices,n,uv,tangents=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,0)
   settings=sub.get_lod_build_settings(mesh,lod)
   rows.append(dict(name=name,lod=lod,indices=list(indices),vertices=[[a.x,a.y,a.z,b.x,b.y,b.z,c.x,c.y,t.tangent_x.x,t.tangent_x.y,t.tangent_x.z,int(t.flip_tangent_y)] for a,b,c,t in zip(v,n,uv,tangents)],settings={k:settings.get_editor_property(k) for k in ['recompute_normals','recompute_tangents','use_mikk_t_space','use_high_precision_tangent_basis','use_full_precision_u_vs']}))
 after=O.observe(U,N);S.compare_world(after,before,N.C)
 allowed={'/Game/SeaplaneVR/Environment/ShoreRocks_V1/'+name for name in ['SM_ShoreLedge_01','SM_ShoreBoulder_01']}|{S.MAP} if fix or postfix else set()
 S.require(A.packages()==pins and set(O.dirty_package_names(U))<=allowed,'Unexpected scene change')
 F.world_file(out/'render.json.gz',dict(lods=rows));F.world_file(out/'world-after.json.gz',after)
 r=dict(result='SHORE_SHADING_FIX_PASS' if fix else 'SHORE_SHADING_READ_PASS',pid=os.getpid(),render_sha256=S.sha(out/'render.json.gz'),packages=pins,dirty=O.dirty_package_names(U),actors=len(after['actors']))
 F.write(out/'result.json',r);return json.dumps(dict(result=r['result'],receipt=str(out/'result.json')))
