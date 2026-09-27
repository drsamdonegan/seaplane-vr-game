from pathlib import Path
import json,gzip,hashlib
H=Path(__file__).parent;R=H.parents[3];old=H.with_name('home-seabed-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
before=read(H/'before.json')
for p,d in before['files'].items():
 if p.endswith('new_island_rock_patch_native.py'):continue
 assert sha(R/p)==d,p
assert sha(old/'HomeEntranceSeabed.blend')==read(old/'author.json')['source_sha256']
w=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));targets=[]
for row in read(old/'inspection.json')['targets']:
 if row['label'].startswith('NavRuntime_') and row['label'].endswith('_EntranceSeabed'):
  row['facts']=w['actors'][row['actor']]['components'][row['component']];row['mesh']=row['facts']['mesh'];targets.append(row)
assert len(targets)==3
(H/'geometry-inspection.json').write_text(json.dumps(dict(targets=targets),indent=2))
originals=read(H/'original-assets.json')
for row in targets:
 p='unreal/SeaplaneVR/Content/'+row['mesh'][6:].split('.')[0]+'.uasset';originals[p]=sha(R/p)
(H/'original-assets.json').write_text(json.dumps(originals,indent=2))
cfg=dict(owner_pid=None,key='EntranceSeabed',taper_start_blender_y_m=-60.,taper_end_blender_y_m=-75.,terminal_x_factor=.75,source_name='HomeEntranceSeabed02.blend',object_name='HomeEntranceSeabed_02',reason='Complete both lateral joins beyond world Y=75m as well as the terminal join. Earlier taper matched only the end, leaving overlapping entrance sides at different depths. X-only underwater revision; inner channel world Y<=60m and all heights/topology/UVs remain exact.')
(H/'config.json').write_text(json.dumps(cfg,indent=2))
for name in ['export.py','call-blender.py','close-blender.py']:
 s=(old/name).read_text().replace('HomeEntranceSeabed.blend','HomeEntranceSeabed02.blend').replace('HomeEntranceSeabed_01','HomeEntranceSeabed_02').replace("H/'inspection.json'","H/'geometry-inspection.json'").replace('assert os.getpid()==25844','assert os.getpid()==json.loads((H/\'config.json\').read_text())[\'owner_pid\']')
 (H/name).write_text(s)
s=(old/'native.py').read_text().replace('aaa211','aaa212_geometry').replace('HomeSeabed_V1','HomeDepth_V1').replace('HomeEntranceSeabed.blend','HomeEntranceSeabed02.blend').replace('HomeEntranceSeabed_01','HomeEntranceSeabed_02').replace("H/'inspection.json'","H/'geometry-inspection.json'")
(H/'geometry-native.py').write_text(s)
batch=(H/'native-batch.py').read_text().replace('HOME_DEPTH1_','HOME_BED2_').replace("run='aaa212-'","run='aaa212-geometry-'")
(H/'geometry-batch.py').write_text(batch)
s=(H/'capture.py').read_text().replace('HOME_DEPTH1_','HOME_BED2_');(H/'geometry-capture.py').write_text(s)
p=R/'scripts/game/new_island_rock_patch_native.py';s=(H/'dispatcher.before.py').read_text();s=s.replace('def main(N,mode,run_id):','def main(N,mode,run_id):\n    if mode.startswith(\'HOME_BED2_\'):\n        import runpy\n        return runpy.run_path(str(N.ROOT/\'artifacts/islands/island_02/home-water-depth-v001/geometry-native.py\'))[\'main\'](N,mode.removeprefix(\'HOME_BED2_\'),run_id)')
assert 'HOME_BED2_' in s;p.write_text(s)
p=H/'native.py';p.write_text(p.read_text().replace('OWNER=15728','OWNER=None'))
print('Original scene exact; geometry stage prepared')
