"""Bounded, read-only lightmap UV and surface-area extraction from affected meshes."""
from pathlib import Path
import importlib.util,json,gzip,math,os
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
def main(run_id,batch):
 spec=importlib.util.spec_from_file_location('_lm_uv_shared',ROOT/'scripts/game/water_discontinuity.py');W=importlib.util.module_from_spec(spec);spec.loader.exec_module(W);A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
 out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Fresh evidence required');out.mkdir(parents=True);base=ROOT/'gates/mcp/rock-normal-fresh-close-1';pins=S.read(base/'result.json')['packages'];before=O.observe(U,N)
 S.compare_world(before,json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes())),N.C);S.require(A.packages()==pins and not O.dirty_package_names(U),'Clean current baseline required')
 affected=S.read(ROOT/'gates/lighting-readiness/affected.json');paths=sorted({r['mesh'] for r in affected});S.require(0<=batch<6 and len(paths)==41,'Expected41mesh inventory');rows=[]
 inventory=S.read(ROOT/'gates/mcp/lighting-readiness-1/result.json')
 for path in paths[batch*7:(batch+1)*7]:
  mesh=U.load_asset(path);d=mesh.get_static_mesh_description(0);S.require(d,'Source mesh description required');channel=inventory['meshes'][path]['light_map_coordinate_index'];triangles=[]
  for index in range(d.get_triangle_count()):
   tid=U.TriangleID(id_value=index);S.require(d.is_triangle_valid(tid),'Dense triangles required');p=[];uv=[]
   for c in d.get_triangle_vertex_instances(tid):
    v=d.get_vertex_position(d.get_vertex_instance_vertex(c));q=d.get_vertex_instance_uv(c,channel);p.append([v.x*.01,v.y*.01,v.z*.01]);uv.extend([q.x,q.y])
   x=[p[1][k]-p[0][k] for k in range(3)];y=[p[2][k]-p[0][k] for k in range(3)];cross=[x[1]*y[2]-x[2]*y[1],x[2]*y[0]-x[0]*y[2],x[0]*y[1]-x[1]*y[0]];area=.5*math.sqrt(sum(z*z for z in cross));triangles.append([area]+uv)
  scales=[]
  for actor in before['actors'].values():
   for c in actor['components'].values():
    if c.get('mesh')==path:scales.append(c['world_transform'][-3:])
  file=out/(mesh.get_name()+'.json.gz');F.world_file(file,dict(mesh=path,lightmap_channel=channel,scales=scales,triangles=triangles));rows.append(dict(mesh=path,triangles=len(triangles),file=file.name,sha256=S.sha(file)))
 S.compare_world(O.observe(U,N),before,N.C);S.require(A.packages()==pins and not O.dirty_package_names(U),'Extraction changed scene');F.write(out/'result.json',dict(result='LIGHTMAP_UV_READ_PASS',pid=os.getpid(),batch=batch,meshes=rows));return json.dumps(dict(result='LIGHTMAP_UV_READ_PASS',meshes=len(rows),triangles=sum(x['triangles'] for x in rows)))
