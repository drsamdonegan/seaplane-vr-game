"""Read-only vertical intersections of the MCP-measured boundary at existing panel stations."""
from pathlib import Path
import hashlib,json
import numpy as np
ROOT=Path(__file__).absolute().parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 out=ROOT/'gates/p3-hull-hydrostatics/panel-datum-survey-1';out.mkdir(exist_ok=False)
 data_path=ROOT/'gates/mcp/p3-buoyancy-audit-1/data-after.json';data=json.loads(data_path.read_text(encoding='utf-8'))
 rows=[];inputs={data_path.relative_to(ROOT).as_posix():sha(data_path)}
 for i,panel in enumerate(data['water_panels']):
  name='Hull' if i<8 else ('FloatL' if i==8 else 'FloatR')
  source=ROOT/f'docs/audits/2026-09-07-mass-flight/raw/gates/p3-mass-flight/blender-measure-1/{name}.json'
  d=json.loads(source.read_text(encoding='utf-8'));tri=np.array(d['vertices_body_m'])[np.array(d['triangles'])]
  inputs[source.relative_to(ROOT).as_posix()]=sha(source)
  a=tri[:,0];e1=tri[:,1]-a;e2=tri[:,2]-a;xy=np.array(panel['offset_m'][:2]);delta=xy-a[:,:2]
  det=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0];valid=abs(det)>1e-12
  u=np.zeros(len(tri));v=np.zeros(len(tri))
  u[valid]=(delta[:,0]*e2[:,1]-delta[:,1]*e2[:,0])[valid]/det[valid]
  v[valid]=(e1[:,0]*delta[:,1]-e1[:,1]*delta[:,0])[valid]/det[valid]
  hit=valid&(u>=-1e-7)&(v>=-1e-7)&(u+v<=1+1e-7)
  z=(a[:,2]+u*e1[:,2]+v*e2[:,2])[hit];assert len(z)>0
  bottom=float(min(z));top=float(max(z))
  rows.append(dict(panel=i,mesh=name,station_body_m=panel['offset_m'],mesh_bottom_body_m=bottom,mesh_top_body_m=top,panel_above_bottom_m=panel['offset_m'][2]-bottom))
 r=dict(result='MEASURED_UNAPPLIED',scope='Vertical body-Z ray at saved station, not a dynamic pressure centre or wetted footprint calibration',rows=rows,inputs=inputs,script_sha256=sha(Path(__file__)),whole_game_acceptance=False)
 (out/'result.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
 for row in rows:print(f"panel{row['panel']} {row['mesh']} offset above measured bottom {row['panel_above_bottom_m']:.6f}m")
if __name__=='__main__':main()
