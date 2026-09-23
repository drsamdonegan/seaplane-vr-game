from pathlib import Path
import json,gzip,copy
H=Path(__file__).parent;P=H.with_name('beach-delivery-v001')
def world(p):return json.loads(gzip.decompress((p/'production-world.json.gz').read_bytes()))
old=world(P);new=world(H);expected=copy.deepcopy(old);q=json.loads((H/'Coverage01.json').read_text());ap,actor=next((p,a) for p,a in expected['actors'].items() if a['label']=='Island02_Continuous69_Diagnostic');cp,c=next((p,c) for p,c in actor['components'].items() if c.get('mesh'))
for key in ('materials','override_materials'):
 for slot in (0,):c[key][slot]=q['material']
assert new==expected
prior=json.loads((P/'production-manifest.json').read_text());current=json.loads((H/'production-manifest.json').read_text())
for key in ('water','water_graph_signature','built_data','built_data_sha256','source','mesh','canopy_meshes'):assert prior[key]==current[key],key
r=dict(result='ONLY_CLIFF_SLOT_ZERO_CHANGED',actor=ap,component=cp,slots=[0],all_other_world_fields_exact=True,actors=len(new['actors']),signature=q['signature'],geometry_collision_light_water_home_jetty_unchanged=True,whole_goal_accepted=False)
(H/'world-diff.json').write_text(json.dumps(r,indent=2)+'\n');print(r['result'])
