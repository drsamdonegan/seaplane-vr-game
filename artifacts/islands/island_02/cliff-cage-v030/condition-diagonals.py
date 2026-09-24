"""Improve inserted sliver triangles without moving vertices or crossing ridges."""
import bmesh,numpy as np

def run(bm,parent,original_set):
    def metric(points):
        p=np.array([tuple(x.co) for x in points],float);n=np.cross(p[1]-p[0],p[2]-p[0]);twice=np.linalg.norm(n)
        lengths=np.linalg.norm(p-np.roll(p,1,axis=0),axis=1)
        return twice/max(lengths.max()**2,1e-30),twice,n/max(twice,1e-30),float(lengths.min())
    candidates=[]
    for face in bm.faces:
        if all(v not in original_set for v in face.verts):
            score,area,n,shortest=metric(face.verts)
            if shortest<.0001 and score<.005:candidates.append((score,face))
    changes=[]
    for _,face in sorted(candidates,key=lambda x:x[0]):
        if not face.is_valid or len(face.verts)!=3:continue
        if len(changes)>=16:break
        oldmetric=metric(face.verts)
        if oldmetric[0]>=.005:continue
        choices=[]
        for edge in face.edges:
            if len(edge.link_faces)!=2:continue
            first,second=edge.link_faces
            if len(first.verts)!=3 or len(second.verts)!=3 or first[parent]!=second[parent]:continue
            if first.material_index!=second.material_index or first.smooth!=second.smooth:continue
            a,b=edge.verts;c=next(v for v in first.verts if v not in edge.verts);d=next(v for v in second.verts if v not in edge.verts)
            if c==d or any(ed.other_vert(c)==d for ed in c.link_edges):continue
            m1,m2=metric(first.verts),metric(second.verts)
            if np.dot(m1[2],m2[2])<.99999:continue
            test=[metric([c,d,a]),metric([d,c,b])]
            # The new diagonal must remain inside a convex nearly planar quad.
            if np.dot(test[0][2],test[1][2])<.99999:continue
            if abs(np.dot(test[0][2],m1[2]))<.99999:continue
            if abs(sum(t[1] for t in test)-(m1[1]+m2[1]))>max(1e-12,(m1[1]+m2[1])*1e-4):continue
            gain=min(t[0] for t in test)/max(min(m1[0],m2[0]),1e-30)
            if gain>1.5:choices.append((gain,edge,[a,b,c,d],m1,m2,test))
        if not choices:continue
        gain,edge,verts,m1,m2,test=max(choices,key=lambda x:x[0]);positions=[tuple(v.co) for v in verts]
        result=bmesh.ops.rotate_edges(bm,edges=[edge],use_ccw=False)
        assert len(result['edges'])==1 and all(tuple(v.co)==p for v,p in zip(verts,positions))
        changes.append(dict(source_parent=int(face[parent]),positions=positions,quality_gain=gain,old_quality=[m1[0],m2[0]],new_quality=[t[0] for t in test],vertex_positions_exact=True))
    return dict(method='Diagonal rotations only within the same original parent and nearly coplanar convex quad',candidate_slivers=len(candidates),rotations=changes,maximum_rotations=16,vertex_positions_exact=True)
