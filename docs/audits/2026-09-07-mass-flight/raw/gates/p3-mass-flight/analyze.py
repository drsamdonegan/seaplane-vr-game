"""Read native completed observations; plots are diagnostic, not an acceptance gate."""
import csv,json,sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
cycle=int(sys.argv[1])
root=Path(__file__).absolute().parents[2]
saved=root/"unreal/SeaplaneVR/Saved/Automation/FlightChaosJourney"/f"p3-mass-flight-c{cycle}"
rows=list(csv.DictReader((saved/"trajectory.csv").open(encoding="utf-8")))
a={k:np.array([float(r[k]) for r in rows]) for k in rows[0]}
t=a["simulation_elapsed_s"]
summary={"cycle":cycle,"completed_observations":len(rows),"source":str(saved/"trajectory.csv"),"phases":[]}
for phase in np.unique(a["phase"]):
 mask=a["phase"]==phase
 summary["phases"].append({"phase":int(phase),"start_s":float(t[mask][0]),"end_s":float(t[mask][-1]),**{k:[float(a[k][mask].min()),float(a[k][mask].max())] for k in ("speed_mps","z_m","pitch_deg","roll_deg","engine_rpm","next_pitch_command","next_throttle_command")}})
summary["five_second_samples"]=[{k:float(a[k][i]) for k in ("simulation_elapsed_s","phase","speed_mps","z_m","pitch_deg","roll_deg","target_pitch_deg","next_pitch_command","next_throttle_command","engine_rpm","alpha_deg","beta_deg","wet_panels")} for i in [int(np.argmin(abs(t-x))) for x in np.arange(0,t[-1]+1,5)]]
out=Path(__file__).parent
(out/f"trajectory-{cycle}.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
fig,axs=plt.subplots(3,2,figsize=(14,10),layout="constrained")
for ax,keys,title in zip(axs.flat,[("z_m",),("speed_mps",),("pitch_deg","target_pitch_deg","roll_deg"),("next_pitch_command","next_roll_command","next_throttle_command"),("engine_rpm",),("wet_panels",)], ["Body datum altitude (m)","Airspeed (m/s)","Attitude (degrees)","Next ordinary router command","Engine shaft RPM","Wet water panels"]):
 for k in keys: ax.plot(t,a[k],label=k,lw=1)
 ax.set_title(title);ax.set_xlabel("Completed simulation time (s)");ax.grid(alpha=.25);ax.legend(fontsize=8)
fig.suptitle(f"Saved production aircraft — controlled flight cycle {cycle} (flat desktop test)")
fig.savefig(out/f"trajectory-{cycle}.png",dpi=135)
print(json.dumps({k:v for k,v in summary.items() if k!="five_second_samples"},indent=2))
