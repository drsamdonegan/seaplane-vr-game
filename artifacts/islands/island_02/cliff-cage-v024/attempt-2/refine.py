"""Conforming edge bisection with face-local UV interpolation and source provenance."""
from pathlib import Path
import numpy as np,runpy
H=Path(__file__).parent

def uv_seams(f,uv):
    edges=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
    values=np.concatenate([uv[:,[0,1]],uv[:,[1,2]],uv[:,[2,0]]])
    reverse=edges[:,0]>edges[:,1];edges[reverse]=edges[reverse,::-1];values[reverse]=values[reverse,::-1]
    order=np.lexsort((edges[:,1],edges[:,0]));edges=edges[order];values=values[order]
    assert len(edges)%2==0 and np.array_equal(edges[::2],edges[1::2]),'Unpaired mesh edge'
    gap=np.max(abs(values[::2]-values[1::2]),axis=(1,2))
    return {tuple(e) for e in edges[::2][gap>0.000002]}

def run(v,n,f,uv,raw,top,q,evaluate,cap_mask):
    count=len(v);original_n=n.copy();current=v.astype(float);chart=raw.astype(float)
    eligible=np.any(v!=n,axis=1);eligible[33640:]=False
    parent=np.arange(len(f),dtype=np.int32);seams=uv_seams(f,uv);original_seams=len(seams);history=[]
    control=np.flatnonzero(eligible)
    assert np.max(np.linalg.norm(evaluate(chart[control],current[control],top[control])-n[control],axis=1))<0.00003
    def errors():
        exposed_mask=~cap_mask[parent]
        if q.get('defer_full_weight_refinement_to_exact_clipping',False):
            # These exact same triangles are partitioned along every cage edge
            # by clip-creases.py next. Adaptive samples inside them duplicate that
            # partition and introduce thousands of tiny intersections. Retain the
            # adaptive pass on ALL un-clipped fade/perimeter triangles instead.
            status=runpy.run_path(str(H/'evaluator.py'))['diagnostic'](q,current,top,chart)
            changed=np.any(n!=current,axis=1)
            exact=np.all(status['weight'][f]>.999999,axis=1)&np.all(changed[f],axis=1)&exposed_mask
            exposed_mask &= ~exact
        exposed=f[exposed_mask]
        edges=np.unique(np.sort(np.concatenate([exposed[:,[0,1]],exposed[:,[1,2]],exposed[:,[2,0]]]),axis=1),axis=0)
        edges=edges[np.all(eligible[edges],axis=1)]
        error=np.zeros(len(edges));a,b=edges.T
        for t in q['adaptive']['sample_fractions']:
            expected=evaluate(chart[a]*(1-t)+chart[b]*t,current[a]*(1-t)+current[b]*t,top[a]*(1-t)+top[b]*t)
            actual=n[a].astype(float)*(1-t)+n[b].astype(float)*t
            error=np.maximum(error,np.linalg.norm(expected-actual,axis=1))
        return edges,error
    for iteration in range(q['adaptive']['max_rounds']+1):
        edges,error=errors();length=np.linalg.norm(current[edges[:,0]]-current[edges[:,1]],axis=1)
        mark=(error>q['adaptive']['edge_error_m'])&(length>q['adaptive']['minimum_edge_m'])
        history.append(dict(round=iteration,vertices=len(n),triangles=len(f),eligible_edges=len(edges),marked_edges=int(mark.sum()),maximum_sample_error_m=float(error.max()),error_m_percentiles=np.percentile(error,[50,90,95,99,100]).tolist(),edges_above25cm=int((error>.25).sum())))
        if iteration==q['adaptive']['max_rounds'] or not mark.any():break
        selected=edges[mark];assert len(n)+len(selected)-count<=q['adaptive']['maximum_added_vertices_per_mesh']
        new_current=current[selected].mean(1);new_chart=chart[selected].mean(1);new_top=top[selected].mean(1)
        new_n=evaluate(new_chart,new_current,new_top).astype(np.float32)
        mids={tuple(e):len(n)+j for j,e in enumerate(selected)}
        for e,index in mids.items():
            if e in seams:
                seams.remove(e);seams.update((tuple(sorted((e[0],index))),tuple(sorted((index,e[1])))))
        n=np.concatenate([n,new_n]);current=np.concatenate([current,new_current]);chart=np.concatenate([chart,new_chart]);top=np.r_[top,new_top];eligible=np.r_[eligible,np.ones(len(selected),bool)]
        triangles=[];texcoords=[];parents=[]
        for tri,tex,p in zip(f,uv,parent):
            ids=[mids.get(tuple(sorted((int(tri[k]),int(tri[(k+1)%3])))),-1) for k in range(3)]
            hits=sum(i>=0 for i in ids)
            if hits==0:
                triangles.append(tri);texcoords.append(tex);parents.append(p);continue
            if hits<3:
                # Rotate so a single cut is AB, or the two cuts are AB and BC.
                k=next(k for k in range(3) if ids[k]>=0 and (hits==1 or ids[(k+1)%3]>=0))
                tri=np.roll(tri,-k);tex=np.roll(tex,-k,axis=0);ids=ids[k:]+ids[:k]
            verts=list(tri)+ids;uvs=list(tex)+[(tex[k]+tex[(k+1)%3])*.5 for k in range(3)]
            if hits==1:parts=[(0,3,2),(3,1,2)]
            elif hits==2:
                parts=[(1,4,3)]
                if np.linalg.norm(n[verts[0]]-n[verts[4]])<=np.linalg.norm(n[verts[3]]-n[verts[2]]):parts += [(0,3,4),(0,4,2)]
                else:parts += [(0,3,2),(3,4,2)]
            else:parts=[(0,3,5),(3,1,4),(5,4,2),(3,4,5)]
            for part in parts:
                triangles.append([verts[k] for k in part]);texcoords.append([uvs[k] for k in part]);parents.append(p)
        f=np.asarray(triangles,np.int32);uv=np.asarray(texcoords,np.float32);parent=np.asarray(parents,np.int32)
        assert uv_seams(f,uv)<=seams,'Refinement introduced a material UV seam'
        assert np.array_equal(n[:count],original_n),'Existing trial vertices must remain exact'
    # Reference positions are interpolation provenance, not serialized render
    # positions. Keep double precision so tiny valid parent-plane fragments do
    # not reverse when this independent bookkeeping is quantized prematurely.
    return dict(vertices=n,triangles=f,uv=uv,parents=parent,reference_vertices=current,chart=chart,top=top,
        records=history,original_vertex_count=count,added_vertices=len(n)-count,original_uv_seams=original_seams,final_uv_seams=len(uv_seams(f,uv)))
