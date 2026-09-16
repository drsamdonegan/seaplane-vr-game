"""Adapt complete retention to unchanged plants, compact shore and 52 qualified slots."""
from pathlib import Path
import ast,hashlib,json
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;OLD=H.with_name('massing-v034');Q=H.with_name('shoreline-cove-v001');REVIEW=H.with_name('shoreline-cove-v002')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def replace(s,a,b):
    assert s.count(a)==1,a;return s.replace(a,b)
m=read(H/'manifest.json');cp=read(H.with_name('canopy-v026')/'manifest.json');review=read(REVIEW/'qualification.json')
assert sha(Path(m['source']))==m['source_sha256'] and sha(Path(cp['source']))==cp['source_sha256'] and cp['changed_placement_ids']==[]
assert review['decision']=='RETAIN_QUALIFIED_COMPACT_SHORE_COVE'
for path,digest in review['pins'].items():assert sha(Path(path))==digest
pins=H/'integration-pins.json';assert not pins.exists()
pins.write_text(json.dumps(dict(terrain_source_sha256=m['source_sha256'],canopy_source_sha256=cp['source_sha256'],qualified_world_sha256=review['qualified_world_sha256'],runtime_review_sha256=sha(REVIEW/'qualification.json'),qualified_review_sha256=sha(Q/'visual-review.json')),indent=2)+'\n')
s=(OLD/'verify-qualified-shading.py').read_text().replace('lagoon-shape-v002','shoreline-cove-v001').replace('LagoonShape_V2','ShorelineCove_V1').replace('Massing_V34','Massing_V35').replace('len(rows)==14','len(rows)==16').replace('All14','All16').replace('all14','all16').replace('Other4 FBXs are unchanged V33 copies','Other2 FBXs are unchanged V34 copies')
ast.parse(s);(H/'verify-qualified-shading.py').write_text(s)
s=(OLD/'native-pilot.py').read_text()
s=s.replace('massing-v034','MASS_NEXT').replace('massing-v033','massing-v034').replace('MASS_NEXT','massing-v035')
s=s.replace('canopy-v025','CANOPY_NEXT').replace('canopy-v024','canopy-v025').replace('CANOPY_NEXT','canopy-v026')
s=s.replace('V34','V35').replace('c25','c26').replace('C25','C26').replace('_v34_','_v35_')
s=s.replace('8d20a618bda986aaa59fc121f7bc777ee2ab7151d3bc89c159e43918ada608f8','44979cc7a4d89646e0f89ff453a65d1c0e23273641f5a79d31f1cadd6477ce50')
s=replace(s,"QUALIFIED=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa04-shape-depth-check-1/world.json.gz')","QUALIFIED=SOURCE.parent/'shoreline-cove-v002/qualified-world.json.gz'")
s=s.replace('lagoon-shape-v002','shoreline-cove-v001').replace('LagoonShape_V2','ShorelineCove_V1')
s=replace(s,"len(plants['changed_placement_ids'])==703","plants['changed_placement_ids']==[]")
s=s.replace('QUALIFIED_SHAPE_DEPTH_EXACT_ON_V35','QUALIFIED_SHORE_COVE_DEPTH_EXACT_ON_V35').replace('assert len(targets)==6','assert len(targets)==52')
needle="""        if not qualified:
            water=read(SOURCE/'water-config.json')"""
add="""        if not qualified:
            rows=read(SOURCE.parent/'shoreline-cove-v001/material-inspection-v2.json')['rows']
            for row in rows:
                c=data['actors'][row['actor']]['components'][row['component']]
                original=s['before']['actors'][row['actor']]['components'][row['component']]
                want='/Game/SeaplaneVR/Islands/Island02/ShorelineCoveTransition_V2/MI_'+row['kind']+'.MI_'+row['kind']
                for field in ('materials','override_materials'):
                    assert c[field][row['slot']]==want;c[field][row['slot']]=original[field][row['slot']]
            water=read(SOURCE/'water-config.json')"""
s=replace(s,needle,add)
start=s.index("                    changes=set(plants['changed_placement_ids']);F=N.module('place_foliage_rollout')")
end=s.index("                    water=read(SOURCE/'water-config.json')",start)
s=s[:start]+"""                    shore=read(SOURCE/'shore-transition-config.json')
                    for row in shore['bindings']:
                        c=actor(row['mesh']).static_mesh_component
                        slots=[i for i,slot in enumerate(c.static_mesh.get_editor_property('static_materials')) if str(slot.material_slot_name)=='Island02_'+row['role']]
                        assert len(slots)==1;c.modify();c.set_material(slots[0],U.load_asset(shore['materials'][row['kind']]['material']))
"""+s[end:]
s=s.replace('Only18 mesh paths/tags,703poses and shared depth binding differ','Only18 mesh paths/tags,52shore roles and shared depth differ; all822plants exact')
s=s.replace('plant_moves=703','plant_moves=0').replace('RETAIN_QUALIFIED_LAGOON_SHAPE_CANOPY_DEPTH','RETAIN_QUALIFIED_COMPACT_SHORE_COVE')
s=s.replace('Retain the qualified asymmetric terrain,703plant poses and matching depth as complete V35/c26.','Retain compact low shore, all822unchanged plants, matching depth and52shore material roles as complete V35/c26.')
s=s.replace('Retain qualified asymmetric lagoon and fuller canopy','Retain qualified compact beach and connected shore')
ast.parse(s);(H/'native-pilot.py').write_text(s)
print(json.dumps(dict(result='V35_NATIVE_RETENTION_READY',terrain=m['source_sha256'],canopy=cp['source_sha256'],plants_changed=0,shore_roles=52)))
