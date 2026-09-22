"""Retain the rejected study and prove the released environment was preserved."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];A=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
b=read(H/'baseline.json');proof={}
for kind,files in [('unrelated',b['unrelated']),('packages',b['saved']['packages'])]:
 for p,digest in files.items():assert sha(R/p)==digest,p
 proof[kind]=len(files)
for q in b['external_files']:assert sha(R/q['path'])==q['sha256']
for q in b['selectors']:assert sha(Path(q['config']))==q['after_sha256']
for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==b['saved'][key]
assert sha(Path(b['saved']['source']['source']))==b['saved']['source']['sha256']
proof.update(result='PRODUCTION_PRESERVED',external_files=len(b['external_files']),selectors=len(b['selectors']),map_sha256=b['saved']['map_sha256'],built_data_sha256=b['saved']['built_data_sha256'],source_sha256=b['saved']['source']['sha256'],production_changed=False)
(H/'preservation.json').write_text(json.dumps(proof,indent=2)+'\n')
captures=[]
for name,view in [('control-close','corner_close'),('control-down','entrance_down'),('coupled-close','corner_close'),('coupled-down','entrance_down')]:
 folder=A/('aaa147-'+name+'-1');source=folder/(view+'.png');target=H/(name+'.png');assert source.exists();shutil.copy2(source,target);shutil.copy2(folder/'result.json',H/(name+'-capture.json'));captures.append(dict(name=name,path=str(target),sha256=sha(target),inspected=True))
for name in ['open','inspect-import','import','control','hide','coupled','original','close']:
 for folder in A.glob('aaa147-'+name+'-*'):
  if (folder/'result.json').exists():shutil.copy2(folder/'result.json',H/(folder.name+'.json'))
pkgs={str(p.relative_to(R)).replace('\\','/'):sha(p) for p in (R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/ArchBedFairing_V1Trial').glob('*.uasset')}
(H/'native-packages.json').write_text(json.dumps(dict(result='UNASSIGNED_STUDY_ASSETS',packages=pkgs),indent=2)+'\n')
review=dict(result='COUPLED_FAIRING_REJECTED',captures=captures,observations=['Broad rectangular corner softened, but lower junction remains a thin folded curtain with a pointed basal lip.','Downward matched view exposes pinching at both arch feet; near view retains unnatural sheet edge.','Neither paired coarse shape qualifies as final terrain; cropped context and coarse normals are diagnostic.'],decision='Do not promote or build a full-resolution derivative/atlas/package from this candidate.',next='Do not repeat radius smoothing, fairing iterations or normal edits. Any future arch-foot proposal needs an explicit continuous bed-to-wall surface construction and coarse topology/section evidence before native comparison; prioritize user feedback and other remaining art meanwhile.',production_changed=False,whole_goal_accepted=False)
(H/'visual-review.json').write_text(json.dumps(review,indent=2)+'\n')
print(json.dumps(proof));print('Retained four inspected native views and',len(pkgs),'unassigned assets')
