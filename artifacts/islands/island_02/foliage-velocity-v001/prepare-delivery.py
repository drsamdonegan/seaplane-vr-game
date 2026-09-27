"""Preserve the inputs and apply the tested runtime-only renderer setting."""
from pathlib import Path
import hashlib,json,os,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not (H/'delivery-config.json').exists()
t=read(H/'timing-summary.json');m=read(H/'motion-verification.json')
assert m['result']=='BOTH_ISLANDS_CONSECUTIVE_MOTION_VERIFIED'
assert len(m['clips'])==4 and all(c['adjacent_camera_sequence_exact'] for c in m['clips'])
for p,s in t['protected'].items():assert sha(Path(p))==s,p
old=H.with_name('sky-streak-v001')
rows=read(old/'unrelated-before.json');external=read(old/'external-preserved.json')['files']
for row in rows+external:assert sha(R/row['path'])==row['sha256'],row['path']
(H/'unrelated-before.json').write_text(json.dumps(rows,indent=2)+'\n')
(H/'external-before.json').write_text(json.dumps(external,indent=2)+'\n')
for row in rows:
    backup=H/'preserved'/row['path'];backup.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(R/row['path'],backup);assert sha(backup)==row['sha256']
config=R/'unreal/SeaplaneVR/Config/DefaultEngine.ini';before=config.read_bytes()
assert b'r.Velocity.EnableVertexDeformation' not in before
needle=b'[SystemSettings]\r\n';assert before.count(needle)==1
addition=(b'; Forward/MSAA uses no temporal accumulation or motion blur. Keep wind WPO,\r\n'
          b'; but omit its unused deformation velocities (AAA191 measured on both islands).\r\n'
          b'; Re-enable if adopting a temporal renderer or a motion-vector consumer.\r\n'
          b'r.Velocity.EnableVertexDeformation=0\r\n')
after=before.replace(needle,needle+addition)
(H/'DefaultEngine.ini.before').write_bytes(before)
tmp=config.with_suffix('.ini.aaa191.tmp');tmp.write_bytes(after);assert tmp.read_bytes()==after;os.replace(tmp,config)
receipt=dict(result='TESTED_DEFORMATION_VELOCITY_SETTING_APPLIED',config=str(config),
    before_sha256=hashlib.sha256(before).hexdigest(),after_sha256=sha(config),
    only_change=addition.decode(),previous_package='new-island-sky-seam-1',
    new_package='new-island-velocity-1',native_assets_changed=False,
    scope='Runtime SystemSettings only. Keep current Forward/MSAA/no motion blur/no Substrate temporal refraction renderer. Fresh package and startup verification required before launcher selection.')
(H/'delivery-config.json').write_text(json.dumps(receipt,indent=2)+'\n')
restore=(old/'restore-build-logs.ps1').read_text().replace('sky-streak-v001','foliage-velocity-v001').replace('aaa182','aaa191')
(H/'restore-build-logs.ps1').write_text(restore)
review=dict(result='NATIVE_VISUAL_SAMPLES_REVIEWED',reviewed=True,
    fixed_views=['approach_719_before','approach_719_candidate','approach_360_before','approach_360_candidate'],
    motion_samples={'original-home':[90],'candidate-home':[20,90,160],'original-island02':[90],'candidate-island02':[20,90,160]},
    observations='Matched mid-sequence original/candidate samples retain canopy fullness, branch silhouette, cliff relief, water reflections and caustics. Candidate early/late samples show coherent approach and lagoon parallax. Wind and caustic phases differ with world time, as expected.',
    limitation='All720 adjacent native camera frames verified and encoded; eight individual motion samples visually inspected. Not a claim of exhaustive continuous temporal review, input-driven play, headset quality or complete AAA acceptance.')
(H/'visual-review.json').write_text(json.dumps(review,indent=2)+'\n')
print(receipt['result'],receipt['after_sha256'])
