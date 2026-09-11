"""Blender MCP: repair an isolated zero-normal fan without altering geometry."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,shutil
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/continuation/cliff-mass-v52'
OUT=ROOT/'artifacts/environment/continuation/cliff-mass-v53'

def main():
    assert Path(bpy.data.filepath).resolve()==(SOURCE/'CliffMass.blend').resolve() and not bpy.data.is_dirty
    assert not OUT.exists()
    manifest=json.loads((SOURCE/'manifest.json').read_text());repairs=[]
    for row in manifest['meshes']:
        mesh=bpy.data.objects[row['candidate']].data
        normals=np.array([n.vector[:] for n in mesh.corner_normals]);bad=~np.isfinite(normals).all(axis=1)|(np.linalg.norm(normals,axis=1)<.5)
        if not bad.any():continue
        vertices=np.array([v.co[:] for v in mesh.vertices]);faces=np.array([p.vertices[:] for p in mesh.polygons]);uvs=[np.array([v.uv[:] for v in layer.data]) for layer in mesh.uv_layers]
        bad_vertices={mesh.loops[int(i)].vertex_index for i in np.flatnonzero(bad)}
        sharp=mesh.attributes.get('sharp_edge') or mesh.attributes.new('sharp_edge','BOOLEAN','EDGE')
        changed_edges=[]
        for edge in mesh.edges:
            if bad_vertices.intersection(edge.vertices):sharp.data[edge.index].value=True;changed_edges.append(edge.index)
        for face in mesh.polygons:
            ids=[i for i in face.loop_indices if bad[i]]
            if not ids:continue
            a,b,c=vertices[list(face.vertices)];n=np.cross(b-a,c-a);assert np.linalg.norm(n)>1e-10;n/=np.linalg.norm(n)
            normals[ids]=n
        assert np.isfinite(normals).all() and np.linalg.norm(normals,axis=1).min()>.99
        mesh.normals_split_custom_set(normals.tolist());mesh.update()
        actual=np.array([n.vector[:] for n in mesh.corner_normals]);assert np.isfinite(actual).all() and np.linalg.norm(actual,axis=1).min()>.99
        assert np.array_equal(vertices,np.array([v.co[:] for v in mesh.vertices])) and np.array_equal(faces,np.array([p.vertices[:] for p in mesh.polygons]))
        for expected,layer in zip(uvs,mesh.uv_layers):assert np.array_equal(expected,np.array([v.uv[:] for v in layer.data]))
        repairs.append(dict(mesh=row['candidate'],bad_corners=int(bad.sum()),vertices=sorted(bad_vertices),sharp_edges=changed_edges,geometry_unchanged=True,uvs_unchanged=True))
    assert len(repairs)==1 and repairs[0]['bad_corners']==11
    OUT.mkdir();shutil.copy2(SOURCE/'shape-comparison.npz',OUT/'shape-comparison.npz')
    manifest.update(normal_repair_source=str(SOURCE.relative_to(ROOT)),normal_repair_source_sha256=hashlib.sha256((SOURCE/'CliffMass.blend').read_bytes()).hexdigest(),normal_repairs=repairs)
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffMass.blend'))
    return dict(result='SOURCE_NORMAL_REPAIR_CANDIDATE',repairs=repairs,scope='Eleven invalid shading corners at one plateau vertex repaired with geometric face normals and local sharp edges. All four candidate meshes retain geometry and UVs. Shape, shared joins and native integration remain unaccepted.')
