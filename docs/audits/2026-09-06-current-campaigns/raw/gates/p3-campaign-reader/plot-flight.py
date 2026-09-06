from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root = Path(__file__).absolute().parents[2]
run = root / 'unreal/SeaplaneVR/Saved/Automation/FlightChaosJourney/chaos-rendered-p3-20260906-c1'
out = Path(__file__).absolute().parent
data = np.genfromtxt(run / 'trajectory.csv', delimiter=',', names=True)
result = json.loads((run / 'result.json').read_text(encoding='utf-8-sig'))
assert len(data) == result['observed_completed_records']
assert all(np.isfinite(data[key]).all() for key in data.dtype.names)
assert (np.diff(data['callback']) > 0).all() and (np.diff(data['simulation_elapsed_s']) > 0).all()
assert data['clamped_panels'].max() == 0
t = data['simulation_elapsed_s']
fig, axes = plt.subplots(2, 2, figsize=(12, 8), constrained_layout=True)
fig.suptitle('Current rendered Unreal flight test — native completed physics samples\nIsolated flat-water fixture; no lagoon / PSVR2 / visual-quality acceptance', fontsize=14)
ax = axes[0, 0]
ax.plot(data['x_m'], data['y_m'], color='#007c91', linewidth=1.6)
for label, time, color in [('Start', 0, '#006b3c'), ('Climb target', result['target_reached_s'], '#985c00'),
                           ('Circuit / engine off', result['engine_cut_s'], '#b43c37'),
                           ('Stable landing', result['stable_landing_s'], '#4736a3')]:
    i = int(np.abs(t-time).argmin())
    ax.scatter(data['x_m'][i], data['y_m'][i], color=color, label=label, s=35)
ax.set(xlabel='World X (m)', ylabel='World Y (m)', title='Actual route (equal distance axes)')
ax.set_aspect('equal', adjustable='datalim'); ax.legend(fontsize=8)
for ax, fields, ylabel, title in [
    (axes[0, 1], [('z_m', 'Altitude')], 'Metres', 'Takeoff, circuit and descent'),
    (axes[1, 0], [('speed_mps', 'Airspeed'), ('vz_mps', 'Vertical speed')], 'm/s', 'Speed'),
    (axes[1, 1], [('pitch_deg', 'Pitch'), ('roll_deg', 'Roll')], 'Degrees', 'Attitude')]:
    for field, label in fields:
        ax.plot(t, data[field], label=label, linewidth=1.3)
    ax.axvline(result['engine_cut_s'], color='#b43c37', linestyle='--', linewidth=1, label='Engine off')
    ax.set(xlabel='Completed simulation time (s)', ylabel=ylabel, title=title)
    ax.legend(fontsize=8)
for ax in axes.flat: ax.grid(alpha=.18)
fig.savefig(out / 'rendered-flight-trajectory.png', dpi=150)
facts = {'result': 'PASS', 'scope': 'host validation of native trajectory and plot', 'native_samples': len(data),
         'finite': True, 'strictly_increasing_callbacks_and_time': True, 'water_clamps': 0,
         'pitch_range_deg': [float(data['pitch_deg'].min()), float(data['pitch_deg'].max())],
         'roll_range_deg': [float(data['roll_deg'].min()), float(data['roll_deg'].max())],
         'max_physics_step_s': float(data['physics_dt_s'].max()), 'whole_game_acceptance': False}
(out / 'trajectory-review.json').write_text(json.dumps(facts, indent=2)+'\n', encoding='utf-8')
print(json.dumps(facts))
