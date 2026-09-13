"""Prepare a versioned island-only canopy recipe from inspected native/source facts."""
from pathlib import Path
import hashlib
import json

ROOT=Path(__file__).resolve().parents[2]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    out=ROOT/'scripts/game/new_island_canopy.json'
    assert not out.exists(),'Keep the existing canopy recipe'
    inspected=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa05-canopy-inspect-1')
    assert read(inspected/'result.json')['result']=='CANOPY_INSPECT_PASS'
    meshes=read(inspected/'meshes.json');groups=read(inspected/'groups.json')
    contract=ROOT/'docs/audits/2026-09-05-navigation-foliage-native-plan/native-contract.json'
    assert sha(contract)=='8f6f37e54a2f49141164ec57b94a68dd667d16fb6ebd6ada723b19752ecb6150'
    source=ROOT/'artifacts/environment/canopy-normals-v1/cycle-2/Canopy_Normals.blend'
    assert sha(source)==read(source.with_name('author.json'))['saved_blend_sha256']
    rows=[]
    for r in read(contract)['prototypes']:
        name=r['prototype'];path='/Game/SeaplaneVR/Island/CanopyNormals_V1/'+name+'.'+name
        matches=[g for g in groups if g['mesh']==path]
        assert len(matches)==1 and len(meshes[path]['triangles'])==4
        actual=meshes[path]['bounds_cm'];expected=r['all_lod_union_bounds_unreal_cm']
        assert max(abs(actual[i][j]-expected[i][j]) for i in range(2) for j in range(3))<.02
        asset=ROOT/'unreal/SeaplaneVR/Content'/('SeaplaneVR/Island/CanopyNormals_V1/'+name+'.uasset')
        rows.append(dict(name=name,mesh=path,mesh_sha256=sha(asset),bounds_cm=expected,
                         triangles=meshes[path]['triangles'],screen_sizes=meshes[path]['screen_sizes'],
                         materials=matches[0]['materials']))
    materials={m:dict(name='MI_Island02_'+m.rsplit('.',1)[-1].removeprefix('MI_'),
                      sha256=sha(ROOT/'unreal/SeaplaneVR/Content'/(m.split('.')[0][6:]+'.uasset')))
               for r in rows for m in r['materials']}
    p=dict(feature_id='island_02',revision=1,actor_tag='island_02:canopy_v1',
           source_directory='artifacts/islands/island_02/canopy-v001',blend_name='DriftwoodCove_Canopy.blend',
           terrain_config='new_island_massing_v5.json',terrain_sha256='3d6ea2e59ea071ecfbbece08fdec498161ea005a080564716b6bae1d6ec294b6',
           tree_source=source.relative_to(ROOT).as_posix(),tree_source_sha256=sha(source),
           inspection=str(inspected),native_directory='/Game/SeaplaneVR/Islands/Island02/Canopy_V1',
           actor_class=matches[0]['actor_class'],prototypes=rows,materials=materials,
           distribution=dict(seed=13052026,candidates=50000,extent_m=460,maximum_plants=6000,
                             tree_height_m=[9,17],small_height_m=[2.5,5.5],width_factor=[1.05,1.28],
                             minimum_height_m=30,minimum_normal_z=.62,root_sink_m=.12,
                             maximum_root_relief_m=.75,spacing_factor=.64,opening_threshold=.28),
           runtime=dict(instancing_seed=13052026,cast_shadow=True,start_cull_distance_cm=0,end_cull_distance_cm=450000),
           protected_prisms_m=[dict(name='external_landing_and_escape',low=[-50,-1404,-6],high=[50,-396,180]),
                               dict(name='entrance_taxi',low=[-16,-404,-6],high=[41,155,30]),
                               dict(name='jetty_berth_and_shore',low=[-35,160,-6],high=[35,250,30])],
           intent='First dense wooded-rim composition, varied crown sizes and exposed rock openings. Reuse inspected four-LOD source with island-only material instances; assess fine foliage separately in real views.')
    out.write_text(json.dumps(p,indent=2)+'\n')
    print(json.dumps(dict(result='CANOPY_RECIPE_PREPARED',prototypes=len(rows),materials=len(materials),config=str(out))))

if __name__=='__main__':main()
