"""Plot retained measurements; no additional force evaluation or native run."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).absolute().parents[3]
SCOPE=ROOT/'gates/p3-hull-hydrostatics'
rows=list(csv.DictReader((SCOPE/'geometry-validation-1/samples.csv').open(encoding='utf-8')))
fig,axes=plt.subplots(1,2,figsize=(11,4.6),layout='constrained')
for roll in (0,30):
 selected=sorted((r for r in rows if float(r['pitch'])==5 and float(r['roll'])==roll and -.5<=float(r['z'])<=1),key=lambda r:float(r['z']))
 color='tab:blue' if roll==0 else 'tab:orange'
 axes[0].plot([float(r['z']) for r in selected],[float(r['full_volume'])*9810 for r in selected],color=color,label=f'Full mesh, roll {roll}°')
 axes[0].scatter([float(r['z']) for r in selected],[float(r['compact_volume'])*9810 for r in selected],color=color,marker='x',label=f'Compact mesh, roll {roll}°')
axes[0].axhline(1400*9.8,color='black',ls=':',label='Aircraft weight')
axes[0].set(xlabel='Body origin above water (m)',ylabel='Hydrostatic buoyancy (N)',title='Measured buoyancy at 5° nose-up')
axes[0].legend(fontsize=8);axes[0].grid(alpha=.2)
axes[1].scatter([float(r['full_volume']) for r in rows],[float(r['torque_error_nm']) for r in rows],s=10,alpha=.55)
axes[1].axhline(.02*1400*9.81,color='black',ls=':',label='Approximation budget')
axes[1].set(xlabel='Submerged volume (m³)',ylabel='Buoyancy moment error (Nm)',title='384 immersion/attitude comparisons')
axes[1].legend(fontsize=8);axes[1].grid(alpha=.2)
fig.suptitle('Closed hull and floats — geometry validation, not a takeoff or headset result')
fig.savefig(SCOPE/'geometry-validation.png',dpi=140)
