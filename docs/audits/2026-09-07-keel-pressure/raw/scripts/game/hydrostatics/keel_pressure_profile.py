"""Derive symmetric-strip longitudinal pressure normals from the retained Blender keel survey."""
from pathlib import Path
import hashlib,json,math
ROOT=Path(__file__).absolute().parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def main():
 destination=ROOT/'docs/vr/hydrodynamics-v5.json';assert not destination.exists()
 survey=ROOT/'docs/audits/2026-09-07-panel-datum/raw/gates/p3-panel-datum/panel-normal-survey-1/result.json'
 old=ROOT/'docs/audits/2026-09-07-panel-datum/raw/gates/mcp/p3-panel-datum-audit-1/data-after.json'
 source=ROOT/'artifacts/aircraft/tachometer-v1/cycle-1/S21_Tachometer.blend'
 assert sha(source)=='491bf41248f47881e28204bd1d48a7e4e1b2488daaa5095de7333ddcf749fe1e'
 rows=read(survey)['rows'];data=read(old);normals=[]
 assert len(rows)==len(data['water_panels'])==10
 for i,(row,panel) in enumerate(zip(rows,data['water_panels'])):
  assert row['index']==i and row['station_body_m']==panel['offset_m']
  slopes=row['longitudinal_slopes_1_2_4_cm'];assert max(slopes)-min(slopes)<1e-5
  slope=slopes[1];length=math.sqrt(1+slope*slope);normal=[-slope/length,0.0,1/length]
  assert max(abs(a-b) for a,b in zip(normal,row['longitudinal_inward_normal_body']))<1e-14
  normals.append(normal)
 p=dict(version=5,asset='/Game/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.DA_JourneyFixtureAircraft',before_sha256='fe0b9cda3532c10918ce75a9d5e33e935685327a53b62a4f7ed9e79d036d365f',water_panel_normals_body=normals,inputs={p.relative_to(ROOT).as_posix():sha(p) for p in (survey,old,source,Path(__file__))},assumption='Each existing pressure strip represents both sides of the keel. Use the measured longitudinal keel tangent with effective transverse normal zero; do not assign one-sided triangle/deadrise normals to a whole strip.',scope='Pressure direction and local tangent incidence only. Keep v4 station coordinates, closed geometry, coefficients, areas, volume/heights, mass, powerplant and control limits.',whole_game_acceptance=False)
 destination.write_bytes((json.dumps(p,indent=2)+'\n').encode());print('Derived10 longitudinal unit normals from three agreeing ray spacings')
if __name__=='__main__':main()
