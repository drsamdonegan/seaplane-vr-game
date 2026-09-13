"""Blender MCP read-only V5 shoreline seam, retained dry geometry and route-depth check."""
from pathlib import Path
import json
import math
import bpy
import numpy as np
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]


def main():
    p=json.loads((ROOT/'scripts/game/new_island_massing_v5.json').read_text());out=ROOT/p['source_directory']
    assert Path(bpy.data.filepath).resolve()==(out/p['blend_name']).resolve() and not bpy.data.is_dirty
    t=p['terrain'];n=t['sectors']*t['steps_per_sector']+p['lagoon']['entrance_floor_steps']
    floor=np.load(out/'SM_Island02_LagoonFloor.npz')['unreal_vertices_cm']
    rim=floor[1+(len(p['lagoon']['floor_rings'])-1)*n:1+len(p['lagoon']['floor_rings'])*n]
    buckets={tuple(np.round(v,2)) for v in rim}
    width=4+p['geology']['inner_rows']+4+p['geology']['outer_rows'];contacts=0;changes=[]
    for i in range(t['sectors']):
        name=f'SM_Island02_Sector_{i:02d}.npz';a=np.load(out/name)['unreal_vertices_cm']
        b=np.load(ROOT/'artifacts/islands/island_02/massing-v004'/name)['unreal_vertices_cm']
        for v in a[:(t['steps_per_sector']+1)*width:width]:
            assert tuple(np.round(v,2)) in buckets,'Floor/shore seam differs';contacts+=1
        high=lambda v:{tuple(q) for q in v if q[2]>=350}
        added=high(a)-high(b);removed=high(b)-high(a)
        changes.append(dict(sector=i,new_dry_points=len(added),missing_dry_points=len(removed)))
        assert not added and not removed,'Dry cliff geometry changed'
    objects=[o for o in bpy.data.objects if o.type=='MESH'];depths=[]
    def height(x,y):
        hits=[]
        for o in objects:
            hit,point,_,_=o.ray_cast(Vector((x,-y,10)),Vector((0,0,-1)),distance=70)
            if hit:hits.append(point.z)
        return max(hits) if hits else None
    for y in range(-400,151,25):
        z=height(0,y);depths.append(dict(x=0,y=y,depth_m=-z if z is not None else None))
    assert all(v['depth_m'] is None or v['depth_m']>=p['route_local_m']['depth_required'] for v in depths)
    jetty=[dict(x=x,y=y,bed_z_m=height(x,y)) for x in (-12,0,12) for y in (175,190,200,213,223,237)]
    result=dict(result='SHELF_SOURCE_CHECK_PASS',seam_contacts=contacts,seam_rounding_cm=.01,dry_geometry=changes,
                depth_samples=depths,jetty_section=jetty,scope='Source geometry; native collision and actual water appearance still required')
    (out/'shelf-check.json').write_text(json.dumps(result,indent=2)+'\n');return result
