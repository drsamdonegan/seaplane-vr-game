"""Read actual moored PIE geometry behind the ClientGangway2 refusal; no mutations."""
import hashlib
import json
import os
from pathlib import Path
import re
import unreal as U

ROOT=Path(__file__).resolve().parents[2]
CONTENT=ROOT/'unreal/SeaplaneVR/Content'


def xyz(v): return [v.x,v.y,v.z]
def pose(t):
    q=t.rotation
    return {'location_cm':xyz(t.translation),'quaternion_xyzw':[q.x,q.y,q.z,q.w],'scale':xyz(t.scale3d)}


def main(run_id):
    assert re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}',run_id or '')
    output=ROOT/'gates/mcp'/run_id;assert not output.exists();output.mkdir(parents=True)
    world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_game_world()
    assert world and 'UEDPIE_' in world.get_path_name() and 'L_JourneyGangwayFixture' in world.get_path_name()
    planes=list(U.GameplayStatics.get_all_actors_of_class(world,U.SeaplaneJourneyAircraft))
    mechanisms=list(U.GameplayStatics.get_all_actors_of_class(world,U.SeaplaneGangway))
    assert len(planes)==len(mechanisms)==1
    plane,gangway=planes[0],mechanisms[0]
    assert plane.get_editor_property('gangway')==gangway and gangway.get_editor_property('aircraft')==plane
    body=plane.get_editor_property('physics_body')
    assert body.is_simulating_physics()
    paths=[CONTENT/'SeaplaneVR/Maps/L_IslandJourney_V1.umap',CONTENT/'SeaplaneVR/Maps/L_JourneyGangwayFixture.umap']
    before={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    parts={}
    for name in ('crossarm_render','boarding_step_render'):
        part=gangway.get_editor_property(name);mesh=part.get_editor_property('static_mesh');box=mesh.get_bounding_box()
        parts[name]={'component':part.get_path_name(),'asset':mesh.get_path_name(),
                     'local_bounds_cm':[xyz(box.min),xyz(box.max)],'world':pose(part.get_world_transform()),
                     'sections':mesh.get_num_sections(0)}
    result={'schema':'gangway-runtime-clearance-geometry-v1','pid':os.getpid(),'mutation':False,
            'whole_game_acceptance':False,'world':world.get_path_name(),
            'body':{'component':body.get_path_name(),'world':pose(body.get_world_transform()),
                    'unscaled_half_extent_cm':xyz(body.get_unscaled_box_extent()),
                    'velocity_cm_s':xyz(body.get_physics_linear_velocity()),
                    'data_half_extent_m':xyz(plane.get_editor_property('data').get_editor_property('hull_half_extent_m'))},
            'parts':parts,'saved_hashes':before}
    assert before=={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    (output/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    return json.dumps(result)
