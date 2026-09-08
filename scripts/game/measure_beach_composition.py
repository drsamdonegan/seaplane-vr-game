"""Blender MCP cross-shore measurements of unchanged accepted source geometry."""
from pathlib import Path
import bpy,gzip,json,hashlib
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    source=ROOT/'artifacts/environment/lagoon-reshape-v1/LagoonReshape.blend';pin=sha(source)
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    cliffs=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('SM_NAV_InteriorCliff_') and '_LOD' not in o.name]
    assert len(cliffs)==5
    file=ROOT/'gates/mcp/beach-contact-inspect-1/meshes.json.gz';data=json.loads(gzip.decompress(file.read_bytes()))
    # The input is the already verified native beach, in Unreal centimetres.
    row=next(r for r in data if r['part']=='NavRuntime_SM_NAV_Beach')
    triangles=np.array(row['source_triangles'])[:,:,:3]*[.01,-.01,.01]
    points=triangles.reshape(-1,3);tree=BVHTree.FromPolygons(points.tolist(),np.arange(len(points)).reshape(-1,3).tolist(),all_triangles=True)
    profiles=[]
    for x in [20,40,65,80,100,120]:
        samples=[]
        for y in np.arange(100,271,.25):
            hit,normal,index,distance=tree.ray_cast(Vector((x,float(y),100)),Vector((0,0,-1)),200)
            if hit:samples.append([float(y),float(hit.z)])
        feet={}
        for z in [2,3.2,7,15]:
            hits=[]
            for o in cliffs:
                inverse=o.matrix_world.inverted();origin=Vector((x,80,z));direction=Vector((0,1,0))
                hit,point,normal,index=o.ray_cast(inverse@origin,inverse.to_3x3()@direction,distance=300)
                if hit:hits.append((o.matrix_world@point).y)
            feet[str(z)]=min(hits) if hits else None
        dry=[a for a in samples if a[1]>=.7];emerged=[a for a in samples if a[1]>=0]
        censored=bool(samples and samples[0][1]>=.7)
        profiles.append(dict(x_m=x,beach_samples=samples,cliff_first_y_by_height_m=feet,first_emerged_y_m=emerged[0][0] if emerged else None,first_dry_y_m=dry[0][0] if dry else None,last_beach_y_m=samples[-1][0] if samples else None,dry_start_censored=censored,dry_to_foot_m=feet['3.2']-dry[0][0] if dry and feet['3.2'] and not censored else None))
    assert sha(source)==pin and not bpy.data.is_dirty
    result=dict(result='BEACH_COMPOSITION_MEASURED',source_sha256=pin,native_beach_sha256=sha(file),profiles=profiles,source_unchanged=True,dirty=False,notes='Blender metres: +Y is landward for these sections, Unreal Y has opposite sign. Dry threshold 0.7m follows current wetness-top parameter, not reference-derived beach scale. Cross-sections are not full route or collision verification.')
    out=ROOT/'gates/beach-composition/measurements-v2.json';assert not out.exists();out.write_text(json.dumps(result,indent=2))
    return {k:v for k,v in result.items() if k!='profiles'}|dict(profiles=[{k:v for k,v in r.items() if k!='beach_samples'} for r in profiles])
