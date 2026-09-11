"""Blender MCP: combine stronger upper erosion with the accepted gentle joins."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib
from mathutils.kdtree import KDTree
ROOT=Path(__file__).resolve().parents[2]

def main():
    base=ROOT/'artifacts/environment/continuation';src=base/'cliff-mass-v43/CliffMass.blend';out=base/'cliff-mass-v44'
    assert Path(bpy.data.filepath).resolve()==src.resolve() and not bpy.data.is_dirty and not out.exists()
    a=np.load(base/'cliff-mass-v40/shape-comparison.npz');b=np.load(base/'cliff-mass-v42/shape-comparison.npz')
    assert np.array_equal(a['before'],b['before']) and np.array_equal(a['boundary'],b['boundary'])
    prior=bpy.data.objects['SM_CliffMass_EntranceUpper'];before=np.array([v.co[:] for v in prior.data.vertices]);assert np.max(np.abs(before-b['after']))<.0001
    original=a['before'];boundary=a['boundary'];target=a['after'];weights=np.zeros(len(before))
    def smooth(t):
        t=float(np.clip(t,0,1));return t*t*(3-2*t)
    for side,centre in [(1,np.array([120,-220])),(-1,np.array([-120,-260]))]:
        angles=np.arctan2(original[:,1]-centre[1],original[:,0]-centre[0])*100
        band=boundary[original[boundary,0]*side>0];kd=KDTree(len(band))
        for n,i in enumerate(band):kd.insert((float(angles[i]),float(original[i,2]),0),n)
        kd.balance()
        for i in np.flatnonzero(original[:,0]*side>0):
            _,_,distance=kd.find((float(angles[i]),float(original[i,2]),0))
            weights[i]=smooth((distance-7)/9)*smooth((original[i,2]-18)/12)
    after=before+(target-before)*weights[:,None]
    assert np.array_equal(after[boundary],before[boundary]) and np.array_equal(after[:,2],before[:,2])
    prior.name='SM_CliffMass_EntranceUpper_V43';o=prior.copy();o.data=prior.data.copy();o.name='SM_CliffMass_EntranceUpper';bpy.context.scene.collection.objects.link(o);m=o.data
    m.vertices.foreach_set('co',after.ravel())
    for name in ['custom_normal','sharp_edge']:
        attr=m.attributes.get(name)
        if attr:m.attributes.remove(attr)
    for f in m.polygons:f.use_smooth=True
    m.update();bm=bmesh.new();bm.from_mesh(m);assert all(e.is_manifold or e.is_boundary for e in bm.edges) and all(f.calc_area()>1e-10 for f in bm.faces);bm.free()
    out.mkdir();np.savez_compressed(out/'shape-comparison.npz',before=before,after=after,boundary=boundary,weights=weights)
    result=dict(result='SOURCE_CANDIDATE',candidate_object=o.name,original_object=prior.name,vertices=len(m.vertices),triangles=len(m.polygons),uv_channels=len(m.uv_layers),boundary_vertices=len(boundary),all_heights_preserved=True,boundary_positions_preserved=True,max_displacement_from43_m=float(np.linalg.norm(after-before,axis=1).max()),source=str(src.relative_to(ROOT)),source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),scope='Stronger radial erosion only in upper entrance interiors; accepted43 lower joins and a7m projected boundary band retained. Upper fade18-30m; source review required.')
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');bpy.ops.wm.save_as_mainfile(filepath=str(out/'CliffMass.blend'));return result
