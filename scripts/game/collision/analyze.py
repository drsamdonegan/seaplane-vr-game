"""Compare retained box and current compound berth observations without gate promotion."""
from pathlib import Path
import hashlib,importlib.util,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).absolute().parents[3]
OUT=ROOT/'gates/p3-aircraft-collision'

def main():
    spec=importlib.util.spec_from_file_location('_berth_math',ROOT/'scripts/game/analyze_berth_clearance.py')
    helpers=importlib.util.module_from_spec(spec);spec.loader.exec_module(helpers)
    paths=['gates/mcp/p3-berth-clearance-contact-2/result.json','gates/mcp/p3-aircraft-collision-berth-1/result.json']
    runs=[];summaries=[]
    for path in paths:
        p=ROOT/path;r=json.loads(p.read_text(encoding='utf-8'))
        assert r['result']=='OBSERVED' and r['saved_content_unchanged'] and r['notification_flag_restored'] and not r['contact_overflow']
        assert r.get('step_collision_restored',path=='gates/mcp/p3-berth-clearance-contact-2/result.json')
        rows=[r['initial']]+r['samples'];t0=rows[0]['simulation_s'];runs.append((r,rows))
        summaries.append(dict(path=path,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
            contacts=len(r['native_hit_notifications']),seconds=r['observed_simulation_seconds'],
            first_sleep_s=next((x['simulation_s']-t0 for x in rows if not x['body_awake']),None),
            final_pitch_deg=r['final']['pitch_deg'],final_roll_deg=r['final']['roll_deg'],
            final_bow_z_cm=r['final']['bow']['position_cm'][2],
            anchors_world_cm={n:helpers.transform(r['final']['body'],[a['position_cm']])[0].tolist() for n,a in r['anchors_in_physics'].items()}))
    assert summaries[1]['contacts']==0 and all(x['physics_collision_mesh'].endswith('SM_S21_CockpitTraversal') for x in runs[1][1])
    report=dict(schema='aircraft-collision-comparison-v1',observations=summaries,script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        outcome='No hit notifications in the changed26convex berth observation with production step collision enabled. Earlier box run recorded35. Both sleep quickly; this is not dynamic mooring, flight or route acceptance.',acceptance_eligible=False)
    (OUT/'comparison.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
    fig,axes=plt.subplots(3,1,figsize=(11,8),sharex=True,constrained_layout=True)
    for (r,rows),s,label,color in zip(runs,summaries,['Previous box','Saved26-part compound'],['#bd6627','#1978a7']):
        t=np.array([x['simulation_s'] for x in rows])-rows[0]['simulation_s']
        axes[0].step(t,[x['contact_events_so_far'] for x in rows],where='post',label=label,color=color,lw=2)
        axes[1].plot(t,[x['roll_deg'] for x in rows],color=color,lw=2)
        axes[2].plot(t,[x['bow']['position_cm'][2] for x in rows],color=color,lw=2)
        for ax in axes:ax.axvline(s['first_sleep_s'],color=color,linestyle=':',alpha=.6)
    axes[0].set_ylabel('Cumulative hit events');axes[0].legend(frameon=False,loc='center right')
    axes[1].set_ylabel('Roll (degrees)');axes[2].set_ylabel('Bow height (cm)')
    axes[2].set_xlabel('Completed simulation time after release (s)')
    for ax in axes:ax.grid(alpha=.18);ax.set_xlim(0,20)
    fig.suptitle('Aircraft collider: measured berth behavior\nAll dock collision enabled. Dotted lines mark first sleep; dynamic mooring remains unverified.',fontsize=13)
    fig.savefig(OUT/'comparison.png',dpi=150);plt.close(fig)
    print(json.dumps(summaries,indent=2))
if __name__=='__main__':main()
