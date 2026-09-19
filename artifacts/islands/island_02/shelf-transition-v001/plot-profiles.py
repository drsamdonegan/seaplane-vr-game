from pathlib import Path
import json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
H=Path(__file__).parent;rows=json.loads((H/'source-profiles.json').read_text());fig,axes=plt.subplots(2,1,figsize=(11,8),sharex=True)
for row in rows:
 data=[x for x in row['samples'] if x['height'] is not None];y=[x['y'] for x in data];z=[x['height'] for x in data];n=[x['normal_z'] for x in data]
 axes[0].plot(y,z,label='x='+str(row['x'])+'m');axes[1].plot(y,n)
axes[0].axhline(0,color='teal',lw=1,ls='--');axes[0].set_ylim(-4,1);axes[0].set_ylabel('Seabed height (m)');axes[0].legend(ncol=4);axes[0].set_title('Current shelf: fresh source ray casts')
axes[1].set_ylabel('Face normal Z');axes[1].set_xlabel('Destination-local Y (m)');axes[1].set_ylim(.35,1.03)
for ax in axes:ax.grid(alpha=.2);ax.set_xlim(210,231)
fig.tight_layout();fig.savefig(H/'source-profiles.png',dpi=135);plt.close(fig)
print('Rendered source profile plot')
