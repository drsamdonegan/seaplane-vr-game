"""Blender MCP: fit one coastal scan at uniform scale along the eastern wall."""
from pathlib import Path
import bpy,bmesh,numpy as np,math,json,hashlib,heapq
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/cliff-mass-v8'
SOURCE=ROOT/'artifacts/environment/coastal-cliff-02-source/coastal_cliff_02_4k.blend'
BACKING=ROOT/'artifacts/environment/cliff-structure-v8/CliffStructure.blend'

def main(revision=8):
    global OUT
    assert revision in [8,9]
    OUT=ROOT/('artifacts/environment/cliff-mass-v'+str(revision))
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
    assert not OUT.exists()
    with bpy.data.libraries.load(str(BACKING),link=False) as (src,dst):dst.objects=['SM_NAV_InteriorCliff_01']
    for o in dst.objects:bpy.context.scene.collection.objects.link(o)
    wall=bpy.data.objects['SM_NAV_InteriorCliff_01'];scan=bpy.data.objects['coastal_cliff_02_LOD3']
    angles=np.radians(np.arange(-59,-11.99,.25));fits=[]
    for a in angles:
        samples=[];direction=Vector((math.cos(a),math.sin(a),0))
        for z in np.arange(2,25,.5):
            hit,p,n,f=wall.ray_cast(Vector((0,100,float(z))),direction,distance=350)
            if hit:samples.append((z,math.hypot(p.x,p.y-100)*.7))
        assert len(samples)>25
        fits.append(np.polyfit(np.array(samples)[:,0],np.array(samples)[:,1],1))
    fits=np.array(fits);radius=fits[:,0]*7+fits[:,1]
    xy=radius[:,None]*np.stack((np.cos(angles),np.sin(angles)),axis=1)
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
    candidate=scan.copy();candidate.data=scan.data.copy();candidate.name='SM_CliffMass_01';bpy.context.scene.collection.objects.link(candidate)
    m=candidate.data;original=np.array([v.co[:] for v in m.vertices]);scale=min(2.,(arc[-1]-3)/(original[:,0].max()-original[:,0].min()))
    start=1.5;xmin=float(original[:,0].min());edges={};adj=[[] for _ in original]
    for f in m.polygons:
        for edge in f.edge_keys:edges[edge]=edges.get(edge,0)+1
    boundary={v for e,c in edges.items() if c==1 for v in e};assert len(boundary)==779
    for a,b in edges:
        distance=float(np.linalg.norm(original[a]-original[b])*scale);adj[a].append((b,distance));adj[b].append((a,distance))
    distance=np.full(len(original),np.inf);queue=[]
    for i in boundary:distance[i]=0;heapq.heappush(queue,(0,i))
    while queue:
        d,i=heapq.heappop(queue)
        if d!=distance[i]:continue
        for j,length in adj[i]:
            if d+length<distance[j]:distance[j]=d+length;heapq.heappush(queue,(d+length,j))
    # Rigidly rotate the scan's overall backward lean; do not stretch its height.
    rotation=math.atan(.6);co,si=math.cos(rotation),math.sin(rotation)
    transformed=[];buried=[];missing=[]
    for i,(x,y,z) in enumerate(original):
        s=start+(x-xmin)*scale;a=float(np.interp(s,arc,angles))
        yy=(y*co-z*si)*scale;zz=(y*si+z*co)*scale+.2
        fitted=float(np.interp(a,angles,fits[:,0])*zz+np.interp(a,angles,fits[:,1]));target=fitted+yy-1 if revision==8 else fitted+yy*.45-.2
        hit,p,n,f=wall.ray_cast(Vector((0,100,float(zz))),Vector((math.cos(a),math.sin(a),0)),distance=350)
        old=math.hypot(p.x,p.y-100)*.7 if hit else fitted
        t=float(np.clip(distance[i]/2,0,1));t=t*t*(3-2*t)
        if revision==9:
            target=min(target,old-.25)
            left=float(np.clip((x-xmin)*scale/10,0,1));right=float(np.clip((original[:,0].max()-x)*scale/10,0,1))
            t*=left*left*(3-2*left)*right*right*(3-2*right)
        r=target*t+(old+.3)*(1-t)
        transformed.append((r*math.cos(a)/.7,100+r*math.sin(a)/.7,zz))
        if i in boundary:
            if hit:buried.append(r-old)
            else:missing.append(dict(index=i,angle=math.degrees(a),height=zz))
    assert not missing,missing[:8]
    assert min(buried)>.299
    m.vertices.foreach_set('co',np.array(transformed).ravel())
    for key in ['custom_normal','sharp_edge']:
        attr=m.attributes.get(key)
        if attr:m.attributes.remove(attr)
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
    for f in m.polygons:f.use_smooth=True
    m.update()
    OUT.mkdir(parents=True)
    for image in bpy.data.images:
        if image.filepath:image.filepath=bpy.path.abspath(image.filepath)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffMass.blend'))
    result=dict(result='SOURCE_CANDIDATE',source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),backing_sha256=hashlib.sha256(BACKING.read_bytes()).hexdigest(),triangles=len(m.polygons),vertices=len(m.vertices),uniform_scan_scale=scale,scan_lean_rotation_degrees=math.degrees(rotation),arc_m=arc[-1],used_arc_m=(original[:,0].max()-original[:,0].min())*scale,boundary=len(boundary),boundary_burial_min_m=min(buried),bounds=[np.min(transformed,axis=0).tolist(),np.max(transformed,axis=0).tolist()],native_changed=False)
    result.update(radial_relief_multiplier=1. if revision==8 else .45,end_transition_world_m=0 if revision==8 else 10,interior_backing_clearance_m=None if revision==8 else .25)
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');return result
