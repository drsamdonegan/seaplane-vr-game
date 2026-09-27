"""Prepare a bounded beach-side source revision from the inspected H202 source."""
from pathlib import Path
import hashlib, json, shutil
import numpy as np

R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('home-lagoon-geology-v002')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert not (H/'before.json').exists()
before=read(P/'before.json');saved=read(P/'saved-manifest.json');delivery=read(P/'delivery.json')
for path,digest in saved['packages'].items():assert sha(R/path)==digest
for path,digest in before['files'].items():
    if path.endswith('.umap'):digest=saved['map_sha256']
    elif path=='tools/psvr2/.local/machine.json':digest=delivery['selectors'][0]['sha256']
    assert sha(R/path)==digest,path
    before['files'][path]=digest
before['previous_progress']='a0ea90b9f';before['scope']='Beach02A limestone and shared physical backing only; no flight testing.'
(H/'before.json').write_text(json.dumps(before,indent=2),encoding='utf-8')
files=['SM_CliffStructure_02A-source.npz','backing-source.npz','.gitattributes','.gitignore','dispatcher.before.py']
for file in files:shutil.copyfile(P/file,H/file)
c=read(P/'config.json');c['intent']='Finer beach-side limestone with original crest preserved, plus properly joined physical backing.'
c['walls']=c['walls'][:1];c['upper_limit_m']=38.0
(H/'config.json').write_text(json.dumps(c,indent=2),encoding='utf-8')
code=(P/'author.py').read_text(encoding='utf-8').replace('HomeLagoonFourWalls.blend','HomeLagoonBeach.blend').replace("ov[:,2].max()-C['upper_margin_m']","C['upper_limit_m']").replace("'HomeLagoon_'+key+'_02'","'HomeLagoon_'+key+'_03'")
(H/'author.py').write_text(code,encoding='utf-8')
# Compare exact vertex correspondence before choosing a collision integration method.
a=np.load(H/'SM_CliffStructure_02A-source.npz');b=np.load(H/'backing-source.npz')
av=a['vertices'];bv=b['vertices'];af=a['triangles'];bf=b['triangles']
allv=np.r_[np.round(av,5),np.round(bv,5)];_,inv=np.unique(allv,axis=0,return_inverse=True)
shared=np.isin(inv[len(av):],inv[:len(av)])
report=dict(visible_vertices=len(av),backing_vertices=len(bv),exact_backing_vertices_on_visible=int(shared.sum()),backing_faces_all_vertices_on_visible=int(shared[bf].all(1).sum()),visible_bounds=[av.min(0).tolist(),av.max(0).tolist()],backing_bounds=[bv.min(0).tolist(),bv.max(0).tolist()],source_hashes={f:sha(H/f) for f in files[:2]})
(H/'input-inspection.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report))
