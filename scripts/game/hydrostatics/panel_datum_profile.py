"""Derive the one measured source-to-body translation for all dynamic water stations."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).absolute().parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 destination=ROOT/'docs/vr/hydrodynamics-v4.json';assert not destination.exists()
 datum=ROOT/'artifacts/aircraft/s21-runtime-boarding-source-v1/runtime-profile.json'
 survey=ROOT/'docs/audits/2026-09-07-hull-hydrostatics/raw/gates/p3-hull-hydrostatics/panel-datum-survey-1/result.json'
 data_path=ROOT/'docs/audits/2026-09-07-hull-hydrostatics/raw/gates/mcp/p3-buoyancy-audit-1/data-after.json'
 data=read(data_path);measurement=read(survey)
 origin=read(datum)['traversal']['physics_reference']['origin_source_root_cm'];assert origin[:2]==[0,0]
 shift=origin[2]*.01;offsets=[]
 for i,(panel,row) in enumerate(zip(data['water_panels'],measurement['rows'])):
  assert row['panel']==i and panel['offset_m']==row['station_body_m']
  x,y,z=panel['offset_m'];target=[x,y,z-shift]
  assert abs(target[2]-row['mesh_bottom_body_m'])<5.1e-6
  offsets.append(target)
 assert len(offsets)==10
 profile=dict(version=4,asset='/Game/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.DA_JourneyFixtureAircraft',before_sha256='a313f14bda878eec99c31452d48a87bc33d737dbbf01ad13758929fd76ec3d9b',source_to_body_z_subtract_m=shift,water_panel_offsets_m=offsets,inputs={p.relative_to(ROOT).as_posix():sha(p) for p in (datum,survey,data_path,Path(__file__))},scope='Transform ten dynamic keel stations into the measured body datum. Retain closed-volume buoyancy v3, all coefficients, area/volume/height, mass, engine, controls and geometry.',whole_game_acceptance=False)
 destination.write_bytes((json.dumps(profile,indent=2)+'\n').encode('utf-8'));print('Derived ten station translations by '+str(shift)+'m')
if __name__=='__main__':main()
