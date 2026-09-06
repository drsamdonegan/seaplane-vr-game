"""Summarize the retained native berth/contact observations; no gate promotion."""
from pathlib import Path
import hashlib
import itertools
import json
import math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).absolute().parents[2]
OUT=ROOT/'gates/p3-berth-clearance'


def transform(pose, points):
    x,y,z,w=pose['rotation_xyzw']
    r=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    return np.asarray(points)*np.asarray(pose['scale'])@r.T+np.asarray(pose['position_cm'])


def summarize(path):
    raw=json.loads(path.read_text(encoding='utf-8-sig'))
    assert raw['schema']=='berth-clearance-contact-observation-v1'
    assert raw['result']=='OBSERVED' and raw['saved_content_unchanged']
    assert not raw['contact_overflow'] and raw['notification_flag_restored']
    assert raw.get('step_collision_restored',True)
    rows=raw['samples']; t0=raw['initial']['simulation_s']
    asleep=[r['simulation_s']-t0 for r in rows if not r['body_awake']]
    groups={}
    for hit in raw['native_hit_notifications']:
        key=hit['other_component'].split('.')[-1]
        g=groups.setdefault(key,dict(count=0,impulse_sum_ns=[0.,0.,0.],max_impulse_ns=0.,points_cm=[]))
        g['count']+=1
        impulse=np.asarray(hit['normal_impulse_kg_cm_s'])/100
        g['impulse_sum_ns']=(np.asarray(g['impulse_sum_ns'])+impulse).tolist()
        g['max_impulse_ns']=max(g['max_impulse_ns'],float(np.linalg.norm(impulse)))
        g['points_cm'].append(hit['point_cm'])
    for g in groups.values():
        points=np.asarray(g.pop('points_cm'))
        g['point_bounds_cm']=[points.min(0).tolist(),points.max(0).tolist()]
    result=dict(path=str(path.relative_to(ROOT)),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        mode=raw.get('diagnostic_mode','production'),samples=len(rows),seconds=raw['observed_simulation_seconds'],
        contacts=groups,first_asleep_s=min(asleep) if asleep else None,sleeping_samples=len(asleep),
        final=raw['final'],tail=raw['tail_observation'],anchors_world_cm={})
    for name,anchor in raw['anchors_in_physics'].items():
        result['anchors_world_cm'][name]=transform(raw['final']['body'],[anchor['position_cm']])[0].tolist()
    extent=raw['geometry_before']['aircraft_body']['half_extent_cm']
    corners=list(itertools.product(*[(-v,v) for v in extent]))
    box=transform(raw['final']['body'],corners)
    result['final_aircraft_box_world_aabb_cm']=[box.min(0).tolist(),box.max(0).tolist()]
    step=raw['geometry_before']['boarding_step_vehicle']
    corners=list(itertools.product(*zip(*step['local_bounds_cm'])))
    box=transform(step['world'],corners)
    result['step_world_aabb_cm']=[box.min(0).tolist(),box.max(0).tolist()]
    result['bounds_note']='AABBs locate geometry only; they do not prove a swept capsule, boarding route, or collision clearance.'
    return raw,result


def main():
    paths=[ROOT/'gates/mcp/p3-berth-clearance-contact-2/result.json',
           ROOT/'gates/mcp/p3-berth-clearance-step-null-3/result.json']
    runs=[summarize(p) for p in paths]
    report=dict(schema='berth-clearance-analysis-v1',acceptance_eligible=False,runs=[s for _,s in runs],
        analyzer_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        note='Two fixed20-second diagnostic observations. The null removes only step vehicle collision; it is not a shippable configuration or a buoyancy soak.')
    report['null_minus_production']={key:runs[1][1]['final'][key]-runs[0][1]['final'][key]
        for key in ('pitch_deg','roll_deg','buoyancy_n')}
    report['null_minus_production']['body_position_cm']=(np.asarray(runs[1][1]['final']['body']['position_cm'])-np.asarray(runs[0][1]['final']['body']['position_cm'])).tolist()
    (OUT/'analysis.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    fig,axs=plt.subplots(3,1,figsize=(11,8),sharex=True,constrained_layout=True)
    for raw,summary in runs:
        rows=[raw['initial']]+raw['samples']; t=np.array([r['simulation_s'] for r in rows])-rows[0]['simulation_s']
        label='Production step' if summary['mode']=='production' else 'Step collision disabled (diagnostic)'
        axs[0].plot(t,[r['bow']['position_cm'][2] for r in rows],label=label)
        axs[1].plot(t,[r['roll_deg'] for r in rows],label=label)
        axs[2].step(t,[r['contact_events_so_far'] for r in rows],where='post',label=label)
        if summary['first_asleep_s'] is not None:
            for ax in axs: ax.axvline(summary['first_asleep_s'],color='grey',linestyle=':',alpha=.55)
    for ax in axs: ax.grid(alpha=.25)
    axs[0].set_ylabel('Bow height (cm)');axs[0].legend(loc='best')
    axs[1].set_ylabel('Roll (degrees)');axs[2].set_ylabel('Native hit events');axs[2].set_xlabel('Completed simulation time since release (s)')
    fig.suptitle('Berth contact diagnosis — temporary Unreal simulation\nDotted lines mark first sleeping samples; no boarding or mooring acceptance',fontsize=13)
    fig.savefig(OUT/'berth-contact-comparison.png',dpi=150);plt.close(fig)
    print(json.dumps(dict(runs=[{k:s[k] for k in ('mode','samples','seconds','contacts','first_asleep_s')} for _,s in runs],difference=report['null_minus_production']),indent=2))


if __name__=='__main__': main()
