"""Arch surface study: attenuated coarse beds and measured erosion on refined rock faces."""
from pathlib import Path
import importlib.util
import json
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

ROOT=Path(__file__).resolve().parents[2]
def module(name):
    s=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/(name+'.py'))
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
G=module('new_island_massing_geometry_v9')
SCAN=module('new_island_massing_geometry_v11')

def initialize(p):
    G.initialize(p);a=SCAN.field(p);q=p['cliff_revision']['arch_detail']
    # Match the measured signal bandwidth to real mesh spacing to prevent serrated,
    # aliased scan edges. Reflect padding keeps the crop boundary continuous.
    border=64;pad=np.pad(a,border,mode='reflect')
    fx=np.fft.rfftfreq(pad.shape[1])[None,:];fy=np.fft.fftfreq(pad.shape[0])[:,None]
    sx=q['scan_filter_m']*(a.shape[1]-1)/q['scan_width_m'];sy=q['scan_filter_m']*(a.shape[0]-1)/q['scan_height_m']
    SCAN.FIELD=np.fft.irfft2(np.fft.rfft2(pad)*np.exp(-2*np.pi**2*((fx*sx)**2+(fy*sy)**2)),s=pad.shape)[border:-border,border:-border]
def sector(p,index):
    v,f,r=G.CACHE[f'SM_Island02_Sector_{index:02d}'];return v.tolist(),f,r
def floor(p):
    v,f,r=G.CACHE['SM_Island02_LagoonFloor'];return v.tolist(),f,r

def tree(points):
    k=KDTree(len(points))
    for i,v in enumerate(points):k.insert(Vector(v),i)
    k.balance();return k

def refine(values,faces,roles,weights,q):
    """Conforming triangle splits, with no collinear n-gons to retriangulate."""
    v=[np.array(x) for x in values];w=list(weights);passes=[]
    for _ in range(q['maximum_subdivision_passes']):
        incidence={}
        for i,f in enumerate(faces):
            for a,b in zip(f,np.roll(f,-1)):
                incidence.setdefault(tuple(sorted((a,b))),[]).append(i)
        split={}
        for (a,b),adj in incidence.items():
            if min(w[a],w[b])>q['subdivision_weight_minimum'] and all(roles[i]=='rock' for i in adj) and np.linalg.norm(v[a]-v[b])>q['maximum_detail_edge_m']:
                split[a,b]=len(v);v.append((v[a]+v[b])/2);w.append((w[a]+w[b])/2)
        if not split:break
        passes.append(len(split));nf=[];nr=[]
        for f,role in zip(faces,roles):
            mids=[split.get(tuple(sorted((f[j],f[(j+1)%3])))) for j in range(3)]
            count=sum(x is not None for x in mids)
            if count==0:pieces=[f]
            elif count==1:
                j=next(i for i,x in enumerate(mids) if x is not None);a,b,c=[f[(j+i)%3] for i in range(3)];m=mids[j]
                pieces=[(a,m,c),(m,b,c)]
            elif count==2:
                j=mids.index(None);a,b,c=[f[(j+i)%3] for i in range(3)];mb=mids[(j+1)%3];ma=mids[(j+2)%3]
                pieces=[(c,ma,mb)]
                if np.linalg.norm(v[a]-v[mb])<np.linalg.norm(v[b]-v[ma]):pieces.extend([(a,b,mb),(a,mb,ma)])
                else:pieces.extend([(a,b,ma),(b,mb,ma)])
            else:
                a,b,c=f;ab,bc,ca=mids;pieces=[(a,ab,ca),(ab,b,bc),(ca,bc,c),(ab,bc,ca)]
            nf.extend(pieces);nr.extend([role]*len(pieces))
        faces,roles=nf,nr
        if len(faces)>q['maximum_arch_faces']:raise RuntimeError('Arch detail exceeds declared triangle cap')
    return np.array(v),faces,roles,np.array(w),passes

def extra(p):
    s=p['cliff_revision'];q=s['arch_detail'];name=p['arch']['name'];source,faces,roles=G.CACHE[name]
    keys=set(tuple(v) for i in (0,15) for v in np.round(G.CACHE[f'SM_Island02_Sector_{i:02d}'][0],5))
    shared=np.array([tuple(v) in keys for v in np.round(source,5)])
    assert shared.sum()>100
    protected=set(np.flatnonzero(shared|(source[:,2]<=q['protected_height_m'])))
    for f,role in zip(faces,roles):
        if role!='rock' or np.any(source[list(f),2]<=q['protected_height_m']):protected.update(f)
    canopy=json.loads((ROOT/q['canopy_manifest']).read_text())
    roots=tree([r['location_m'][:2]+[r['ground_z_m']] for r in canopy['placements']])
    for i,v in enumerate(source):
        if roots.find(Vector(v))[2]<q['root_protection_radius_m']:protected.add(i)
    anchors=tree(source[sorted(protected)])
    weight=np.array([G.smooth(0,q['protected_edge_fade_m'],anchors.find(Vector(v))[2]) for v in source])
    bm=bmesh.new();verts=[bm.verts.new(v) for v in source]
    for f,role in zip(faces,roles):
        face=bm.faces.new([verts[i] for i in f]);face.material_index=list(p['materials']).index(role)
    bm.normal_update();bm.verts.ensure_lookup_table();bm.verts.index_update()
    layer=bm.verts.layers.float.new('detail_weight')
    verts=list(bm.verts)
    for i,v in enumerate(verts):v[layer]=float(weight[i])
    # Smooth only seaward depth: X/Z, cut profile and protected boundaries are fixed.
    # The constrained graph filter removes dominant regular beds before finer scan relief.
    edges=np.array([[v.index for v in e.verts] for e in bm.edges])
    a,b=np.concatenate([edges,edges[:,::-1]]).T
    delta=source[a]-source[b]
    ew=np.exp(-(delta[:,0]/q['smooth_horizontal_width_m'])**2)
    counts=np.bincount(a,weights=ew,minlength=len(source))
    front=(1-G.smooth(*q['front_fade_y_m'],source[:,1]))*weight*(counts>1e-8)
    y=source[:,1].copy()
    for _ in range(q['smoothing_iterations']):
        average=np.bincount(a,weights=y[b]*ew,minlength=len(source))/np.maximum(counts,1e-9)
        y+=(average-y)*front*q['smoothing_step']
    y=source[:,1]+np.clip(y-source[:,1],-q['maximum_smoothing_m'],q['maximum_smoothing_m'])
    for i,v in enumerate(verts):v.co.y=float(y[i])
    # Refine only interior rock edges. Original bed, non-rock faces and joined ends
    # cannot be subdivided; split interpolation preserves the boundary weighting.
    v=np.array([x.co[:] for x in bm.verts]);bm.free()
    v,detail_faces,detail_roles,w,passes=refine(v,faces,roles,weight,q)
    bm=bmesh.new();verts=[bm.verts.new(x) for x in v]
    for f,role in zip(detail_faces,detail_roles):
        face=bm.faces.new([verts[i] for i in f]);face.material_index=list(p['materials']).index(role)
    bm.normal_update();bm.verts.index_update()
    normals=np.array([x.normal[:] for x in bm.verts])
    ed=np.array([[x.index for x in e.verts] for e in bm.edges]);aa,bb=np.concatenate([ed,ed[:,::-1]]).T
    degree=np.bincount(aa,minlength=len(v))
    for _ in range(q['relief_normal_smoothing_iterations']):
        average=np.stack([np.bincount(aa,weights=normals[bb,j],minlength=len(v))/degree for j in range(3)],axis=1)
        normals=(normals+average)*.5;normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-12)
    # Project measured coastal limestone erosion along the rock surface, including
    # the arch soffit. Broad phase changes avoid synchronised repeated scan rows.
    u=v[:,0]+q['longitudinal_scan_mix']*v[:,1]
    height=(v[:,2]+q['soffit_scan_mix']*v[:,1])/q['scan_height_m']+q['scan_phase']*np.sin(u/q['scan_phase_width_m'])
    strip=np.floor(height/q['scan_overlap']);vertical=height-strip*q['scan_overlap']
    def measured(k,h):
        along=u/q['scan_width_m']+q['scan_crop_shift']*k
        along=1-np.abs(np.mod(along,2)-1)
        return SCAN.sample(p,.06+.88*along,h)
    blend=G.smooth(0,1-q['scan_overlap'],vertical)
    relief=(measured(strip-1,vertical+q['scan_overlap'])*(1-blend)+measured(strip,vertical)*blend)*q['scan_strength']
    limit=np.where(relief<0,q['maximum_recess_m'],q['maximum_projection_m'])
    relief=limit*np.tanh(relief/limit)*w
    for i,vert in enumerate(bm.verts):vert.co=Vector(v[i]+normals[i]*relief[i])
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    nonmanifold=sum(not e.is_manifold for e in bm.edges);volume=bm.calc_volume(signed=True)
    assert nonmanifold==0 and volume>0,(nonmanifold,volume,len(bm.faces),passes)
    values=[v.co[:] for v in bm.verts];out_faces=[tuple(v.index for v in f.verts) for f in bm.faces]
    out_roles=[list(p['materials'])[f.material_index] for f in bm.faces]
    report=dict(original_vertices=len(source),original_triangles=len(faces),protected_vertices=len(protected),shared_vertices=int(shared.sum()),
                subdivision_edges_per_pass=passes,final_vertices=len(values),final_triangles=len(out_faces),
                smoothing_change_quantiles_m=np.quantile(np.abs(y-source[:,1]),[0,.5,.9,.99,1]).tolist(),
                relief_quantiles_m=np.quantile(relief,[0,.01,.5,.99,1]).tolist())
    (ROOT/p['source_directory']/'arch-detail-process.json').write_text(json.dumps(report,indent=2)+'\n')
    bm.free();return [(name,(values,out_faces,out_roles))]
