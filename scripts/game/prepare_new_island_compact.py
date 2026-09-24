"""Prepare the user's smaller enclosed-lagoon and natural-arch source revision."""
from pathlib import Path
import hashlib
import json

ROOT=Path(__file__).resolve().parents[2]
def main():
    out=ROOT/'scripts/game/new_island_massing_v6.json';assert not out.exists()
    p=json.loads((ROOT/'scripts/game/new_island_massing_v5.json').read_text())
    p.update(revision=6,source_directory='artifacts/islands/island_02/massing-v006',
             native_directory='/Game/SeaplaneVR/Islands/Island02/Massing_V6',
             actor_tag='island_02:massing_v6',geometry_module='new_island_massing_geometry_v6',stage='NI_D08_COMPACT_ARCH_SOURCE')
    p['compact']=dict(source_blend='artifacts/islands/island_02/massing-v005/DriftwoodCove_Massing.blend',
                      source_sha256='3d6ea2e59ea071ecfbbece08fdec498161ea005a080564716b6bae1d6ec294b6',
                      xy_scale=.32,height_scale=.42,pivot_y_m=237,retained_shore_z_m=2.4)
    p['arch']=dict(name='SM_Island02_EntranceArch',angular_steps=96,crown_lift_m=11,
                   aperture_half_width_m=14,aperture_side_height_m=5,aperture_roof_add_m=17,
                   aperture_bottom_m=-65,longitudinal_steps=32,aperture_curve_steps=48,
                   aperture_end_margin_m=8,aperture_roughness_m=.35)
    p['extra_meshes']=[p['arch']['name']]
    p['collision_origin_local_m']=[0,237*(1-.32),0]
    p['collision_heights_m']=[8,18,30]
    p['route_local_m']['taxi_waypoints']=[[0,-400,0],[0,-90,0],[0,125,0],[0,180,0]]
    p['depth_control_points_local_m']=[[0,y] for y in (-400,-350,-300,-250,-200,-150,-100,-50,0,30,45,60,75,90,105,125,145,165,185)]
    p['review_cameras_local_m']={
        'whole_island':dict(position=[225,-150,300],target=[0,160,25]),
        'lagoon_overhead':dict(position=[25,125,210],target=[0,169,0]),
        'offshore_approach':dict(position=[25,-155,32],target=[0,95,24]),
        'entrance_taxi':dict(position=[0,8,2.6],target=[0,170,15]),
        'arch_passage':dict(position=[0,71,2.6],target=[0,185,12]),
        'inner_wall':dict(position=[15,143,2],target=[0,239,23]),
        'jetty_float_height':dict(position=[-11,191,1.4],target=[0,211,1.1])}
    out.write_text(json.dumps(p,indent=2)+'\n')
    print(json.dumps(dict(result='COMPACT_ARCH_RECIPE_PREPARED',config=str(out),xy_scale=.32,aperture_width_m=28)))
if __name__=='__main__':main()
