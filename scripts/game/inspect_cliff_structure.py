"""Read-only Blender MCP measurement of the accepted cliff source."""
from pathlib import Path
import bpy, json, hashlib
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/lagoon-reshape-v1/LagoonReshape.blend'

def inspect():
    before=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
    rows=[]
    for o in bpy.data.objects:
        if o.type!='MESH' or not o.name.startswith('SM_NAV_InteriorCliff_') or '_LOD' in o.name: continue
        coords=[o.matrix_world@v.co for v in o.data.vertices]
        bins={str(z):0.0 for z in [0,10,20,30,40,50,60,70,80,90]}
        import math
        for p in o.data.polygons:
            n=(o.matrix_world.to_3x3().inverted().transposed()@p.normal).normalized()
            angle=math.degrees(math.acos(min(1,abs(n.z))))
            bins[str(min(90,int(angle//10)*10))]+=p.area
        rows.append(dict(name=o.name,vertices=len(coords),faces=len(o.data.polygons),bounds_m=[[min(v[i] for v in coords),max(v[i] for v in coords)] for i in range(3)],surface_area_by_degrees_from_horizontal=bins,scale=list(o.scale)))
    # Horizontal rays from lagoon centre reveal the visible radial wall profile.
    profiles=[]
    targets=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('SM_NAV_InteriorCliff_') and '_LOD' not in o.name]
    for angle in [30,45,60,75,90,105,120]:
        import math
        d=Vector((math.cos(math.radians(angle)),math.sin(math.radians(angle)),0))
        samples=[]
        for z in range(0,101,2):
            origin=Vector((0,100,z));hits=[]
            for o in targets:
                inv=o.matrix_world.inverted();hit,loc,normal,face=o.ray_cast(inv@origin,(inv.to_3x3()@d).normalized(),distance=2000)
                if hit:
                    world=o.matrix_world@loc;hits.append(((world-origin).length,o.name,list(world)))
            if hits:
                dist,name,point=min(hits);samples.append(dict(z_m=z,distance_m=dist,mesh=name,point_m=point))
        profiles.append(dict(angle_deg=angle,origin_xy_m=[0,100],samples=samples))
    result=dict(source=str(SOURCE),source_sha256=before,source_unchanged=hashlib.sha256(SOURCE.read_bytes()).hexdigest()==before,dirty=bpy.data.is_dirty,cliffs=rows,radial_profiles=profiles,other_meshes=[o.name for o in bpy.data.objects if o.type=='MESH' and o not in targets],note='Area bins use local polygon area; scale included for interpretation. Rays measure visible wall only, not navigation clearance. No source mutation or new art cycle.')
    out=ROOT/'gates/cliff-structure/geometry-inspection.json';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2)+'\n')
    return dict(result='INSPECTED',output=str(out),cliffs=rows,source_unchanged=result['source_unchanged'],dirty=result['dirty'])
