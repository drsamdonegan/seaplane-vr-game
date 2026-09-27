"""Prepare the serial one-wall/shared-backing native integration helper."""
from pathlib import Path
import json,math,shutil
H=Path(__file__).parent;P=H.with_name('home-lagoon-geology-v002')
backing=H/'Backing';backing.mkdir(exist_ok=True)
shutil.copyfile(H/'backing-export.json',backing/'export.json')
rows=json.loads((H/'backing-rays.json').read_text());selected=rows[::211]
for angle in [0,20,40,50,60,70,80,88,91]:
    for height in [-30,.3,2.5,3,15,30,37.5,39,42,45]:
        selected.append(min(rows,key=lambda r:abs(r['angle']-angle)*2+abs(r['height']-height)))
rays=[];seen=set()
def native(p):return [p[0]*100,-9025-p[1]*100,p[2]*100]
for row in selected:
    key=(row['angle'],row['height'])
    if key in seen:continue
    seen.add(key);a=math.radians(row['angle']);z=row['height'];r=row['backing_after']
    rays.append(dict(start_cm=native([0,52.5,z]),end_cm=native([250*math.cos(a),52.5+250*math.sin(a),z]),expected_cm=native([r*math.cos(a),52.5+r*math.sin(a),z])))
(backing/'contact-rays.json').write_text(json.dumps(rays,indent=2),encoding='utf-8')
code=(P/'native.py').read_text(encoding='utf-8')
code=code.replace("KEY='_aaa202_lagoon'","KEY='_aaa203_beach'").replace('HomeLagoonGeology_V2','HomeLagoonGeology_V3')
code=code.replace("DELIVERY=['Rear03','East01','West04']","DELIVERY=['Beach02A','Backing']")
code=code.replace("NAMES=['SM_CliffStructure_02A','SM_CliffMass_Rear03','SM_CliffMass_01','SM_CliffMass_04']","NAMES=['SM_CliffStructure_02A','NavRuntime_COLV_SM_NAV_InteriorCliff_02']")
code=code.replace("H.with_name('home-lagoon-geology-v001')/'world-after.json.gz'","H.with_name('home-lagoon-geology-v002')/'world-after.json.gz'")
code=code.replace('assert len(targets)==4','assert len(targets)==2')
code=code.replace("for t in targets:t['key']=next(w['key'] for w in read(H/'config.json')['walls'] if w['label']==t['label'])", "for t in targets:t['key']='Beach02A' if t['label']=='SM_CliffStructure_02A' else 'Backing'")
code=code.replace('assert count==9','assert count==3').replace('nine mesh/scale bindings','three mesh/scale bindings').replace('beach02A_unchanged=True','beach02A_and_shared_backing_only=True')
code=code.replace("assert mesh.get_num_lods()==5","assert mesh.get_num_lods()==(1 if t['key']=='Backing' else 5)")
code=code.replace("if row['label']==t['label']:continue","if t['key']!='Backing' and row['label']==t['label']:continue")
# Display only the visible Beach02A wall; the backing stays hidden during review.
start=code.index("    elif mode=='SHOW':");end=code.index("    elif mode.startswith('LOD_'):",start)
part=code[start:end].replace("if t['key'] not in DELIVERY:continue","if t['key']!='Beach02A':continue").replace('UNSAVED_THREE_WALL_SCENERY_PREVIEW','UNSAVED_BEACH_WALL_SCENERY_PREVIEW')
code=code[:start]+part+code[end:]
code=code.replace('THREE_REVIEWED_WALLS_AND_CONTACTS_APPLIED','BEACH_WALL_AND_SHARED_BACKING_APPLIED').replace('THREE_LAGOON_WALLS_SAVED_AND_REOPENED_EXACT','BEACH_WALL_AND_BACKING_SAVED_AND_REOPENED_EXACT')
code=code.replace("source_blends={'HomeLagoonFourWalls.blend':N.sha(H/'HomeLagoonFourWalls.blend')}","source_blends={name:N.sha(H/name) for name in ['HomeLagoonBeach.blend','HomeLagoonBacking.blend']}")
code=code.replace('CURRENT_677ACTOR_WORLD_AND_FOUR_WALLS_INSPECTED','CURRENT_WORLD_BEACH_AND_SHARED_BACKING_INSPECTED')
(H/'native.py').write_text(code,encoding='utf-8')
for file in ['capture.py','launch-editor.ps1']:
    text=(P/file).read_text(encoding='utf-8').replace('HOME_LAGOON2_','HOME_LAGOON3_').replace('aaa202-','aaa203-')
    (H/file).write_text(text,encoding='utf-8')
print('Prepared native integration and',len(rays),'backing contact rays.')
