"""Freeze measured source handoff and exact file payloads; no Blender or Unreal calls."""
from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def load(path):return json.loads(Path(path).read_text())
def pin(path,expected):
    assert sha(path)==expected,str(path)
    return {'path':str(path),'sha256':expected}
def main():
    assert not (HERE/'candidate.json').exists() and not (HERE/'artifact-bindings.json').exists()
    p=load(HERE/'runtime-profile.json');v=load(HERE/'placement-verification.json');c=load(HERE/'placement-config.json');inv=load(HERE/'prototype-inventory.json')
    assert v['status']=='PASS_SAVED_SOURCE_PLACEMENT_ONLY' and v['runtime_profile_sha256']==sha(HERE/'runtime-profile.json')
    assert p['instance_count']==18367 and p['prototype_variants_used']==21 and p['full_lod0_triangle_instances']==98803764
    pin(HERE/p['source_blend'],p['source_blend_sha256']);pin(HERE/p['persisted_instances'],p['persisted_instances_sha256'])
    pin(HERE/'planned-placements.json',p['planned_placements_sha256']);pin(HERE/'compose_scene.py',p['composer_sha256'])
    pin(HERE/'placement-config.json',p['config_sha256']);pin(HERE/'prototype-inventory.json',p['prototype_inventory_sha256'])
    frozen=[pin((HERE/c['navigation_bundle'])/'Island_Navigable_Runtime.blend',c['navigation_blend_sha256']),
        pin((HERE/c['navigation_bundle'])/'runtime-profile.json',c['navigation_profile_sha256']),
        pin(Path(c['foliage_bundle'])/'foliage_meshes/Foliage_Sources.fbx',c['foliage_fbx_sha256'])]
    for row in inv['prototypes']:
        pin(row['uasset_file'],row['uasset_sha256']);pin(HERE/row['array_file'],row['array_sha256'])
    for row in p['batches']:pin(HERE/row['csv'],row['csv_sha256'])
    for row in p['material_packages'].values():pin(row['file'],row['sha256'])
    assert len(list((HERE/'reviews').glob('*.png')))==3
    reviews=[]
    for name in ('aerial-corrected','lagoon'):
        r=load(HERE/'reviews'/(name+'.json'));pin(HERE/'reviews'/r['image'],r['image_sha256']);pin(HERE/'reviews'/r['review_scene'],r['review_scene_sha256'])
        assert r['source_blend_sha256']==p['source_blend_sha256'] and r['aircraft']['source_vertices_max_error_cm']==0
        frozen.append(pin(HERE.parent/'2026-09-05-aircraft-boarding-source/candidate-v2/S21_RuntimeBoarding.blend',r['aircraft']['source_blend_sha256']))
        reviews.append({'image':'reviews/'+r['image'],'sha256':r['image_sha256'],'inspected':True,'scope':'source composition only'})
    candidate={'schema':1,'status':'RETAINED_SOURCE_PLACEMENT_CANDIDATE','acceptance_eligible':False,
        'source_blend':p['source_blend'],'source_blend_sha256':p['source_blend_sha256'],'runtime_profile':'runtime-profile.json','runtime_profile_sha256':sha(HERE/'runtime-profile.json'),
        'verification':'placement-verification.json','verification_sha256':sha(HERE/'placement-verification.json'),'instances':18367,'prototype_batches':21,
        'all_instance_scales':[1,1,1],'full_lod0_triangle_instances':98803764,'material_sections_sum':63,'draw_calls_measured':False,
        'reviews':reviews,'invalid_review':'reviews/aerial.png','render_count_including_invalid':3,'placement_iterations':1,
        'frozen_external_inputs_rechecked':frozen,'limits':['Coarse retained prototypes and gaps between crowns still fail reference-quality canopy','Single-LOD cost requires separate LOD/cull authoring and native VR performance proof','Source grounding/reservation checks only; no runtime or headset acceptance','Preview shaders are authored recipe approximations; no G or Unreal changes']}
    (HERE/'candidate.json').write_text(json.dumps(candidate,indent=2)+'\n')
    files=[]
    for path in sorted(HERE.rglob('*')):
        if not path.is_file() or '__pycache__' in path.parts or path.name=='artifact-bindings.json':continue
        files.append({'path':path.relative_to(HERE).as_posix(),'bytes':path.stat().st_size,'sha256':sha(path)})
    bindings={'schema':1,'files':files,'file_count':len(files),'total_bytes':sum(x['bytes'] for x in files)}
    (HERE/'artifact-bindings.json').write_text(json.dumps(bindings,indent=2)+'\n')
    print(json.dumps({'candidate_sha256':sha(HERE/'candidate.json'),'bindings_sha256':sha(HERE/'artifact-bindings.json'),'file_count':len(files),'total_bytes':bindings['total_bytes']}))
if __name__=='__main__':main()
