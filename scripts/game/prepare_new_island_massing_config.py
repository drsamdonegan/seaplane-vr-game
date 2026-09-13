"""Create the declared first massing config once; does not edit source/native scenes."""
from pathlib import Path
import json
import argparse

parser=argparse.ArgumentParser();parser.add_argument('--revision',type=int,choices=(1,2),default=1);args=parser.parse_args()

ROOT = Path(__file__).resolve().parents[2]
p = json.loads((ROOT/'scripts/game/new_island.json').read_text())
p.update(revision=1, stage='AAA02_MASSING_REVIEW', source_directory='artifacts/islands/island_02/massing-v001',
         native_directory='/Game/SeaplaneVR/Islands/Island02/Massing_V1', geometry_module='new_island_massing_geometry',
         source_result='MASSING_SOURCE_PASS', blend_name='DriftwoodCove_Massing.blend', actor_tag='island_02:massing_v1')
p['massing'] = dict(
    height_knots_deg_m=[[-68,60],[-48,81],[-22,74],[2,88],[24,103],[48,91],[65,80],[90,96],[115,125],[132,157],[148,140],[167,101],[187,114],[208,96],[232,78],[248,61]],
    outer_radius_knots_deg_m=[[-68,356],[-48,376],[-22,342],[2,385],[24,354],[48,397],[65,384],[90,412],[115,407],[132,441],[148,399],[167,381],[187,409],[208,377],[232,397],[248,376]],
    ridge_break_m=4.5, end_height_m=7, end_transition_deg=9,
    inner_buttress_m=5.0, inner_secondary_m=1.1, outer_buttress_m=9., outer_cliff_inset_m=16,
    minimum_ridge_width_m=35, plateau_relief_m=9,
    inner_bands=[[1,.08],[3,.18],[4.5,.21],[6,.34],[8,.42],[9.5,.50],[11,.57],[13,.70],[15,.76],[17,.87],[19,.97],[24,1.]],
    ridge_bands=[[.20,1.10],[.46,1.13],[.73,1.0],[1.,.86]],
    outer_bands=[[-13,.74,None],[-10,.56,None],[-6,.53,None],[-3,.32,None],[0,0,6],[4,0,-4],[24,0,-25]])
p['terrain']['steps_per_sector']=36
# Material is the role for the interval after each point.
roles=['seabed','sand','sand']+['rock']*12+['ground']*4+['rock']*5+['seabed']*3
assert len(roles)==4+12+4+7
p['terrain']['cross_section']=[dict(material=role) for role in roles]
p['review_cameras_local_m']={name:view for name,view in json.loads((ROOT/'scripts/game/new_island_art_views.json').read_text())['views'].items() if name in ('whole_island','lagoon_overhead','inner_wall','offshore_approach')}
target=ROOT/'scripts/game/new_island_massing.json'
if args.revision==2:
    p.update(revision=2,source_directory='artifacts/islands/island_02/massing-v002',
             native_directory='/Game/SeaplaneVR/Islands/Island02/Massing_V2',
             geometry_module='new_island_massing_geometry_v2',actor_tag='island_02:massing_v2',
             steep_ground_to_rock_normal_z=.7)
    p['terrain']['steps_per_sector']=72
    p['massing'].update(end_height_m=60,end_transition_deg=16,end_bulge_deg=12,
                        fracture_cells_per_radian=12,fracture_joint_half_width=.22,
                        fracture_relief_m=1.5,bed_break_m=4)
    target=ROOT/'scripts/game/new_island_massing_v2.json'
if target.exists():raise RuntimeError('Keep existing reviewed config')
target.write_text(json.dumps(p,indent=2)+'\n')
print(target)
