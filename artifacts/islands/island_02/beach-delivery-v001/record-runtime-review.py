from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3];run=R/'gates/journey-package/runtime-shallow-blend-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(run/'result.json')['result']=='PACKAGED_CAMERA_CAPTURE_PASS';metrics=read(run/'metrics.json')
observations={
 'shore_float':'Opened full1600x900 original: pale dry sand grades into translucent sandy shallows with visible stones and caustics. The narrow waterline transition is softened; camp, wooded cliff edge and barrel jetty remain. Deeper diagonal bank shape still reads on the left and is not claimed fixed.',
 'bank_left':'Opened full1600x900 original: textured shoreline, rickety plank ends, barrels and fenders remain. Strong reflected caustic pattern remains on enclosing cliffs and the arch exit is visible. Beach slope/deeper green boundary persists. A still cannot prove animation or route clearance.',
 'bank_overhead':'Opened full1600x900 original: shallow sand-to-teal colour graduation, irregular crescent and short jetty are intact. Dark central pool and jagged dark underwater formations remain conspicuous; this is not complete reference parity or a fix to deeper bank form.',
 'home_water':'Opened full1600x900 original: home aircraft, pier, shoreline grass, foreground leafy branch and water remain present. Exact world comparison proves no home-scene assignment changed; this still is not an actual flight/control test.'}
rows=[]
for name,note in observations.items():
 p=run/(name+'.png');rows.append(dict(view=name,path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),observation=note))
r=dict(result='PACKAGED_INTEGRATED_VISUALLY_REVIEWED',views=rows,package_sha256=metrics['package_sha256'],decision='Accept the scoped shallow-waterline blend into current delivery; broader NI-AAA remains incomplete.',timing='All2400CSVrows retained and camera-verified. GPUmedians6.9304/10.9076/9.6778/12.6444ms; maximumframes8.0677/12.5095/10.7583/15.1388ms in four stationary samples. No long hitch in these samples does not resolve priorH173runtime hitch or current editor188.81ms outlier. No stereo/90Hz acceptance.',limitations=['Stationary monoscopic images, not continuous motion or actual flight/taxi/berth.','Deeper bank/pool appearance remains for integrated review.','Final user visual approval remains open.'],whole_goal_accepted=False)
(run/'visual-review.json').write_text(json.dumps(r,indent=2)+'\n');print(r['result'])
