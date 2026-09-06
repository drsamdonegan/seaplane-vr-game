"""Read the completed flight trajectory once; no engine launch or force reevaluation."""
from pathlib import Path
import csv,hashlib,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).absolute().parents[3];OUT=ROOT/'gates/p3-keel-pressure'
SOURCE=ROOT/'unreal/SeaplaneVR/Saved/Automation/FlightChaosJourney/p3-mass-flight-c3'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 assert not (OUT/'flight-analysis.json').exists()
 r=json.loads((SOURCE/'result.json').read_text(encoding='utf-8-sig'))
 with (SOURCE/'trajectory.csv').open(encoding='utf-8-sig') as f:
  reader=csv.DictReader(f);names=reader.fieldnames;values=np.array([[float(row[n]) for n in names] for row in reader])
 d={n:values[:,i] for i,n in enumerate(names)};t=d['simulation_elapsed_s'];cut=r['engine_cut_s']
 contact=np.flatnonzero((t>=cut)&(d['wet_panels']>0))
 # This is a reader diagnostic, not the native acceptance result. Native assertions remain authoritative.
 stable=(t>=cut+5)&(d['com_altitude_m']<3)&(d['wet_panels']>0)&(np.abs(d['vz_mps'])<=1.5)&(np.abs(d['roll_deg'])<=10)&(d['thrust_n']<=1)&(d['next_engine']==0)
 start=None;longest=0
 for i,ok in enumerate(stable):
  if ok:
   if start is None:start=t[i]
   longest=max(longest,t[i]-start)
  else:start=None
 analysis=dict(result=r['result'],native_stable_landing_s=r['stable_landing_s'],target_reached_s=r['target_reached_s'],circuit_completed_s=r['circuit_completed_s'],engine_cut_s=cut,first_return_wet_sample_s=float(t[contact[0]]) if len(contact) else None,reader_longest_stable_wet_span_s=float(longest),max_abs_roll_deg=float(np.max(np.abs(d['roll_deg']))),clamped_sample_count=int(np.count_nonzero(d['clamped_panels'])),last_completed_sample={n:float(d[n][-1]) for n in ('simulation_elapsed_s','z_m','com_altitude_m','speed_mps','vz_mps','pitch_deg','roll_deg','wet_panels','thrust_n','engine_rpm')},inputs={p.relative_to(ROOT).as_posix():sha(p) for p in (SOURCE/'result.json',SOURCE/'trajectory.csv',Path(__file__))},whole_game_acceptance=False)
 (OUT/'flight-analysis.json').write_bytes((json.dumps(analysis,indent=2)+'\n').encode())
 fig,axes=plt.subplots(3,1,figsize=(11,8),sharex=True,layout='constrained');stride=max(1,len(t)//3000);take=slice(None,None,stride)
 for ax,y,label in zip(axes,('com_altitude_m','speed_mps','pitch_deg'),('Actual COM altitude (m)','Airspeed (m/s)','Pitch (degrees)')):
  ax.plot(t[take],d[y][take],color='#007c91',lw=1.6);ax.set_ylabel(label);ax.grid(alpha=.2)
  ax.axvline(r['target_reached_s'],color='#16834b',ls='--',alpha=.7)
  ax.axvline(cut,color='#ab6514',ls='--',alpha=.7);ax.axvline(170,color='#c44635',ls=':')
 axes[0].text(r['target_reached_s']+1,112,'Climb target reached',color='#16834b',fontsize=9)
 axes[0].text(cut+1,112,'Circuit complete / engine off',color='#ab6514',fontsize=9)
 axes[-1].set_xlabel('Completed physics time (seconds)');axes[-1].set_xlim(0,172)
 fig.suptitle('Saved Unreal aircraft: takeoff and circuit succeed; stable landing deadline fails',fontsize=12)
 fig.savefig(OUT/'flight-trajectory.png',dpi=140)
 print(json.dumps({k:v for k,v in analysis.items() if k!='inputs'},indent=2))
if __name__=='__main__':main()
