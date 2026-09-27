from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('home-root-natural-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not (H/'before.json').exists()
before={p:sha(R/p) for p in read(P/'before.json')['files']}
assert before['unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap']==read(P/'saved-manifest.json')['map_sha256']
(H/'before.json').write_text(json.dumps(dict(previous_turn='PROGRESS:090d98c148b3677a71072dc6cab1f6bde17226cc',files=before),indent=2))
for name in ['.gitattributes','.gitignore','views.json','launch-editor.ps1','call-blender.py']:shutil.copyfile(P/name,H/name)
for name in ['capture.py','native-batch.py']:
 s=(P/name).read_text().replace('ROOT_NATURAL1_','ROOT_NATURAL2_').replace('aaa213','aaa214');(H/name).write_text(s)
views=read(H/'views.json');groups=read(P/'groups.json')
for name,g,i,offset in [('root_slope',0,223,[240,-350,140]),('root_slope2',0,111,[280,-380,150]),('root_edge',19,1,[340,420,120]),('root_edge2',18,1,[360,480,160])]:
 pos=groups[g]['instances'][i]['position'];views[name]=dict(position_cm=[a+b for a,b in zip(pos,offset)],target_cm=[pos[0],pos[1],pos[2]+25])
(H/'views.json').write_text(json.dumps(views,indent=2))
p=R/'scripts/game/new_island_rock_patch_native.py';shutil.copyfile(p,H/'dispatcher.before.py');s=p.read_text();s=s.replace('def main(N,mode,run_id):',"def main(N,mode,run_id):\n    if mode.startswith('ROOT_NATURAL2_'):\n        import runpy\n        return runpy.run_path(str(N.ROOT/'artifacts/islands/island_02/home-root-natural-v002/native.py'))['main'](N,mode.removeprefix('ROOT_NATURAL2_'),run_id)");p.write_text(s)
print('H214 prepared; prior source and native delivery retained')
