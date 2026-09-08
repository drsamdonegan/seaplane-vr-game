"""Final structural source trial: replace one connected wall patch, preserve its seam."""
from pathlib import Path
import bpy, math, json, hashlib, collections
import numpy as np
from mathutils import Vector, geometry, noise
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/cliff-structure-v3'

def smooth(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)

def prepare():
    assert not OUT.exists(),'Preserve prior trial'
    src=ROOT/'artifacts/environment/cliff-projection-v1/CliffProjection.blend'
    bpy.ops.wm.open_mainfile(filepath=str(src));o=bpy.data.objects['SM_NAV_InteriorCliff_02_A'];m=o.data
    oldverts=[v.co.copy() for v in m.vertices];oldfaces=[list(p.vertices) for p in m.polygons]
    selection=set()
    for p in m.polygons:
        c=p.center;a=math.degrees(math.atan2(c.y-100,c.x));r=math.hypot(c.x,c.y-100)
        if 57<a<84 and 5<c.z<34 and 75<r<125:selection.add(p.index)
    edgefaces=collections.defaultdict(list)
    for p in m.polygons:
        for e in p.edge_keys:edgefaces[e].append(p.index)
    border=[e for e,ps in edgefaces.items() if sum(i in selection for i in ps)==1]
    adj=collections.defaultdict(list)
    for a,b in border:adj[a].append(b);adj[b].append(a)
    assert all(len(v)==2 for v in adj.values())
    ring=[min(adj)];prev=None;current=ring[0]
    while True:
        nxt=next(i for i in adj[current] if i!=prev)
        if nxt==ring[0]:break
        assert nxt not in ring
        ring.append(nxt);prev,current=current,nxt
    assert len(ring)==len(adj),'Need exactly one boundary loop'
    params=[Vector((math.atan2(oldverts[i].y-100,oldverts[i].x)*100,oldverts[i].z)) for i in ring]
    signed=sum(params[i].x*params[(i+1)%len(params)].y-params[(i+1)%len(params)].x*params[i].y for i in range(len(params)))
    if signed<0:ring.reverse();params.reverse()
    nbound=len(params);coords=list(params)
    seg_a=np.array(params);seg_b=np.roll(seg_a,-1,axis=0);seg=seg_b-seg_a
    def edge_distance(q):
        q=np.asarray(q,dtype=np.float64)
        t=np.clip(np.sum((q-seg_a)*seg,axis=1)/np.maximum(np.sum(seg*seg,axis=1),1e-20),0,1)
        return float(np.min(np.linalg.norm(q-(seg_a+seg*t[:,None]),axis=1)))
    def inside(q):
        x,y=q;odd=False
        for a,b in zip(seg_a,seg_b):
            if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:odd=not odd
        return odd
    for iz,z in enumerate(np.arange(float(seg_a[:,1].min())+.3,float(seg_a[:,1].max()),.45)):
        for u in np.arange(float(seg_a[:,0].min())+.3+(iz%2)*.225,float(seg_a[:,0].max()),.45):
            q=Vector((u,z))
            if inside(q) and edge_distance(q)>.18:coords.append(q)
    cdt=geometry.delaunay_2d_cdt(coords,[],[list(range(nbound))],1,1e-7,True)
    points,_,tris,orig,_,_=cdt
    assert all(len(t)==3 for t in tris)
    # Boundary vertices must survive exactly and must not be split or merged.
    boundary_map={}
    for i,ids in enumerate(orig):
        b=[v for v in ids if v<nbound]
        assert len(b)<=1
        if b:boundary_map[i]=ring[b[0]]
    assert len(boundary_map)==nbound
    newverts=[v.copy() for v in oldverts];mapping={};max_delta=0
    for i,q in enumerate(points):
        if i in boundary_map:mapping[i]=boundary_map[i];continue
        u,z=q;theta=u/100;direction=Vector((math.cos(theta),math.sin(theta),0))
        hit,loc,_,_=o.ray_cast(Vector((0,100,z)),direction,distance=500)
        assert hit,'New patch point must lie on original wall'
        original_r=math.hypot(loc.x,loc.y-100)
        hits=[]
        for h in [5,34]:
            ok,pos,_,_=o.ray_cast(Vector((0,100,h)),direction,distance=500)
            assert ok;hits.append(math.hypot(pos.x,pos.y-100))
        base=hits[0]+(hits[1]-hits[0])*(z-5)/29
        # Irregular broken relief with multiple scales, not continuous sinusoidal grooves.
        relief=.7*noise.noise(Vector((u*.19,z*.14,7)))+.22*noise.noise(Vector((u*.71,z*.9,11)))
        blend=smooth(0,3,edge_distance(q));radius=original_r+(base+relief-original_r)*blend
        max_delta=max(max_delta,abs(radius-original_r))
        mapping[i]=len(newverts);newverts.append(Vector((radius*direction.x,100+radius*direction.y,z)))
    kept=[i for i in range(len(oldfaces)) if i not in selection]
    combined=[oldfaces[i] for i in kept];patch=[]
    for t in tris:
        f=[mapping[i] for i in t];a,b,c=[newverts[j] for j in f];normal=(b-a).cross(c-a)
        centre=(a+b+c)/3;outward=Vector((-centre.x,100-centre.y,0))
        if normal.dot(outward)<0:f.reverse()
        assert normal.length>1e-8
        patch.append(f)
    combined+=patch
    # Every seam edge occurs once on each side; no new open or non-manifold edges.
    counts=collections.Counter(tuple(sorted((f[i],f[(i+1)%len(f)]))) for f in combined for i in range(len(f)))
    assert all(counts[tuple(sorted(e))]==2 for e in border)
    assert sum(n>2 for n in counts.values())==sum(len(ps)>2 for ps in edgefaces.values())
    assert {e for e,n in counts.items() if n==1}=={e for e,ps in edgefaces.items() if len(ps)==1}
    rebuilt=bpy.data.meshes.new('CliffStructurePatchMesh');rebuilt.from_pydata(newverts,[],combined);rebuilt.update()
    for material in m.materials:rebuilt.materials.append(material)
    for j,oldid in enumerate(kept):rebuilt.polygons[j].material_index=m.polygons[oldid].material_index;rebuilt.polygons[j].use_smooth=m.polygons[oldid].use_smooth
    for p in list(rebuilt.polygons)[len(kept):]:p.use_smooth=True
    for layer in m.uv_layers:
        uv=rebuilt.uv_layers.new(name=layer.name)
        for j,oldid in enumerate(kept):
            for dest,source in zip(rebuilt.polygons[j].loop_indices,m.polygons[oldid].loop_indices):uv.data[dest].uv=layer.data[source].uv
        for p in list(rebuilt.polygons)[len(kept):]:
            for loop in p.loop_indices:
                v=rebuilt.vertices[rebuilt.loops[loop].vertex_index].co
                uv.data[loop].uv=(math.atan2(v.y-100,v.x)*100/19.0114,v.z/19.0114)
    o.data=rebuilt
    mat=bpy.data.materials.new('StructureNeutralClay');mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.4,.4,.4,1);bs.inputs['Roughness'].default_value=.9
    bpy.context.scene.view_layers[0].material_override=mat
    OUT.mkdir(parents=True);bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffStructure.blend'))
    result=dict(source_cycle=3,source_cap=3,native_cycles=0,removed_faces=len(selection),new_faces=len(patch),boundary_vertices_preserved=nbound,original_open_edges_preserved=True,new_nonmanifold_edges=0,unchanged_faces=len(kept),original_vertex_coordinates_preserved=True,max_profile_change_m=max_delta,source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),candidate_sha256=hashlib.sha256((OUT/'CliffStructure.blend').read_bytes()).hexdigest(),verdict='PENDING_VISUAL_REVIEW',lightmap_uv_qualified=False,runtime_collision_accepted=False,note='Old unused patch vertices retained; new lightmap UVs are provisional. Source only, no Unreal import.')
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');return result

def render():
    s=bpy.context.scene;s.camera.location=(0,100,3);s.camera.rotation_euler=(Vector((110,235,20))-s.camera.location).to_track_quat('-Z','Y').to_euler()
    s.cycles.device='CPU';s.cycles.samples=16;s.render.threads_mode='FIXED';s.render.threads=8
    s.render.filepath=str(ROOT/'gates/cliff-structure/trial3-clay.png');bpy.ops.render.render(write_still=True)
    return dict(render=s.render.filepath)
