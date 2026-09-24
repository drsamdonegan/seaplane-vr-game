"""Blender MCP: restore original boundary shading without moving geometry."""
from pathlib import Path
import bpy,bmesh,numpy as np,heapq,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/cliff-mass-v26/CliffMass.blend'

def main(revision=27):
    assert revision in [27,29,31,35,38,41,43,45,47,49]
    source=SOURCE if revision==27 else ROOT/f'artifacts/environment/cliff-mass-v{revision-1}/CliffMass.blend'
    if revision in [41,43,45,47,49]:source=ROOT/f'artifacts/environment/continuation/cliff-mass-v{revision-1}/CliffMass.blend'
    name='SM_CliffMass_EntranceUpper' if revision in [41,43,45,47,49] else 'SM_CliffMass_OuterFront_R' if revision==38 else 'SM_CliffMass_Cave_L' if revision==27 else 'SM_CliffMass_Cave_R'
    original='SM_NAV_EntranceCliffs_Previous' if revision in [41,43,45,47,49] else 'SM_NAV_OuterCliff_F_R_Previous' if revision==38 else 'SM_NAV_Cave_L' if revision==27 else 'SM_NAV_Cave_R'
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    out=ROOT/(f'artifacts/environment/continuation/cliff-mass-v{revision}' if revision in [41,43,45,47,49] else f'artifacts/environment/cliff-mass-v{revision}');assert not out.exists()
    prior=bpy.data.objects[name];old=bpy.data.objects[original];assert old.data.has_custom_normals and not prior.data.has_custom_normals
    bm=bmesh.new();bm.from_mesh(prior.data);bm.verts.ensure_lookup_table();bm.verts.index_update()
    boundary={v.index for e in bm.edges if e.is_boundary for v in e.verts};distance=np.full(len(bm.verts),np.inf);adj=[[] for v in bm.verts];queue=[]
    for e in bm.edges:
        a,b=[v.index for v in e.verts];d=e.calc_length();adj[a].append((b,d));adj[b].append((a,d))
    for i in boundary:distance[i]=0;heapq.heappush(queue,(0,i))
    while queue:
        d,i=heapq.heappop(queue)
        if d!=distance[i] or d>=3.5:continue
        for j,length in adj[i]:
            if d+length<distance[j]:distance[j]=d+length;heapq.heappush(queue,(d+length,j))
    bm.free()
    mesh=prior.data;vertices=np.array([v.co[:] for v in mesh.vertices]);faces=np.array([f.vertices[:] for f in mesh.polygons]);before=np.array([n.vector[:] for n in mesh.corner_normals]);loop_ids=np.array([l.vertex_index for l in mesh.loops]);normals=before.copy()
    original_vertices=np.array([v.co[:] for v in old.data.vertices]);original_faces=np.array([f.vertices[:] for f in old.data.polygons]);original_normals=np.array([n.vector[:] for n in old.data.corner_normals]).reshape((-1,3,3))
    tree=BVHTree.FromPolygons(original_vertices.tolist(),original_faces.tolist(),all_triangles=True)
    targets=np.zeros_like(vertices);weights=np.zeros(len(vertices));nearest_distances=[]
    for i in np.flatnonzero(distance<3.5):
        point,normal,face,d=tree.find_nearest(Vector(vertices[i]));assert point is not None
        tri=original_vertices[original_faces[face]];v0=tri[1]-tri[0];v1=tri[2]-tri[0];v2=np.array(point)-tri[0]
        d00=v0@v0;d01=v0@v1;d11=v1@v1;d20=v2@v0;d21=v2@v1;denom=d00*d11-d01*d01;assert abs(denom)>1e-12
        b=(d11*d20-d01*d21)/denom;c=(d00*d21-d01*d20)/denom;w=np.clip([1-b-c,b,c],0,1);w/=sum(w)
        n=w@original_normals[face];targets[i]=n/np.linalg.norm(n);t=distance[i]/3.5;weights[i]=1-t*t*(3-2*t)
        # The exact boundary is fixed; taper transfer where nearby sculpted
        # geometry has moved away from the original source surface.
        if i not in boundary:weights[i]*=max(0,1-float(d)/2)
        nearest_distances.append(float(d))
    w=weights[loop_ids,None];normals=before*(1-w)+targets[loop_ids]*w;normals/=np.linalg.norm(normals,axis=1)[:,None]
    prior.name=name+'_Previous';o=prior.copy();o.data=prior.data.copy();o.name=name;bpy.context.scene.collection.objects.link(o);m=o.data
    m.normals_split_custom_set(normals.tolist());m.update();after=np.array([n.vector[:] for n in m.corner_normals])
    assert np.array_equal(vertices,np.array([v.co[:] for v in m.vertices])) and np.array_equal(faces,np.array([f.vertices[:] for f in m.polygons]))
    assert len(m.uv_layers)==len(mesh.uv_layers)
    for a,b in zip(mesh.uv_layers,m.uv_layers):assert all(x.uv==y.uv for x,y in zip(a.data,b.data))
    angle=np.degrees(np.arccos(np.clip(np.sum(before*after,axis=1),-1,1)));selected=weights[loop_ids]>0
    out.mkdir();np.savez_compressed(out/'normal-comparison.npz',before=before,after=after,vertices=vertices,faces=faces,boundary=np.array(sorted(boundary)),weights=weights,loop_vertex_ids=loop_ids)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'CliffMass.blend'))
    result=dict(result='SOURCE_CANDIDATE',original_object=prior.name,candidate_object=o.name,triangles=len(m.polygons),vertices=len(m.vertices),uv_channels=len(m.uv_layers),geometry_unchanged=True,uvs_unchanged=True,boundary_vertices=len(boundary),affected_vertices=int(np.count_nonzero(weights)),affected_corners=int(selected.sum()),angular_change_degrees=np.quantile(angle[selected],[0,.5,.9,1]).tolist(),max_original_surface_distance_m=max(nearest_distances),source=str(source.relative_to(ROOT)),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),scope='Restore original custom corner normals along a3.5m geodesic boundary band, fading on sculpted surfaces. All positions/topology/UVs unchanged; actual Unreal seam review required.')
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');return result
