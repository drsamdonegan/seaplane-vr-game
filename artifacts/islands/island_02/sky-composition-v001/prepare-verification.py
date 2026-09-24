from pathlib import Path
import ast
H=Path(__file__).parent;P=H.with_name('lagoon-volume-v001')
for name in ('perf.py','motion.py','capture-motion.py','summarize-perf.py'):
 t=(P/name).read_text().replace('LAGOON_VOLUME1','SKY_COMPOSITION1').replace('BedBounce01','RegionalSky01').replace('three destination seabed material bindings','one destination sky material binding').replace('Water timing','Sky timing').replace('NATIVE_WATER_TIMINGS_VERIFIED','NATIVE_SKY_TIMINGS_VERIFIED')
 if name=='motion.py':
  t=t.replace('first=[-14,168,3.2];last=[8,216,2.6]','first=[0,-2450,130];last=[0,20,130]').replace('aim=N.local_world(p,[12,233,3])','aim=N.local_world(p,[0,180,150])').replace('moving_seconds=12','moving_seconds=20').replace('t>35','t>45').replace('35-second watchdog','45-second watchdog').replace('t>=17','t>=25').replace('(t-3)/12','(t-3)/20').replace('interior camera motion','sky-region transition')
 if name=='capture-motion.py':t=t.replace('<16.5','<24.5').replace('<80','<110').replace('<40','<50')
 ast.parse(t);assert not (H/name).exists();(H/name).write_text(t)
print('Prepared bounded sky ABAB and region-transition camera review')
