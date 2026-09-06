"""Plot retained datum and force measurements without repeating native evaluations."""
from pathlib import Path
import csv,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).absolute().parents[3];SCOPE=ROOT/'gates/p3-panel-datum'
normal=json.loads((SCOPE/'panel-normal-survey-1/result.json').read_text(encoding='utf-8'))['rows'][:8]
branches=list(csv.DictReader((SCOPE/'planing-balance-2/branches.csv').open(encoding='utf-8')))
fig,axes=plt.subplots(1,2,figsize=(11,4.5),layout='constrained')
x=[r['station_body_m'][0] for r in normal];z=[r['station_body_m'][2] for r in normal]
axes[0].plot(x,[v+.15000000953674317 for v in z],'--',color='grey',label='Retired source datum')
axes[0].plot(x,z,'o-',color='tab:blue',label='Corrected body stations')
for r in normal:
 a=r['station_body_m'];n=r['longitudinal_inward_normal_body']
 axes[0].arrow(a[0],a[2],n[0]*.4,n[2]*.4,width=.012,color='tab:orange',length_includes_head=True)
axes[0].set(xlabel='Body X, aft → bow (m)',ylabel='Body Z (m)',title='Saved keel positions; measured slopes remain unapplied')
axes[0].legend(fontsize=8);axes[0].grid(alpha=.2)
for power,seed in ((.25,5),(.5,5),(1,-8)):
 rows=[r for r in branches if r['model']=='saved_v4' and float(r['throttle'])==power and float(r['seed_pitch'])==seed and r['eligible']=='True']
 axes[1].plot([float(r['speed_mps']) for r in rows],[float(r['forward_force_n']) for r in rows],'o-',label=f'{int(power*100)}% throttle')
axes[1].axhline(0,color='black',ls=':');axes[1].grid(alpha=.2)
axes[1].set(xlabel='Prescribed forward speed (m/s)',ylabel='Net forward force (N)',title='Converged stationary branches, full elevator')
axes[1].legend(fontsize=8)
fig.suptitle('Measured datum correction — powered takeoff remains unproven')
fig.savefig(SCOPE/'panel-datum.png',dpi=140)
