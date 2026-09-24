"""Conform wall triangles to the shared cage edges; preserve face UV provenance."""
from pathlib import Path
import numpy as np,runpy,math,json
H=Path(__file__).parent

def run(d,q,evaluate,cap_mask):
    f=d['triangles'];uv=d['uv'];parent=d['parents'];chart=d['chart'];ref=d['reference_vertices'];top=d['top'];n=d['vertices']
    diagnostic=runpy.run_path(str(H/'evaluator.py'))['diagnostic'](q,ref,top,chart)
    xy=chart[:,:2]*[1,-1]-q['centre_xy_m'];u=(np.arctan2(xy[:,1],xy[:,0])-math.radians(q['chart_angle_deg']))*q['chart_radius_m'];coords=np.c_[u,ref[:,2]]
    cage=np.load(H/'face-cage.npz');cc=cage['control_coordinates'][cage['control_triangles']];low=cc.min(1);high=cc.max(1)
    spatial=runpy.run_path(str(H/'evaluator.py'))['compiled'](q)
    changed=np.any(n!=ref,axis=1)
    eligible=np.all(diagnostic['weight'][f]>.999999,axis=1)&np.all(changed[f],axis=1)&~cap_mask[parent]
    new_chart=list(chart);new_ref=list(ref);new_top=list(top);new_n=list(n);new_coords=list(coords);needs=[];cache={};cuts={};outputs={};snaps=[];snap_targets={}
    def cross(a,b):return a[0]*b[1]-a[1]*b[0]
    def clean(poly):
        out=[]
        for p,b in poly:
            if not out or np.linalg.norm(p-out[-1][0])>1e-8:out.append((p,b))
        if len(out)>1 and np.linalg.norm(out[0][0]-out[-1][0])<=1e-8:out.pop()
        return out
    def clip(poly,a,b):
        out=[]
        for j,(p,w) in enumerate(poly):
            z,v=poly[(j+1)%len(poly)];s=cross(b-a,p-a);t=cross(b-a,z-a);inside=s>=-1e-10;other=t>=-1e-10
            if inside:out.append((p,w))
            if inside!=other:
                fraction=s/(s-t);out.append((p+(z-p)*fraction,w+(v-w)*fraction))
        return clean(out)
    def vertex(face,p,bary):
        tri=f[face]
        if bary.max()>1-1e-8:return int(tri[np.argmax(bary)])
        point=bary@chart[tri];r=np.linalg.norm(point[:2]*[1,-1]-q['centre_xy_m']);angle=p[0]/q['chart_radius_m']+math.radians(q['chart_angle_deg'])
        point[:2]=(q['centre_xy_m']+r*np.array([math.cos(angle),math.sin(angle)]))*[1,-1]
        source=bary@ref[tri];source[2]=p[1];point[2]=p[1];height=float(bary@top[tri])
        def can_snap(index):
            distance=float(np.linalg.norm(source-new_ref[index]))
            if distance>q.get('intersection_snap_reference_m',0):return False
            target=evaluate(point[None],source[None],np.array([height]))[0]
            if index not in snap_targets:
                snap_targets[index]=evaluate(np.asarray(new_chart[index])[None],np.asarray(new_ref[index])[None],np.array([new_top[index]]))[0]
            render_distance=float(np.linalg.norm(target-snap_targets[index]))
            if render_distance>q.get('intersection_snap_render_m',0):return False
            snaps.append(dict(face=face,to=index,reference_distance_m=distance,render_distance_m=render_distance));return True
        # A new intersection may coincide with a source corner to the precision
        # the renderer can represent. Snap coherently BEFORE UV seam subdivision,
        # rather than create a protected microscopic seam edge and later delete it.
        nearest=int(tri[np.argmax(bary)])
        if can_snap(nearest):return nearest
        zero=np.flatnonzero(abs(bary)<1e-8);edge=None
        if len(zero)==1:
            ends=[k for k in range(3) if k!=zero[0]];a,b=sorted(int(tri[k]) for k in ends);t=float(bary[np.flatnonzero(tri==b)[0]])
            key=('edge',a,b,round(t,9));edge=(a,b,t)
        else:key=('face',face,round(float(p[0]),9),round(float(p[1]),9))
        if key in cache:return cache[key]
        if edge is not None:
            for fraction,existing in cuts.get(edge[:2],[]):
                if can_snap(existing):cache[key]=existing;return existing
        index=len(new_ref);cache[key]=index
        new_chart.append(point);new_ref.append(source);new_top.append(height);new_n.append(bary@n[tri]);new_coords.append(p.copy());needs.append(index)
        if edge is not None:cuts.setdefault(edge[:2],[]).append((edge[2],index))
        return index
    for face in np.flatnonzero(eligible):
        p=coords[f[face]];lo=p.min(0)-1e-9;hi=p.max(0)+1e-9;aa=np.floor(lo/spatial['step']).astype(int);bb=np.floor(hi/spatial['step']).astype(int);possible=set()
        for xx in range(aa[0],bb[0]+1):
            for yy in range(aa[1],bb[1]+1):possible.update(spatial['bins'].get((xx,yy),[]))
        candidates=np.array(sorted(possible),np.int32);candidates=candidates[np.all(high[candidates]>=lo,axis=1)&np.all(low[candidates]<=hi,axis=1)];parts=[]
        for ci in candidates:
            poly=[(p[k].copy(),np.eye(3)[k]) for k in range(3)]
            for a,b in zip(cc[ci],np.roll(cc[ci],-1,axis=0)):
                if len(poly)<3:break
                poly=clip(poly,a,b)
            if len(poly)<3:continue
            for j in range(1,len(poly)-1):
                part=[poly[0],poly[j],poly[j+1]];area=cross(part[1][0]-part[0][0],part[2][0]-part[0][0])
                if area==0:continue
                ids=[vertex(int(face),a,b) for a,b in part]
                if len(set(ids))<3:continue
                # Recompute weights at the retained canonical intersection so all
                # incident faces carry the same seam location after a bounded snap.
                matrix=np.stack((p[1]-p[0],p[2]-p[0]),axis=1);weights=(np.asarray([new_coords[k] for k in ids])-p[0])@np.linalg.inv(matrix).T
                tex=(1-weights.sum(1))[:,None]*uv[face,0]+weights[:,0,None]*uv[face,1]+weights[:,1,None]*uv[face,2]
                parts.append((ids,tex))
        assert parts,('Empty clipped source face',int(face));outputs[int(face)]=parts
    new_chart=np.asarray(new_chart);new_ref=np.asarray(new_ref);new_top=np.asarray(new_top);new_n=np.asarray(new_n)
    new_n[needs]=evaluate(new_chart[needs],new_ref[needs],new_top[needs])
    # Split neighbouring uncut faces along every new edge point, including cap faces.
    final_f=[];final_uv=[];final_parent=[]
    vertices=list(new_n);references=list(new_ref);charts=list(new_chart);tops=list(new_top);coordinates=list(new_coords)
    for face,tri in enumerate(f):
        if face in outputs:parts=outputs[face]
        else:
            perimeter=[];tex=[];has_cut=False
            for k in range(3):
                a=int(tri[k]);b=int(tri[(k+1)%3]);perimeter.append(a);tex.append(uv[face,k]);lo,hi=sorted((a,b));points=sorted(set(cuts.get((lo,hi),[])),reverse=a>b)
                for fraction,index in points:
                    t=fraction if a<b else 1-fraction;perimeter.append(index);tex.append(uv[face,k]*(1-t)+uv[face,(k+1)%3]*t);has_cut=True
            if not has_cut:parts=[(tri,uv[face])]
            else:
                centre=len(vertices);position=new_n[tri].mean(0);reference=new_ref[tri].mean(0)
                vertices.append(position);references.append(reference);charts.append(new_chart[tri].mean(0));tops.append(float(new_top[tri].mean()));coordinates.append(np.asarray(new_coords)[tri].mean(0));texture=uv[face].mean(0)
                parts=[([perimeter[k],perimeter[(k+1)%len(perimeter)],centre],[tex[k],tex[(k+1)%len(tex)],texture]) for k in range(len(perimeter))]
        for ids,t in parts:final_f.append(ids);final_uv.append(t);final_parent.append(parent[face])
    result=dict(d);result.update(vertices=np.asarray(vertices,np.float32),reference_vertices=np.asarray(references,np.float64),chart=np.asarray(charts),top=np.asarray(tops),triangles=np.asarray(final_f,np.int32),uv=np.asarray(final_uv,np.float32),parents=np.asarray(final_parent,np.int32),crease_vertices=len(vertices)-len(n),crease_clipped_faces=int(eligible.sum()))
    result['crease_coordinates']=np.asarray(coordinates)
    result['intersection_snaps']=dict(count=len(snaps),maximum_reference_distance_m=max((s['reference_distance_m'] for s in snaps),default=0),maximum_render_distance_m=max((s['render_distance_m'] for s in snaps),default=0))
    (H/'intersection-snaps.json').write_text(json.dumps(snaps,indent=2)+'\n')
    # Distinct exact intersections can round to the same serialized float32 vertex.
    # Weld only added points, retaining every existing vertex and its displacement.
    seen={p.tobytes():i for i,p in reversed(list(enumerate(result['vertices'][:len(n)])))};remap=np.arange(len(vertices));welded=0
    for i in range(len(n),len(vertices)):
        key=result['vertices'][i].tobytes()
        if key in seen:remap[i]=seen[key];welded+=1
        else:seen[key]=i
    ff=remap[result['triangles']];keep=(ff[:,0]!=ff[:,1])&(ff[:,1]!=ff[:,2])&(ff[:,2]!=ff[:,0]);ff=ff[keep]
    used=np.unique(np.r_[np.arange(len(n)),ff.ravel()]);indices=np.full(len(vertices),-1,np.int32);indices[used]=np.arange(len(used))
    for key in ('vertices','reference_vertices','chart','top','crease_coordinates'):result[key]=result[key][used]
    result['triangles']=indices[ff];result['uv']=result['uv'][keep];result['parents']=result['parents'][keep];result['crease_vertices']=len(used)-len(n);result['serialized_duplicate_points_welded']=welded
    assert np.array_equal(result['vertices'][:len(n)],n)
    # Adjacent clipped pieces can retain an extra collinear cage vertex. Split the
    # opposite long edge at that existing vertex, preserving positions and UV provenance.
    try:result=runpy.run_path(str(H/'conform-junctions.py'))['run'](result,q)
    except Exception:
        np.savez_compressed(H/'junction-failure.npz',**{k:v for k,v in result.items() if isinstance(v,np.ndarray)},metadata_json=np.array(json.dumps({k:v for k,v in result.items() if not isinstance(v,np.ndarray)})),unwelded_vertices=np.asarray(vertices,np.float32),unwelded_triangles=np.asarray(final_f,np.int32),weld_remap=remap,used=used)
        raise
    # Every edge must still have exactly two incident triangles before cap replacement.
    ff=result['triangles'];edges=np.sort(np.concatenate([ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]]]),axis=1);ee,counts=np.unique(edges,axis=0,return_counts=True)
    if not np.all(counts==2):
        bad=ee[counts!=2];record=dict(welded=welded,bad_edges=bad.tolist(),counts=counts[counts!=2].tolist(),positions=result['vertices'][bad].tolist())
        (H/'clip-edge-failure.json').write_text(json.dumps(record,indent=2)+'\n')
        np.savez_compressed(H/'clip-failure.npz',vertices=result['vertices'],triangles=ff,parents=result['parents'],reference=result['reference_vertices'],unwelded_vertices=np.asarray(vertices,np.float32),unwelded_triangles=np.asarray(final_f,np.int32),weld_remap=remap,used=used)
    assert np.all(counts==2),'Crease clipping left unmatched edges'
    return result
