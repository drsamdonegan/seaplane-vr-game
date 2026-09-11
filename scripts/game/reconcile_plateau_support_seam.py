"""Blender MCP: reconcile independently tessellated shared cliff boundaries."""
from pathlib import Path
import bpy, bmesh, numpy as np, json, hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'artifacts/environment/continuation/cliff-mass-v53'
OUT = ROOT / 'artifacts/environment/continuation/cliff-mass-v54'

def main():
    assert Path(bpy.data.filepath).resolve() == (SOURCE/'CliffMass.blend').resolve() and not bpy.data.is_dirty
    assert not OUT.exists()
    manifest = json.loads((SOURCE/'manifest.json').read_text())
    data = dict(np.load(SOURCE/'shape-comparison.npz'))
    name = 'SM_CliffMass_Cave_R_Support'
    target = 'SM_CliffMass_OuterFront_R_Support'
    mesh = bpy.data.objects[name].data
    tm = bpy.data.objects[target].data
    faces = np.array([p.vertices[:] for p in tm.polygons])
    old = data[target+'_before']
    new = np.array([v.co[:] for v in tm.vertices])
    tree = BVHTree.FromPolygons(old.tolist(), faces.tolist(), all_triangles=True)
    current_tree = BVHTree.FromPolygons(new.tolist(), faces.tolist(), all_triangles=True)
    bm = bmesh.new(); bm.from_mesh(mesh); bm.verts.ensure_lookup_table(); bm.verts.index_update()
    boundary = sorted({v.index for e in bm.edges if e.is_boundary for v in e.verts}); bm.free()
    vertices = np.array([v.co[:] for v in mesh.vertices])
    normals = np.array([n.vector[:] for n in mesh.corner_normals])
    uvs = [np.array([v.uv[:] for v in layer.data]) for layer in mesh.uv_layers]
    repairs = []
    for i in boundary:
        p = data[name+'_before'][i]
        if np.linalg.norm(vertices[i]-p) < 1e-6: continue
        hit, _, face, distance = tree.find_nearest(Vector(p))
        if distance > .001: continue
        _, _, _, gap = current_tree.find_nearest(Vector(vertices[i]))
        if gap < .0001: continue
        ids = faces[face]; a,b,c = old[ids]
        uv = np.linalg.lstsq(np.column_stack((b-a,c-a)), np.array(hit)-a, rcond=None)[0]
        weights = np.array([1-uv.sum(),uv[0],uv[1]])
        assert weights.min() > -.001 and weights.max() < 1.001
        position = vertices[i].copy()
        position[1] = p[1] + weights @ (new[ids,1]-old[ids,1])
        _, _, _, after_gap = current_tree.find_nearest(Vector(position))
        assert after_gap < .001, (i, gap, after_gap)
        mesh.vertices[i].co = position
        repairs.append(dict(vertex=i,before_gap_m=gap,after_gap_m=after_gap,delta_y_m=float(position[1]-vertices[i,1])))
    assert repairs and max(abs(r['delta_y_m']) for r in repairs) < .1
    mesh.update(); mesh.normals_split_custom_set(normals.tolist()); mesh.update()
    actual = np.array([v.co[:] for v in mesh.vertices])
    assert np.array_equal(actual[:,[0,2]],vertices[:,[0,2]])
    unchanged = np.ones(len(vertices),dtype=bool); unchanged[[r['vertex'] for r in repairs]] = False
    assert np.array_equal(actual[unchanged], vertices[unchanged])
    for expected,layer in zip(uvs,mesh.uv_layers): assert np.array_equal(expected,np.array([v.uv[:] for v in layer.data]))
    actual_normals = np.array([n.vector[:] for n in mesh.corner_normals])
    assert np.isfinite(actual_normals).all() and np.linalg.norm(actual_normals,axis=1).min() > .99
    touched = {r['vertex'] for r in repairs}
    for face in mesh.polygons:
        if not touched.intersection(face.vertices): continue
        ids=list(face.vertices); a,b,c=actual[ids]; aa,bb,cc=vertices[ids]
        n=np.cross(b-a,c-a); before_n=np.cross(bb-aa,cc-aa)
        assert np.linalg.norm(n)>1e-10 and np.dot(n,before_n)>0
    data[name+'_after'] = actual
    OUT.mkdir()
    np.savez_compressed(OUT/'shape-comparison.npz',**data)
    manifest.update(seam_source=str(SOURCE.relative_to(ROOT)),seam_source_sha256=hashlib.sha256((SOURCE/'CliffMass.blend').read_bytes()).hexdigest(),seam_repairs=repairs)
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffMass.blend'))
    return dict(result='SOURCE_SEAM_RECONCILED',count=len(repairs),max_before_m=max(r['before_gap_m'] for r in repairs),max_after_m=max(r['after_gap_m'] for r in repairs),scope='Source-only candidate. Y-only boundary reconciliation; UVs and topology preserved. Native acceptance pending.')
