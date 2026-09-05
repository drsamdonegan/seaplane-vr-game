"""Bind retained lower-LOD source and exact payloads for later Unreal MCP import."""
from pathlib import Path
import hashlib,json
import numpy as np
HERE=Path(__file__).resolve().parent;OUT=HERE/'cycle-2';SOURCE=HERE.parent/'2026-09-05-navigation-foliage'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):return json.loads(Path(p).read_text())
def write(p,v):
    p=Path(p);assert not p.exists();p.write_text(json.dumps(v,indent=2)+'\n')
def main():
    placement=load(SOURCE/'runtime-profile.json');assert sha(SOURCE/'runtime-profile.json')=='04af09063cc57c1de7de95e0381dd1d598ad003a919c9ae85eead6797ba943e1'
    assert sha(SOURCE/placement['source_blend'])==placement['source_blend_sha256']
    saved=load(OUT/'saved-readback.json');proof=load(OUT/'export-verification.json');measure=load(OUT/'silhouette-measurement.json')
    assert proof['status']=='PASS_PERSISTED_LOD_EXPORTS_ONLY' and proof['files']==63 and len(proof['negative_controls_rejected'])==8
    assert proof['saved_readback_sha256']==sha(OUT/'saved-readback.json')==measure['source_saved_readback_sha256']
    assert sha(OUT/saved['blend'])==saved['blend_sha256']
    exports={load(p)['object']:load(p) for p in (OUT/'exports').glob('*.json')};native={(r['prototype'],r['lod']):r for r in proof['rows']};prototypes=[]
    inventory={r['id']:r for r in load(SOURCE/'prototype-inventory.json')['prototypes']}
    for batch in placement['batches']:
        name=batch['prototype_id'];original=inventory[name];assert sha(original['uasset_file'])==batch['mesh_sha256'];lods=[]
        source_array=OUT/(name+'_LOD0.npz');arrays=np.load(source_array);minimum=arrays['vertices'].min(0);maximum=arrays['vertices'].max(0)
        for row in sorted((r for r in saved['records'] if r['prototype']==name),key=lambda r:r['lod']):
            e=exports[row['object']];n=native[(name,row['lod'])];assert e['fbx_sha256']==n['fbx_sha256']==sha(OUT/e['fbx'])
            assert sha(OUT/row['array_file'])==row['array_sha256'] and sha(OUT/n['serialized_arrays'])==n['serialized_arrays_sha256']
            minimum=np.minimum(minimum,row['bounds_m'][0]);maximum=np.maximum(maximum,row['bounds_m'][1])
            lods.append({'lod':row['lod'],'fbx':'cycle-2/'+e['fbx'],'fbx_sha256':e['fbx_sha256'],'canonical_model_geometry':name,'model_transform':'identity',
                'source_arrays':'cycle-2/'+row['array_file'],'source_arrays_sha256':row['array_sha256'],'serialized_arrays':'cycle-2/'+n['serialized_arrays'],
                'serialized_arrays_sha256':n['serialized_arrays_sha256'],'triangles':row['triangles'],'material_slots':row['material_slots'],'used_material_slots':row['used_slots'],
                'bounds_unreal_cm':n['bounds_unreal_cm'],'source_aabb_outward_drift_m':row['source_aabb_outward_drift_m'],'uv_channels':0,'collision':None,'nanite':False})
        assert len(lods)==3
        prototypes.append({'id':name,'existing_native_mesh':batch['mesh'],'existing_package_sha256_before_lod_import':batch['mesh_sha256'],
            'placement_batch_id':batch['id'],'placement_count':batch['count'],'source_lod0_arrays':'cycle-2/'+source_array.name,'source_lod0_arrays_sha256':sha(source_array),
            'lod0_triangles':batch['triangles_per_instance'],'material_mapping':batch['material_mapping'],'scale':[1,1,1],
            'all_lod_union_bounds_source_m':[minimum.tolist(),maximum.tolist()],
            'all_lod_union_bounds_unreal_cm':[[float(minimum[0]*100),float(-maximum[1]*100),float(minimum[2]*100)],[float(maximum[0]*100),float(-minimum[1]*100),float(maximum[2]*100)]],
            'lods':lods})
    reviews=[]
    for angle in (0,45):
        r=load(OUT/('grid-'+str(angle)+'.json'));assert sha(OUT/r['image'])==r['image_sha256'] and sha(OUT/r['review_blend'])==r['review_blend_sha256'];reviews.append({'image':'cycle-2/'+r['image'],'sha256':r['image_sha256'],'inspected':True})
    profile={'schema':1,'profile_id':'retained-navigation-foliage-lods-v1','status':'RETAINED_SOURCE_LOD_CANDIDATE','acceptance_eligible':False,'selected_cycle':2,
        'source_blend':'cycle-2/'+saved['blend'],'source_blend_sha256':saved['blend_sha256'],'placement_profile':'../2026-09-05-navigation-foliage/runtime-profile.json',
        'placement_profile_sha256':sha(SOURCE/'runtime-profile.json'),'placement_blend_sha256':placement['source_blend_sha256'],
        'verification':'cycle-2/export-verification.json','verification_sha256':sha(OUT/'export-verification.json'),
        'silhouette_measurement':'cycle-2/silhouette-measurement.json','silhouette_measurement_sha256':sha(OUT/'silhouette-measurement.json'),
        'prototype_count':21,'lower_lod_fbx_count':63,'prototypes':prototypes,'reviews':reviews,
        'lod0_policy':'No LOD0 FBX delivered or reexported. Preserve exact current LOD0 geometry/material data; use a reviewed native derivative and leave the pinned original packages unchanged.',
        'import_space':'FBX vertices are source-local cm, X forward/Y left/Z up; reflect Y exactly once for Unreal. No100x conversion, actor offset or prototype scaling at import.',
        'fbx_header_axes':proof['rows'][0]['axes'],'fbx_unit_scale_factor':'float32-derived1.0 within1e-6','runtime_collision':'NoCollision; lower LODs contain no UCX or collision mesh',
        'triangle_instances_by_uniform_lod':{'0':placement['full_lod0_triangle_instances'],**saved['triangle_instances_if_all_at_one_lod']},
        'used_material_sections_by_uniform_lod':{'0':placement['source_material_sections_sum'],**{str(i):sum(r['used_material_sections'] for r in proof['rows'] if r['lod']==i) for i in (1,2,3)}},
        'maximum_lod1_outward_bound_drift_m':max(r['source_aabb_outward_drift_m'] for r in saved['records']),
        'runtime_requirements':['Read back all imported LOD vertices/normals/material sections against the supplied actual serialized arrays','Verify native bounds contain the all-LOD union; preserved collapse LOD1 can extend up to5.46cm beyondLOD0','Configure and measure LOD switching/culling in the actual scene; source triangle sums are not drawcalls or frame time','LOD3 grouped hulls are far-only candidates: internal gaps fill and close-up surfaces are blocky; begin review at<=1percent projected screen size','No billboard accepted. Distant fade/cull and stereo motion/transition checks remain required; do not promote source proof to VR acceptance']}
    write(HERE/'runtime-profile.json',profile)
    bindings=[]
    for path in sorted(HERE.rglob('*')):
        if not path.is_file() or '__pycache__' in path.parts or path.name=='artifact-bindings.json':continue
        bindings.append({'path':path.relative_to(HERE).as_posix(),'bytes':path.stat().st_size,'sha256':sha(path)})
    write(HERE/'artifact-bindings.json',{'schema':1,'files':bindings,'file_count':len(bindings),'total_bytes':sum(r['bytes'] for r in bindings)})
    print(json.dumps({'profile_sha256':sha(HERE/'runtime-profile.json'),'bindings_sha256':sha(HERE/'artifact-bindings.json'),'files':len(bindings),'bytes':sum(r['bytes'] for r in bindings)}))
if __name__=='__main__':main()
