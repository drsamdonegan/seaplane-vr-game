"""Adapt the checked full retention workflow to the qualified shape/poses/depth."""
from pathlib import Path
import ast,hashlib,json
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');HERE=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
terrain=read(HERE/'manifest.json');canopy=read(HERE.with_name('canopy-v025')/'manifest.json')
assert sha(Path(terrain['source']))==terrain['source_sha256']=='0b9b34374a3cd55b82ebd79cf32c73e2cb50e82177f3f73c2e2db6645972b9ec'
assert sha(Path(canopy['source']))==canopy['source_sha256']
review=read(HERE.with_name('lagoon-shape-depth-v001')/'visual-review.json');qualified=Path(review['qualified_world'])
assert sha(qualified)==review['qualified_world_sha256']
pins=HERE/'integration-pins.json';assert not pins.exists()
pins.write_text(json.dumps(dict(terrain_source_sha256=terrain['source_sha256'],canopy_source_sha256=canopy['source_sha256'],qualified_world_sha256=sha(qualified),qualified_review_sha256=sha(HERE.with_name('lagoon-shape-v002')/'visual-review.json'),matching_depth_review_sha256=sha(HERE.with_name('lagoon-shape-depth-v001')/'visual-review.json')),indent=2)+'\n')
s=(HERE.with_name('massing-v033')/'verify-qualified-shading.py').read_text()
s='"""Exact oriented native attributes against all14 qualified meshes."""\nimport hashlib,struct,json\nfrom pathlib import Path\n'+s[s.index('def fingerprint('):s.index('\ndef verify(')]
s+='''
def verify(N):
    q=json.loads((Path(__file__).parent.with_name('lagoon-shape-v002')/'export-manifest.json').read_text())
    rows=[]
    for row in q['meshes']:
        old=N.U.load_asset('/Game/SeaplaneVR/Islands/Island02/LagoonShape_V2/'+row['native_name'])
        new=N.U.load_asset('/Game/SeaplaneVR/Islands/Island02/Massing_V34/'+row['name'])
        assert old and new
        a=fingerprint(N,old);b=fingerprint(N,new)
        assert a==b,dict(name=row['name'],qualified=a,canonical=b)
        rows.append(dict(mesh=new.get_path_name(),qualified=old.get_path_name(),bit_exact=True,sections=b))
    assert len(rows)==14
    return dict(result='QUALIFIED_NATIVE_SHADING_EXACT',meshes=rows,scope='All14 modified meshes have bit-exact oriented positions/normals/UV0/tangents/handedness. Other4 FBXs are unchanged V33 copies.')
inspect=verify
'''
ast.parse(s);(HERE/'verify-qualified-shading.py').write_text(s)
s=(HERE.with_name('massing-v033')/'native-pilot.py').read_text()
s=s.replace('massing-v033','massing-v034').replace('massing-v032','massing-v033').replace('canopy-v024','canopy-v025').replace('canopy-v023','canopy-v024').replace('V33','V34').replace('c24','c25').replace('C24','C25').replace('_v33_','_v34_')
s=s.replace('db8db7491f01c1b7de67e9d9ea932b27ef776a9b0714d76a3cc3053ebfe2ca1a','8d20a618bda986aaa59fc121f7bc777ee2ab7151d3bc89c159e43918ada608f8')
s=s.replace('aaa02-face3-apply-1/world-preview.json.gz','aaa04-shape-depth-check-1/world.json.gz')
s=s.replace("plants['changed_placement_ids']==[]","len(plants['changed_placement_ids'])==703")
s=s.replace("'a180d643a1035dace9a59c25f3e4224af1d3c1e3374432fb9662de99d9fcb2c1'","read(SOURCE/'integration-pins.json')['terrain_source_sha256']")
s=s.replace('QUALIFIED_INNER_DEPTH_EXACT_ON_V34','QUALIFIED_SHAPE_DEPTH_EXACT_ON_V34')
s=s.replace('inner-face-v003','lagoon-shape-v002')
s=s.replace("'VIEW_ARCH','HOME_VIEW'","'VIEW_ARCH','VIEW_WIDE','HOME_VIEW'")
s=s.replace("'VIEW_ARCH':'arch_passage'","'VIEW_ARCH':'arch_passage','VIEW_WIDE':'whole_lagoon'")
start=s.index('    def normalize(');end=s.index('    def full_check(',start)
s=s[:start]+'''    def normalize(world,qualified=False):
        data=copy.deepcopy(world);s=getattr(U,STATE,None)
        changed={r['name']:r['native_name'] for r in read(SOURCE.parent/'lagoon-shape-v002/export-manifest.json')['meshes']}
        for key,a in data['actors'].items():
            name=a['label'].removeprefix('Island02_')
            if name in names:
                assert a['tags']==['island_02',p['actor_tag']];a['tags']=['island_02',old['actor_tag']]
                for c in a['components'].values():
                    if c.get('mesh')==path(dest,name):
                        c['mesh']=path('/Game/SeaplaneVR/Islands/Island02/LagoonShape_V2',changed[name]) if qualified and name in changed else path(old['native_directory'],name)
            if not qualified:
                for component,c in a['components'].items():
                    if component in s['plant_components']:
                        original=s['before']['actors'][key]['components'][component]
                        for index in s['plant_components'][component]:c['instance_local_transforms'][index]=original['instance_local_transforms'][index]
                        c['instance_transforms_sha256']=V.C.digest(c['instance_local_transforms'])
        if not qualified:
            water=read(SOURCE/'water-config.json');component=water['component'];key=component.rsplit('.',1)[0]
            original=s['before']['actors'][key]['components'][component];c=data['actors'][key]['components'][component]
            baseline=read(SOURCE/'new_island_water.json.before')
            for field in ('materials','override_materials'):
                assert c[field]==[W.full(water['candidate_material'])] and original[field]==[W.full(baseline['candidate_material'])]
                c[field]=original[field]
        return data
'''+s[end:]
s=s.replace("[('shore-transition-config.json','new_island_shore_transition.json'),('water-shore-config.json','new_island_water_shore.json')]","[('shore-transition-config.json','new_island_shore_transition.json'),('water-shore-config.json','new_island_water_shore.json'),('water-config.json','new_island_water.json')]")
s=s.replace("checked=False,originals=selectors()","checked=False,originals=selectors(),plant_components={}")
s=s.replace("'Retain qualified interrupted inner limestone'","'Retain qualified asymmetric lagoon and fuller canopy'")
needle="                activate();V.C.equal(normalize(observe()),s['before'],'Only18 canonical mesh paths/tags differ')"
assert needle in s
s=s.replace(needle,'''                    changes=set(plants['changed_placement_ids']);F=N.module('place_foliage_rollout')
                    for tree_actor in C.actors(N):
                        name=tree_actor.get_actor_label().removeprefix('Island02_Canopy_');component=F.live_hism(tree_actor)
                        expected=[r for r in plants['placements'] if r['prototype']==name];indices=[]
                        for index,row in enumerate(expected):
                            if row['id'] in changes:
                                assert component.update_instance_transform(index,C.transform(N,p,row),True,True,True);indices.append(index)
                        if indices:s['plant_components'][component.get_path_name()]=indices
                    water=read(SOURCE/'water-config.json');sea=U.load_object(None,water['component'])
                    assert sea.get_material(0).get_path_name()==W.full(read(SOURCE/'new_island_water.json.before')['candidate_material'])
                    sea.modify();sea.set_material(0,U.load_asset(water['candidate_material']))
                activate();V.C.equal(normalize(observe()),s['before'],'Only18 mesh paths/tags,703poses and shared depth binding differ')''')
s=s.replace('plant_moves=0','plant_moves=703')
s=s.replace('RETAIN_QUALIFIED_INNER_FRAGMENTS','RETAIN_QUALIFIED_LAGOON_SHAPE_CANOPY_DEPTH')
s=s.replace('Retain the reviewed inner limestone as complete V34/c25 with unchanged water/plant assets.','Retain the qualified asymmetric terrain,703plant poses and matching depth as complete V34/c25.')
ast.parse(s);(HERE/'native-pilot.py').write_text(s)
print(json.dumps(dict(result='V34_NATIVE_HELPER_READY',terrain=terrain['source_sha256'],canopy=canopy['source_sha256'])))
