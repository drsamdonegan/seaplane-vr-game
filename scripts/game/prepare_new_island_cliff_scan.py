"""Measure front-face erosion from the inspected CC0 coastal cliff through Blender MCP."""
from pathlib import Path
import hashlib
import json
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    source=ROOT/'artifacts/environment/coastal-cliff-04-source/coastal_cliff_04_8k.blend'
    expected='bedc41d93fc9d7e621a3ffe8bea24ffd5db96a5fadfc96e85e4d24f5985fd28d'
    assert not bpy.data.is_dirty and sha(source)==expected
    out=ROOT/'artifacts/islands/island_02/cliff-scan-v001';assert not out.exists()
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    obj=bpy.data.objects['coastal_cliff_04_LOD1'];assert len(obj.data.polygons)==768962
    tree=BVHTree.FromObject(obj,bpy.context.evaluated_depsgraph_get())
    xs=np.linspace(-43,35,1024);zs=np.linspace(.8,7.6,192);depth=np.full((len(zs),len(xs)),np.nan)
    for j,z in enumerate(zs):
        for i,x in enumerate(xs):
            q,n,f,d=tree.ray_cast(Vector((x,-40,z)),Vector((0,1,0)),70)
            if q is not None:depth[j,i]=q.y
    valid=np.isfinite(depth);coverage=float(valid.mean());assert coverage>.8
    for i in range(len(xs)):
        good=np.flatnonzero(valid[:,i]);assert len(good)>20
        depth[:,i]=np.interp(np.arange(len(zs)),good,depth[good,i])
    # Remove the broad scan mounting curvature; retain its measured ledges,
    # fissures and eroded faces rather than inventing evenly repeated courses.
    pad=np.pad(depth,((192,192),(512,512)),mode='reflect')
    fx=np.fft.rfftfreq(pad.shape[1])[None,:];fy=np.fft.fftfreq(pad.shape[0])[:,None]
    sx=5/(xs[1]-xs[0]);sy=2/(zs[1]-zs[0])
    smooth=np.fft.irfft2(np.fft.rfft2(pad)*np.exp(-2*np.pi**2*((fx*sx)**2+(fy*sy)**2)),s=pad.shape)[192:-192,512:-512]
    relief=smooth-depth
    out.mkdir(parents=True);field=out/'coastal-erosion.npz'
    np.savez_compressed(field,x_m=xs,z_m=zs,front_y_m=depth,relief_m=relief,measured=valid)
    report=dict(result='CLIFF_SCAN_MEASURED',source=str(source),source_sha256=expected,
                license='CC0',provenance='artifacts/environment/coastal-cliff-04-source/provenance.json',
                mesh=obj.name,source_triangles=len(obj.data.polygons),samples=int(valid.size),measured_fraction=coverage,
                field_sha256=sha(field),relief_quantiles_m=np.quantile(relief,[0,.01,.5,.99,1]).tolist(),
                scope='Actual front-depth samples; missing top/bottom samples interpolated per column, broad mounting curvature removed')
    (out/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    assert not bpy.data.is_dirty and sha(source)==expected
    return report
