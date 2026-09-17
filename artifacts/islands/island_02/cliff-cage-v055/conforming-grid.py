"""Cut a bounded set of faces, propagating shared edge splits to every neighbour."""
import numpy as np

def cut(v,f,parents,bary,n,offset,eligible=None):
    d=v@n-offset;d[abs(d)<1e-10]=0;df=d[f]
    selected=(df.max(axis=1)>0)&(df.min(axis=1)<0)
    if eligible is not None:selected &= eligible
    faces=f[selected]
    if not len(faces):return v,f,parents,bary,0
    se=np.stack([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]],axis=1).reshape(-1,2)
    se=se[d[se[:,0]]*d[se[:,1]]<0];unique=np.unique(np.sort(se,axis=1),axis=0)
    alpha=d[unique[:,0]]/(d[unique[:,0]]-d[unique[:,1]])
    new=v[unique[:,0]]+(v[unique[:,1]]-v[unique[:,0]])*alpha[:,None]
    axis=np.argmax(abs(n));new[:,axis]-=(new@n-offset)/n[axis]
    # A face outside the field support still receives a split on its shared edge.
    # Omitting this leaves T-junctions along the bounded deformation perimeter.
    size=len(v);keys=unique[:,0].astype(np.int64)*size+unique[:,1]
    edge=np.stack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],axis=1);sortededge=np.sort(edge,axis=2)
    query=sortededge[:,:,0].astype(np.int64)*size+sortededge[:,:,1];index=np.searchsorted(keys,query);safe=np.minimum(index,len(keys)-1);marked=(index<len(keys))&(keys[safe]==query)
    count=marked.sum(axis=1);active=np.flatnonzero(count);ff=f[active];bb=bary[active];mask=marked[active];count=count[active];mids=(size+safe[active]).astype(np.int32)
    dd=d[ff];denom=dd-np.roll(dd,-1,axis=1);t=np.divide(dd,denom,out=np.zeros_like(dd),where=denom!=0)
    mb=bb+(np.roll(bb,-1,axis=1)-bb)*t[:,:,None]
    outfaces=[f[~marked.any(axis=1)]];outbary=[bary[~marked.any(axis=1)]];outparents=[parents[~marked.any(axis=1)]]
    def emit(rows,triplets,weights):
        outfaces.append(triplets);outbary.append(weights);outparents.append(parents[active[rows]])
    for k in range(3):
        rows=np.flatnonzero((count==1)&mask[:,k]);a=k;b=(k+1)%3;c=(k+2)%3
        if len(rows):
            x=ff[rows];w=bb[rows];u=mids[rows,k];bw=mb[rows,k]
            emit(rows,np.c_[x[:,a],u,x[:,c]],np.stack([w[:,a],bw,w[:,c]],1))
            emit(rows,np.c_[u,x[:,b],x[:,c]],np.stack([bw,w[:,b],w[:,c]],1))
        rows=np.flatnonzero((count==2)&~mask[:,k]);a=(k+2)%3;b=(a+1)%3;c=(a+2)%3
        if len(rows):
            x=ff[rows];w=bb[rows];u=mids[rows,a];vv=mids[rows,c];bu=mb[rows,a];bv=mb[rows,c]
            emit(rows,np.c_[x[:,a],u,vv],np.stack([w[:,a],bu,bv],1))
            emit(rows,np.c_[u,x[:,b],x[:,c]],np.stack([bu,w[:,b],w[:,c]],1))
            emit(rows,np.c_[u,x[:,c],vv],np.stack([bu,w[:,c],bv],1))
    rows=np.flatnonzero(count==3)
    if len(rows):
        x=ff[rows];w=bb[rows];u=mids[rows];bw=mb[rows]
        for k in range(3):
            prev=(k+2)%3;emit(rows,np.c_[x[:,k],u[:,k],u[:,prev]],np.stack([w[:,k],bw[:,k],bw[:,prev]],1))
        emit(rows,u,bw)
    return np.r_[v,new],np.concatenate(outfaces),np.concatenate(outparents),np.concatenate(outbary),len(new)
