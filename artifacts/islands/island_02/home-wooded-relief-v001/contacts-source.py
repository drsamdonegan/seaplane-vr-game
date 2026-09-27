"""Blender MCP: derive independent collision probes from saved source terrain."""
from pathlib import Path
import bpy,os,json,numpy as np,gzip
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def main():
 assert os.getpid()==read(H/'blender-owner.json')['pid'] and not bpy.data.is_dirty
 d=np.load(H/'geometry02.npz');v=d['vertices'].copy();v[:,1]*=-1;tree=BVHTree.FromPolygons(v.tolist(),d['triangles'].tolist(),all_triangles=True);rows=[]
 def sample(p,kind,identity):
  hit=tree.ray_cast(Vector((p[0]/100,p[1]/100,150)),Vector((0,0,-1)),160)[0];assert hit is not None
  rows.append(dict(kind=kind,identity=identity,expected_cm=[float(p[0]),float(p[1]),hit.z*100]))
 plan=read(H/'dressing-final.json');inputs=read(H/'root-inputs.json');cache={};rects=read(H.with_name('home-root-natural-v001')/'config.json')['ground_uv_rects']
 for mesh,row in inputs['meshes'].items():
  data=json.loads(gzip.decompress((H/row['file']).read_bytes()));points=[]
  for lod in data['lods']:
   for section in lod['sections']:
    q=np.array(section['vertices']);f=np.array(section['triangles']).reshape(-1,3);uv=np.array(section['uvs']);uq=uv[f].mean(1);mask=np.zeros(len(f),bool)
    for x0,y0,x1,y1 in rects:mask|=(uq[:,0]>=x0)&(uq[:,0]<=x1)&(uq[:,1]>=y0)&(uq[:,1]<=y1)
    mask&=q[f,2].max(1)<45;chosen=f[mask];points.extend([q[np.unique(chosen)],q[chosen].mean(1),q[chosen[:,[0,1]]].mean(1),q[chosen[:,[1,2]]].mean(1),q[chosen[:,[2,0]]].mean(1)])
  cache[mesh]=np.unique(np.round(np.concatenate(points),5),axis=0)
 roots=[]
 for row in plan['rows']:
  p=np.array(row['new_transform']);q=p[3:7];mat=np.array(Quaternion((q[3],*q[:3])).to_matrix())@np.diag(p[7:]);local=cache[row['mesh']].copy();t=np.clip((local[:,2]-3)/62,0,1);w=1-t*t*(3-2*t)
  if row['custom_after']:
   width,depth=row['custom_after'];local[:,:2]*=1+width*w[:,None];local[:,2]-=depth*w
  world=local@mat.T+p[:3];ground=np.array([tree.ray_cast(Vector((a[0]/100,a[1]/100,150)),Vector((0,0,-1)),160)[0].z*100 for a in world]);clearance=world[:,2]-ground;assert clearance.max()<=-2.99
  identity=row['component']+'#'+str(row['index']);sample(p,'root_origin',identity)
  worst=int(np.argmax(clearance));sample(world[worst],'highest_soil_skirt',identity);rows[-1]['soil_point_cm']=world[worst].tolist();rows[-1]['source_clearance_cm']=float(clearance[worst]);roots.append(dict(identity=identity,samples=len(local),maximum_clearance_cm=float(clearance.max())))
 changed=np.load(H/'proposal02.npz')['changed'];ids=np.flatnonzero(changed)[::83]
 for i in ids:sample(v[i]*100,'terrain_grid',str(i))
 for row in plan['static_rocks']:sample(row['new_transform'],'rock_foundation',row['actor'])
 result=dict(result='SAVED_SOURCE_CONTACTS_PREPARED',rows=rows,roots=roots,root_count=len(roots),all_root_chart_samples=sum(x['samples'] for x in roots));(H/'contact-rays.json').write_text(json.dumps(result,indent=2));return dict(result=result['result'],rays=len(rows),roots=len(roots),ground_chart_samples=result['all_root_chart_samples'])
