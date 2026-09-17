"""One bounded edge-rotation pass on the underwater rock band; no vertex changes."""
import bmesh,numpy as np
def prepare(mesh,vertices,triangles,roles,uv,height_band):
    bm=bmesh.new();bm.from_mesh(mesh);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();bm.edges.ensure_lookup_table()
    try:
        assert len(bm.verts)==len(vertices) and len(bm.faces)==len(triangles)
        selected=[face for face in bm.faces if face.material_index==0 and all(height_band[0]<v.co.z<height_band[1] for v in face.verts)]
        selected_set=set(selected);original_faces=set(bm.faces);selected_rows=[(face,face.index) for face in selected];edges=[edge for edge in bm.edges if len(edge.link_faces)==2 and all(face in selected_set for face in edge.link_faces) and not edge.seam]
        result=bmesh.ops.beautify_fill(bm,faces=selected,edges=edges,use_restrict_tag=False,method='AREA')
        assert len(bm.verts)==len(vertices) and len(bm.faces)==len(triangles)
        updated=triangles.copy();newuv=uv.reshape(-1,3,2).copy();changed=[];layer=bm.loops.layers.uv.active
        survivors=[(face,index) for face,index in selected_rows if face.is_valid];holes=sorted(index for face,index in selected_rows if not face.is_valid);created=[face for face in bm.faces if face not in original_faces];assert len(holes)==len(created)
        created.sort(key=lambda face:tuple(v.index for v in face.verts));rows=survivors+list(zip(created,holes))
        for face,index in rows:
            assert face.is_valid and len(face.verts)==3
            order=[v.index for v in face.verts]
            if not np.array_equal(updated[index],order):
                updated[index]=order;newuv[index]=[list(loop[layer].uv) for loop in face.loops];changed.append(index)
        assert np.array_equal(vertices,np.asarray([list(v.co) for v in bm.verts],np.float32))
        return updated,newuv.reshape(-1,2),dict(result='BOUNDED_UNDERWATER_EDGE_ROTATION',selected_faces=len(selected),eligible_edges=len(edges),changed_faces=len(changed),affected_indices=changed,operator_output_elements=len(result['geom']),vertices_unchanged=True,counts_unchanged=True)
    finally:bm.free()
