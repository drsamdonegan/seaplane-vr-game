"""Keep verified tree lineage and readable continuation records with this new master."""
from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-20-weathered-stones'
prior=json.loads((H.with_name('twig-continuity-v001')/'saved-manifest.json').read_text());proof=json.loads((A/'preservation.json').read_text());assert proof['previous_source_and_tree_derivatives_exact']
for name in ('saved-candidate.json','saved-manifest.json'):
 p=H/name;r=json.loads(p.read_text());assert r['tree_source_sha256']==prior['tree_source_sha256'];assert 'tree_derivatives' not in r
 r['tree_derivatives']=prior['tree_derivatives'];r['tree_lineage_note']='Inherited unchanged TwigContinuity01 source/export derivatives, independently hashed by verify-preservation.py after native fresh reopen.';p.write_text(json.dumps(r,indent=2)+'\n')
replacements={'all593actors':'all 593 actors','retaining572triangles':'retaining 572 triangles','All1,162plants':'All 1,162 plants','Blender17688':'Blender 17688','SHAbaee':'SHA baee','7,910other':'7,910 other',';172,512stone':'; 172,512 stone','error0.35412degrees':'error 0.35412 degrees','and3/21/40of43motion':'and 3/21/40 of 43 motion','Author412':'Author 412','fresh16276':'fresh 16276','Map13388':'Map 13388','BuiltData148e':'BuiltData 148e','BuildCookRun253.97s':'BuildCookRun 253.97 s','PackageSHA':'Package SHA','Packaged600-frame':'Packaged 600-frame','stone_close5.2449ms':'stone_close 5.2449 ms','reef_close5.6474ms':'reef_close 5.6474 ms','beach_to_water10.8759ms':'beach_to_water 10.8759 ms','foliage12.1262ms':'foliage 12.1262 ms','153protected':'153 protected','Evidence185raw':'Evidence 185 raw',',12actually-viewed':', 12 actually viewed','package1':'package 1','Build2':'Build 2','retain572':'retain 572','All599':'All 599','cover172,512stone':'cover 172,512 stone','all7,910other':'all 7,910 other','below0.355degrees':'below 0.355 degrees','All593actors':'All 593 actors','and1,162plants':'and 1,162 plants','Unreal412':'Unreal 412','editor16276':'editor 16276','MapSHA':'Map SHA','BuiltDataSHA':'BuiltData SHA','frames3/21/40 of43':'frames 3/21/40 of 43','exit0':'exit 0','has600verified':'has 600 verified','at1600x900':'at 1600x900','or90Hz':'or 90 Hz','or8000/9876listeners':'or 8000/9876 listeners','185raw':'185 raw','and12actually-viewed':'and 12 actually viewed','termination202':'termination 202','error is0.35412degrees':'error is 0.35412 degrees','remain572':'remain 572','complete593-actor':'complete 593-actor','author412':'author 412','43 captured frames (3/21/40)':'43 captured frames (3/21/40)'}
for p in (H/'AUTHORING.md',A/'README.md',R/'docs/goals/GAME-STATE.md'):
 text=p.read_text()
 if p.name=='GAME-STATE.md':start=text.index('**Current AAA-36');end=text.index('**Previous AAA-35',start);prefix,suffix=text[:start],text[end:];text=text[start:end]
 else:prefix=suffix=''
 for a,b in replacements.items():text=text.replace(a,b)
 p.write_text(prefix+text+suffix)
print('Verified tree lineage retained; current records formatted')
