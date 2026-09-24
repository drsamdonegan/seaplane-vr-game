from pathlib import Path
import json,hashlib,subprocess,numpy as np,shutil
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('shore-release-v001');Q=H.with_name('arch-corner-study-v001');T=H.with_name('waterline-capture-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(T/'baseline.json');b['parent']=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();assert b['parent']=='0f315e3e1daba5b2be95b4d96e6b8ab7ec25fede';b['previous_turn']='PROGRESS: AAA146 isolated profiler benchmark contamination; art remains AAA145'
for p,d in {**b['unrelated'],**b['saved']['packages']}.items():assert sha(R/p)==d,p
for q in b['external_files']:assert sha(R/q['path'])==q['sha256']
for q in b['selectors']:assert sha(Path(q['config']))==q['after_sha256']
for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==b['saved'][key]
assert sha(Path(b['saved']['source']['source']))==b['saved']['source']['sha256'];old=read(Q/'export02-manifest.json');assert sha(Path(old['source']))==old['source_sha256'];b['coarse_control']=old
(H/'baseline.json').write_text(json.dumps(b,indent=2)+'\n')
regions=[]
for folder in ['shoreline-form-v001','shore-grade-v001']:
 p=H.with_name(folder)/'native-expectations.npz';d=np.load(p);v=d['vertices_cm'];f=d['triangles'];t=v[f];lo=t.min(1);hi=t.max(1);mask=(lo[:,0]<6500)&(hi[:,0]>-6500)&(lo[:,1]<15000)&(hi[:,1]>1000)&(lo[:,2]<7500)&(hi[:,2]>-2500)
 record=np.ascontiguousarray(t[mask].reshape(-1,9),dtype=np.float32).view('V36').ravel();record.sort();regions.append(dict(folder=folder,triangles=int(mask.sum()),positions_sha256=hashlib.sha256(record.tobytes()).hexdigest(),expectations_sha256=sha(p)))
assert regions[0]['triangles']==regions[1]['triangles']==old['meshes'][0].get('original_region_triangles',590829);assert regions[0]['positions_sha256']==regions[1]['positions_sha256']
(H/'current-region-proof.json').write_text(json.dumps(dict(result='COARSE_CONTROL_REGION_STILL_CURRENT',regions=regions,scope='Exact oriented triangle-position multiset in original coarse-study crop matches current source. This permits reuse of its decimated control as a shape diagnostic; not a full current material/normal/UV fidelity claim.'),indent=2)+'\n')
views=read(Q/'views.json');(H/'views.json').write_text(json.dumps(views,indent=2)+'\n')
print('Current high-resolution crop is unchanged; retained coarse control is valid for shape comparison.')
