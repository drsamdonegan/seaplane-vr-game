"""Blender MCP: carry original vertex masks through the new connected topology."""
from pathlib import Path
import bpy,json,hashlib,math
from mathutils import Vector,geometry
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2]


def main():
    source=ROOT/'artifacts/environment/cliff-structure-v7/CliffStructure.blend'
    out=ROOT/'artifacts/environment/cliff-structure-v7-transport';assert not out.exists()
    pin=hashlib.sha256(source.read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty
    target=bpy.data.objects['SM_NAV_InteriorCliff_02_A'];m=target.data
    with bpy.data.libraries.load(str(ROOT/'artifacts/environment/lagoon-reshape-v1/LagoonReshape.blend'),link=False) as (src,dst):
        dst.objects=['SM_NAV_InteriorCliff_02_A']
    original=dst.objects[0];old=original.data
    projected=[Vector((math.atan2(v.co.y-100,v.co.x)*100,v.co.z,0)) for v in old.vertices]
    domain=json.loads((ROOT/'scripts/game/cliff_structure.json').read_text())['revision7_profile']['domain']
    amin,amax,zmin,zmax,rmax,xmax=domain
    selected=[p for p in old.polygons if amin<math.degrees(math.atan2(p.center.y-100,p.center.x))<amax and zmin<p.center.z<zmax and 75<math.hypot(p.center.x,p.center.y-100)<rmax and p.center.x<xmax]
    selected=[p for p in selected if (projected[p.vertices[1]]-projected[p.vertices[0]]).cross(projected[p.vertices[2]]-projected[p.vertices[0]]).length>1e-9]
    tree=BVHTree.FromPolygons(projected,[tuple(p.vertices) for p in selected],all_triangles=True)
    samples={};maximum_distance=0
    for v in m.vertices:
        if v.index<len(old.vertices):continue
        q=Vector((math.atan2(v.co.y-100,v.co.x)*100,v.co.z,0));hit,normal,face,dist=tree.find_nearest(q)
        assert hit is not None and dist<.002
        p=selected[face];weights=geometry.barycentric_transform(hit,*[projected[i] for i in p.vertices],Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)))
        samples[v.index]=(p,weights);maximum_distance=max(maximum_distance,dist)
    report={}
    for attr in old.color_attributes:
        dest=m.color_attributes[attr.name];assert dest.domain==attr.domain
        if attr.domain=='POINT':
            for i,(face,weights) in samples.items():dest.data[i].color=sum((Vector(attr.data[v].color)*w for v,w in zip(face.vertices,weights)),Vector((0,0,0,0)))
        else:
            assert attr.domain=='CORNER'
            for loop in m.loops:
                if loop.vertex_index not in samples:continue
                face,weights=samples[loop.vertex_index]
                dest.data[loop.index].color=sum((Vector(attr.data[j].color)*w for j,w in zip(face.loop_indices,weights)),Vector((0,0,0,0)))
        report[attr.name]=dict(domain=attr.domain,original_vertices=len(old.vertices),interpolated_vertices=len(samples))
    bpy.data.objects.remove(original,do_unlink=True)
    out.mkdir();bpy.ops.wm.save_as_mainfile(filepath=str(out/'CliffStructure.blend'))
    assert hashlib.sha256(source.read_bytes()).hexdigest()==pin
    r=dict(status='MASK_TRANSPORT_REPAIRED',source_sha256=pin,output_sha256=hashlib.sha256((out/'CliffStructure.blend').read_bytes()).hexdigest(),attributes=report,max_chart_distance_m=maximum_distance,
           note='Initial remesh left new entries in original colour attributes zero. This transports the original masks by barycentric interpolation; positions, normals, topology and CliffBlend are unchanged. Original failed export retained; no new art revision.')
    (out/'manifest.json').write_text(json.dumps(r,indent=2)+'\n');return r
