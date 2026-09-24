"""Split a long edge at an existing exact chart junction; never fill an open hole."""
from pathlib import Path
import numpy as np,math,json
H=Path(__file__).parent

def run(d,q):
    f=d['triangles'];v=d['vertices'].astype(float);ref=d['reference_vertices'].astype(float)
    chart=d['chart'];xy=chart[:,:2]*[1,-1]-q['centre_xy_m']
    coords=np.c_[(np.arctan2(xy[:,1],xy[:,0])-math.radians(q['chart_angle_deg']))*q['chart_radius_m'],ref[:,2]]
    # Z in reference was serialized, while chart retains the exact intersection.
    coords[:,1]=chart[:,2]
    directed=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);edges=np.sort(directed,axis=1)
    unique,inverse,counts=np.unique(edges,axis=0,return_inverse=True,return_counts=True)
    assert np.all(counts<=2),'Nonmanifold overlap is not a T junction'
    bad=unique[counts==1];adj={}
    for a,b in bad:adj.setdefault(int(a),set()).add(int(b));adj.setdefault(int(b),set()).add(int(a))
    assert all(len(x)==2 for x in adj.values()),'Unexpected boundary graph'
    unseen=set(adj);replacement={};operations=[]
    while unseen:
        todo=[unseen.pop()];component=[]
        while todo:
            x=todo.pop();component.append(x)
            for y in adj[x]&unseen:unseen.remove(y);todo.append(y)
        assert len(component)==3,('Not a three-vertex T junction',component)
        pairs=[(component[i],component[(i+1)%3]) for i in range(3)]
        a,b=max(pairs,key=lambda e:np.linalg.norm(coords[e[1]]-coords[e[0]]));m=next(x for x in component if x not in (a,b))
        delta=coords[b]-coords[a];t=float(np.dot(coords[m]-coords[a],delta)/np.dot(delta,delta))
        error=float(np.linalg.norm(coords[m]-(coords[a]+t*delta)))
        assert 0<t<1 and error<2e-8,('Boundary is not collinear in the exact chart',component,t,error)
        serialized=[]
        for xyz in (v,ref):
            bound=2*float(np.linalg.norm(np.max(np.spacing(np.abs(xyz[[a,b,m]]).astype(np.float32)),axis=0)))
            residual=float(np.linalg.norm(xyz[m]-(xyz[a]+t*(xyz[b]-xyz[a]))))
            assert residual<=bound,('Junction exceeds float32 serialization precision',residual,bound)
            serialized.append(dict(error_m=residual,precision_bound_m=bound))
        occurrences=np.flatnonzero(np.all(edges==sorted((a,b)),axis=1));assert len(occurrences)==1
        occurrence=int(occurrences[0]);face=occurrence%len(f);corner=occurrence//len(f)
        assert face not in replacement,'Multiple junctions on one face need a general partition'
        tri=f[face];x=int(tri[corner]);y=int(tri[(corner+1)%3]);z=int(tri[(corner+2)%3]);fraction=t if x==a else 1-t
        # The two shorter boundary edges must point back around the same edge.
        for edge in ((y,m),(m,x)):
            assert np.sum(np.all(directed==edge,axis=1))==1,('Boundary orientation mismatch',edge)
        tex=d['uv'][face];middle=(1-fraction)*tex[corner]+fraction*tex[(corner+1)%3]
        replacement[face]=[([x,m,z],[tex[corner],middle,tex[(corner+2)%3]]),([m,y,z],[middle,tex[(corner+1)%3],tex[(corner+2)%3]])]
        operations.append(dict(face=face,edge=[x,y],existing_middle=m,chart_error_m=error,serialized=serialized))
    faces=[];uv=[];parents=[]
    for i,tri in enumerate(f):
        for ids,tex in replacement.get(i,[(tri,d['uv'][i])]):faces.append(ids);uv.append(tex);parents.append(d['parents'][i])
    result=dict(d);result.update(triangles=np.asarray(faces,np.int32),uv=np.asarray(uv,np.float32),parents=np.asarray(parents,np.int32))
    ff=result['triangles'];_,check=np.unique(np.sort(np.concatenate([ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]]]),axis=1),axis=0,return_counts=True)
    assert np.all(check==2),'Junction partition did not restore closed incidence'
    assert np.array_equal(result['vertices'],d['vertices']) and np.array_equal(result['reference_vertices'],d['reference_vertices'])
    report=dict(result='EXACT_CHART_T_JUNCTIONS_CONFORMED',splits=len(operations),all_positions_exact=True,all_edges_two_faces=True,operations=operations)
    result['junction_conformance']=report
    return result
