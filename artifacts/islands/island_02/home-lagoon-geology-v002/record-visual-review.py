from pathlib import Path
import json,hashlib
H=Path(__file__).parent
def record(prefix):
    rows=[]
    for name in ['home_beach','home_back','home_entry','home_right_entry']:
        p=H/(prefix+'-'+name+'.png');assert p.is_file();rows.append(dict(file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    return rows
review=dict(result='SAVED_THREE_WALL_NATIVE_INCREMENT_REVIEWED',reviewed=True,
    initial_four_wall_study=record('preview'),saved_three_wall_views=record('persisted'),
    findings=['Finer horizontal limestone ledges replace the rounded masses on the rear and entrance walls.',
    'Beach02A retains its original surface; its new visual source is held for matching physical backing.',
    'Some smooth vertical joins and inherited thin upper shapes remain. These are continuing art work.',
    'The first right-entry capture caught foliage texture building and showed grey opaque cards. A settled repeat recovered green cutout leaves; judge packaged canopy before changing those assets.',
    'Distant canopy and shore transitions remain in the art queue.'],
    settled_right_entry=dict(file='settled-home_right_entry.png',sha256=hashlib.sha256((H/'settled-home_right_entry.png').read_bytes()).hexdigest()),
    delivered_keys=['Rear03','East01','West04'],held_keys=['Beach02A'],packaged_review_pending=True,
    full_AAA_accepted=False,user_visual_approval=False,flight_tests=False,performance_qualified=False)
(H/'visual-review.json').write_text(json.dumps(review,indent=2)+'\n')
