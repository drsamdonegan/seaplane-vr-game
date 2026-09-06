"""Read-only measured keel slopes and inward normals; no force or asset change."""
from pathlib import Path
import hashlib,json
import numpy as np
ROOT=Path(__file__).absolute().parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def main():
 out=ROOT/'gates/p3-panel-datum/panel-normal-survey-1';out.mkdir(exist_ok=False)
 source=ROOT/'gates/mcp/p3-panel-datum-audit-1/data-after.json';d=read(source)
 inputs={source.relative_to(ROOT).as_posix():sha(source)};rows=[]
 for index,p in enumerate(d['water_panels']):
  name='Hull' if index<8 else ('FloatL' if index==8 else 'FloatR')
  mesh=ROOT/f'docs/audits/2026-09-07-mass-flight/raw/gates/p3-mass-flight/blender-measure-1/{name}.json'
  m=read(mesh);tri=np.array(m['vertices_body_m'])[np.array(m['triangles'])];inputs[mesh.relative_to(ROOT).as_posix()]=sha(mesh)
  a=tri[:,0];e1=tri[:,1]-a;e2=tri[:,2]-a;det=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0];valid=abs(det)>1e-12
  def bottom(x,y):
   delta=np.array([x,y])-a[:,:2];u=np.zeros(len(tri));v=np.zeros(len(tri))
   u[valid]=(delta[:,0]*e2[:,1]-delta[:,1]*e2[:,0])[valid]/det[valid]
   v[valid]=(e1[:,0]*delta[:,1]-e1[:,1]*delta[:,0])[valid]/det[valid]
   hit=valid&(u>=-1e-7)&(v>=-1e-7)&(u+v<=1+1e-7)
   z=a[:,2]+u*e1[:,2]+v*e2[:,2];minimum=float(min(z[hit]))
   selected=hit&(abs(z-minimum)<1e-6)
   normals=-np.cross(e1[selected],e2[selected]);normal=normals.sum(axis=0);normal/=np.linalg.norm(normal)
   assert normal[2]>0
   return minimum,normal,int(selected.sum())
  x,y,z=p['offset_m'];height,normal,count=bottom(x,y);slopes=[]
  for half_width in (.01,.02,.04):slopes.append((bottom(x+half_width,y)[0]-bottom(x-half_width,y)[0])/(2*half_width))
  n=np.array([-slopes[1],0,1.]);n/=np.linalg.norm(n)
  rows.append(dict(index=index,mesh=name,planing=p['planing'],station_body_m=p['offset_m'],mesh_bottom_m=height,triangle_inward_normal_body=normal.tolist(),intersection_faces=count,longitudinal_slopes_1_2_4_cm=slopes,longitudinal_inward_normal_body=n.tolist(),keel_slope_degrees=float(np.degrees(np.arctan(slopes[1])))))
 result=dict(result='MEASURED_UNAPPLIED',scope='Local full-detail keel slopes from three independent ray spacings and area-weighted intersected face normals. Not averaged wetted pressure centres, dynamic calibration or flight acceptance.',rows=rows,inputs=inputs,script_sha256=sha(Path(__file__)),whole_game_acceptance=False)
 (out/'result.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
 for r in rows:print('panel%d %s slope%.4fdeg normal%s'%(r['index'],r['mesh'],r['keel_slope_degrees'],r['longitudinal_inward_normal_body']))
if __name__=='__main__':main()
