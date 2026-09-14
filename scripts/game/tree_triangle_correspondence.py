"""Strict, orientation-consistent source/native triangle matching including normals."""
from collections import defaultdict
from itertools import product
import numpy as np

def match_triangles(expected,observed,position_tolerance=.002,uv_tolerance=.0001,normal_tolerance_deg=1.0):
    a=np.asarray(expected).reshape(-1,3,8);b=np.asarray(observed).reshape(-1,3,8)
    assert a.shape==b.shape and np.isfinite(a).all() and np.isfinite(b).all()
    an=np.linalg.norm(a[:,:,5:],axis=2);bn=np.linalg.norm(b[:,:,5:],axis=2)
    assert an.min()>1e-6 and bn.min()>1e-6
    aunit=a[:,:,5:]/an[:,:,None];bunit=b[:,:,5:]/bn[:,:,None]
    centres_a=a[:,:,:3].mean(1);centres_b=b[:,:,:3].mean(1);cell=position_tolerance
    buckets=defaultdict(list)
    for j,key in enumerate(np.floor(centres_b/cell).astype(np.int64)):buckets[tuple(key)].append(j)
    offsets=list(product((-1,0,1),repeat=3));results=[]
    # Test one global triangle winding at a time. Permuting corners individually
    # would hide an orientation or corner-normal defect on coincident faces.
    for winding,permutations in [('preserved',[(0,1,2),(1,2,0),(2,0,1)]),('reversed',[(0,2,1),(2,1,0),(1,0,2)])]:
        edges=[];details={};missing=[]
        for i,key in enumerate(np.floor(centres_a/cell).astype(np.int64)):
            nearby=[j for off in offsets for j in buckets.get(tuple(key+off),())];choices=[]
            for j in nearby:
                for permutation in permutations:
                    q=np.asarray(permutation);delta=abs(a[i,:,:5]-b[j,q,:5])
                    if delta[:,:3].max()>=position_tolerance or delta[:,3:5].max()>=uv_tolerance:continue
                    angle=np.degrees(np.arccos(np.clip(np.sum(aunit[i]*bunit[j,q],axis=1),-1,1)))
                    if angle.max()>=normal_tolerance_deg:continue
                    choices.append(j);details[(i,j)]=(float(delta[:,:3].max()),float(delta[:,3:5].max()),float(angle.max()));break
            edges.append(sorted(set(choices)))
            if not choices:missing.append(i)
        if missing:
            results.append(dict(winding=winding,unmatched_source_triangles=len(missing),examples=missing[:12]));continue
        # Find a perfect bipartite matching so duplicate triangles retain their
        # multiplicity. A nearest-normal lookup alone would not prove this.
        owner={};assigned={}
        def augment(start):
            queue=[start];seen_sources={start};seen_native=set();back={};terminal=None
            for i in queue:
                for j in edges[i]:
                    if j in seen_native:continue
                    seen_native.add(j);back[j]=i
                    if j not in owner:terminal=j;break
                    previous=owner[j]
                    if previous not in seen_sources:seen_sources.add(previous);queue.append(previous)
                if terminal is not None:break
            if terminal is None:return False
            j=terminal
            while True:
                i=back[j];previous=assigned.get(i);owner[j]=i;assigned[i]=j
                if previous is None:break
                j=previous
            return True
        failed=[i for i in sorted(range(len(a)),key=lambda i:len(edges[i])) if not augment(i)]
        if failed:
            results.append(dict(winding=winding,unmatched_source_triangles=len(failed),examples=failed[:12]));continue
        assert len(owner)==len(assigned)==len(a)
        errors=np.asarray([details[(i,j)] for i,j in assigned.items()])
        return dict(result='ORIENTED_TRIANGLE_BIJECTION_PASS',winding=winding,triangles=len(a),maximum_position_error_cm=float(errors[:,0].max()),
          maximum_uv_error=float(errors[:,1].max()),maximum_normal_angle_deg=float(errors[:,2].max()),ambiguous_source_triangles=sum(len(e)>1 for e in edges),
          zero_source_normal_corners=0,zero_native_normal_corners=0)
    return dict(result='ORIENTED_TRIANGLE_BIJECTION_FAIL',trials=results)
