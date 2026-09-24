"""Blender MCP: reproduce the reviewed source8 wall in its physical collider.

This is collision integration, not another visual revision. Render data is read-only.
"""
from pathlib import Path
import bpy, collections, hashlib, json, math
import numpy as np
from mathutils import Vector, geometry
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/cliff-structure-v8/CliffStructure.blend'
OUT=ROOT/'artifacts/environment/cliff-structure-v8/collision'


def main():
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
    assert not OUT.exists()
    source_hash=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    render=bpy.data.objects['SM_NAV_InteriorCliff_02_A']
    original=bpy.data.objects['COLV_SM_NAV_InteriorCliff_02'];m=original.data
    assert len(render.data.polygons)==315783 and len(m.polygons)==10100
    verts=[v.co.copy() for v in m.vertices];faces=[list(p.vertices) for p in m.polygons]
    selected={p.index for p in m.polygons if 45<math.degrees(math.atan2(p.center.y-100,p.center.x))<85
              and 2<p.center.z<31 and 75<math.hypot(p.center.x,p.center.y-100)<180 and p.center.x<94}
    ef=collections.defaultdict(list)
    for p in m.polygons:
        for e in p.edge_keys:ef[e].append(p.index)
    border=[e for e,fs in ef.items() if sum(f in selected for f in fs)==1]
    adj=collections.defaultdict(list)
    for a,b in border:adj[a].append(b);adj[b].append(a)
    assert len(selected)==892 and len(adj)==108 and all(len(v)==2 for v in adj.values())
    ring=[min(adj)];prev=None;cur=ring[0]
    while True:
        nxt=next(i for i in adj[cur] if i!=prev)
        if nxt==ring[0]:break
        assert nxt not in ring
        ring.append(nxt);prev,cur=cur,nxt
    assert len(ring)==len(adj)
    chart=lambda v:Vector((math.atan2(v.y-100,v.x)*100,v.z))
    params=[chart(verts[i]) for i in ring]
    if sum(a.x*b.y-b.x*a.y for a,b in zip(params,params[1:]+params[:1]))<0:ring.reverse();params.reverse()
    a=np.array(params);b=np.roll(a,-1,axis=0);ab=b-a
    def inside(q):
        x,y=q
        return bool(np.count_nonzero(((a[:,1]>y)!=(b[:,1]>y)) & (x<ab[:,0]*(y-a[:,1])/np.where(ab[:,1]!=0,ab[:,1],1)+a[:,0]))%2)
    def distance(q):
        t=np.clip(np.sum((np.asarray(q)-a)*ab,axis=1)/np.maximum(np.sum(ab*ab,axis=1),1e-20),0,1)
        return float(np.min(np.linalg.norm(np.asarray(q)-(a+ab*t[:,None]),axis=1)))
    def ray(obj,u,z):
        direction=Vector((math.cos(u/100),math.sin(u/100),0))
        eye=Vector((0,100,z));hits=[]
        # The physical 02 volume spans render 02_A and unchanged 02_B.
        objects=[render,bpy.data.objects['SM_NAV_InteriorCliff_02_B']] if obj==render else [obj]
        for item in objects:
            hit,loc,normal,idx=item.ray_cast(eye,direction,distance=300)
            if hit:hits.append(loc)
        assert hits,('Radial collision support missing',obj.name,u,z)
        return min(hits,key=lambda p:(p-eye).length)
    coords=list(params);step=.24
    for iz,z in enumerate(np.arange(a[:,1].min()+step*.61,a[:,1].max(),step)):
        for u in np.arange(a[:,0].min()+step*.61+(iz%2)*step/2,a[:,0].max(),step):
            q=Vector((u,z))
            if inside(q) and distance(q)>.07:coords.append(q)
    points,_,triangles,orig,_,_=geometry.delaunay_2d_cdt(coords,[],[list(range(len(ring)))],1,1e-7,True)
    boundary={i:ring[next(j for j in ids if j<len(ring))] for i,ids in enumerate(orig) if any(j<len(ring) for j in ids)}
    assert len(boundary)==len(ring)
    mapping={};newverts=list(verts);max_displacement=0
    for i,q in enumerate(points):
        if i in boundary:mapping[i]=boundary[i];continue
        u,z=q;target=ray(render,u,z);old=ray(original,u,z)
        # Preserve the coarse original seam; taper only in its narrow outer strip.
        t=min(1,distance(q)/.5);blend=t*t*(3-2*t)
        v=old.lerp(target,blend);mapping[i]=len(newverts);newverts.append(v)
        max_displacement=max(max_displacement,(v-old).length)
    kept=[i for i in range(len(faces)) if i not in selected];newfaces=[faces[i] for i in kept]
    for tri in triangles:
        f=[mapping[i] for i in tri];assert len(set(f))==3
        va,vb,vc=[newverts[i] for i in f];n=(vb-va).cross(vc-va);center=(va+vb+vc)/3
        assert n.length>1e-9
        if n.dot(Vector((-center.x,100-center.y,0)))<0:f.reverse()
        newfaces.append(f)
    counts=collections.Counter(tuple(sorted((f[i],f[(i+1)%3]))) for f in newfaces for i in range(3))
    assert {e for e,n in counts.items() if n==1}=={e for e,fs in ef.items() if len(fs)==1}
    assert sum(n>2 for n in counts.values())==sum(len(fs)>2 for fs in ef.values())
    assert all(counts[e]==len(ef[e]) for e in border)
    mesh=bpy.data.meshes.new('COLV_CliffStructure_02');mesh.from_pydata(newverts,[],newfaces);mesh.update()
    obj=bpy.data.objects.new('COLV_CliffStructure_02',mesh);bpy.context.scene.collection.objects.link(obj)
    tree=BVHTree.FromPolygons(newverts,newfaces,all_triangles=True)
    errors=[];old_errors=[];edge_errors=[]
    # Independent half-cell-offset rays; no vertex-only approximation acceptance.
    for z in np.arange(a[:,1].min()+.137,a[:,1].max(),.31):
        for u in np.arange(a[:,0].min()+.179,a[:,0].max(),.31):
            q=(u,z)
            if not inside(q):continue
            direction=Vector((math.cos(u/100),math.sin(u/100),0));eye=Vector((0,100,z))
            hit,_,_,_=tree.ray_cast(eye,direction,300);assert hit is not None
            target=ray(render,u,z);old=ray(original,u,z);err=(hit-target).length
            if distance(q)>1:
                errors.append(err);old_errors.append((old-target).length)
            else:edge_errors.append(err)
    stats=lambda v:dict(samples=len(v),max_m=float(np.max(v)),p95_m=float(np.percentile(v,95)),mean_m=float(np.mean(v)))
    result=dict(source_sha256=source_hash,render_triangles=315783,original_triangles=10100,
                removed_faces=len(selected),unchanged_faces=len(kept),seam_vertices=len(ring),
                triangles=len(newfaces),vertices=len(newverts),grid_m=step,seam_blend_m=.5,
                max_displacement_m=max_displacement,core=stats(errors),previous_core=stats(old_errors),edge=stats(edge_errors),
                topology_preserved=True,render_unchanged=True,core_limit_m=.15,verdict='PENDING_NATIVE')
    OUT.mkdir();(OUT/'source-check.json').write_text(json.dumps(result,indent=2)+'\n')
    assert max(errors)<=.15,repr(result)
    np.savez_compressed(OUT/'source.npz',vertices=np.asarray(newverts,dtype=np.float32),faces=np.asarray(newfaces,dtype=np.int32))
    obj.hide_render=True
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffCollision.blend'))
    # Only the new collider is exported; the reviewed render mesh is untouched.
    d=obj.copy();d.data=mesh.copy();d.name='COLV_CliffStructure_02_Export';bpy.context.scene.collection.objects.link(d)
    for v in d.data.vertices:v.co*=100
    bpy.ops.object.select_all(action='DESELECT');d.hide_set(False);d.select_set(True);bpy.context.view_layer.objects.active=d
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
    fbx=OUT/'COLV_CliffStructure_02.fbx'
    bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=False,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'CliffCollision.blend'),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and hashlib.sha256(SOURCE.read_bytes()).hexdigest()==source_hash
    result.update(fbx_sha256=hashlib.sha256(fbx.read_bytes()).hexdigest(),blend_sha256=hashlib.sha256((OUT/'CliffCollision.blend').read_bytes()).hexdigest(),source_clean=True)
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
