from pathlib import Path
import json,gzip,hashlib,struct,shutil
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def f32(x):return float(struct.unpack('f',struct.pack('f',x))[0])
proof=read(H/'source-final-manifest.json');fit=read(H/'fit-final.json');saved=read(H/'saved-manifest.json');assert saved['ledge_blender_source_pending'];assert sha(H/proof['source'])==proof['sha256'] and sha(H/'fit-final.json')==proof['fit_sha256'];assert fit['visual_rim_correction']==saved['visible_ledge']
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256']
world=json.loads(gzip.decompress((H/'world-after.json.gz').read_bytes()));groups=read(H/'groups.json');lookup={(r['group'],r['instance']):r for r in fit['rows']}
for gi,g in enumerate(groups):
 expected=[]
 for i in range(len(g['instances'])):
  row=lookup[gi,i];expected.extend([f32(row['width_delta']),f32(row['depth_local_cm'])])
 c=world['actors'][g['actor']]['components'][g['component']];assert digest(expected)==c['instance_custom_data_sha256'],gi
saved['source_blends'][proof['source']]=proof['sha256'];saved['final_fit_sha256']=proof['fit_sha256'];saved['ledge_blender_source_pending']=False;saved['source_data_verified_against_saved_world']=True
shutil.copyfile(H/'saved-manifest.json',H/'saved-manifest-pre-final-source.json');(H/'saved-manifest.json').write_text(json.dumps(saved,indent=2));shutil.copyfile(H/'dispatcher.before.py',R/'scripts/game/new_island_rock_patch_native.py')
print('Final Blender controls match all 21 saved native custom-data hashes. Dispatcher restored.')
