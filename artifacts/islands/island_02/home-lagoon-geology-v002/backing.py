"""Read-only source comparison for the shared historical aircraft backing."""
from pathlib import Path
import bpy,numpy as np,json,math,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent

def tree(path):
    d=np.load(path);return BVHTree.FromPolygons(d['vertices'].tolist(),d['triangles'].tolist(),all_triangles=True)

def inspect():
    old=tree(H/'backing-source.npz');walls=[tree(H/'Beach02A/geometry.npz'),tree(H.with_name('home-lagoon-geology-v001')/'faired-geometry.npz')]
    previous=[tree(H/'SM_CliffStructure_02A-source.npz'),tree(H.with_name('home-lagoon-geology-v001')/'faired-geometry.npz')]
    def radius(t,a,z):
        p,_,_,dist=t.ray_cast(Vector((0,52.5,z)),Vector((math.cos(a),math.sin(a),0)),250);return dist if p is not None else None
    rows=[];protrusions=[];uncovered=[]
    for degrees in np.arange(-5,90,.6):
        a=math.radians(degrees)
        for z in [0,1,3,6,10,15,20,25,30,35,40]:
            oldr=radius(old,a,z);values=[radius(t,a,z) for t in walls];values=[x for x in values if x is not None]
            if oldr is None or not values:continue
            target=min(values);olds=[radius(t,a,z) for t in previous];olds=[x for x in olds if x is not None]
            delta=target-min(olds) if olds else None;row=dict(angle=float(degrees),height=z,backing=oldr,target=target,protrusion_m=target-oldr,visible_change_m=delta);rows.append(row)
            if target-oldr>.02 and (delta is None or abs(delta)>.002):protrusions.append(row)
    report=dict(result='SHARED_BACKING_INSPECTED',rays=len(rows),newly_exposed_protrusions=len(protrusions),maximum_protrusion_m=max([r['protrusion_m'] for r in protrusions] or [0]),protrusions=protrusions,rows=rows)
    (H/'backing-inspection.json').write_text(json.dumps(report,indent=2));return {k:v for k,v in report.items() if k not in ['rows','protrusions']}

def rejected_displacement():
    source=H/'HomeLagoonFourWalls.blend';assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    data=np.load(H/'backing-source.npz');v=data['vertices'];f=data['triangles'];before=v.copy();original=tree(H/'backing-source.npz');oldface=tree(H/'SM_CliffStructure_02A-source.npz');newface=tree(H/'Beach02A/geometry.npz')
    def ray(t,angle,z):
        p,_,face,dist=t.ray_cast(Vector((0,52.5,z)),Vector((math.cos(angle),math.sin(angle),0)),250);return (dist,face) if p is not None else (None,None)
    boundary_edges=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);boundary_edges,counts=np.unique(boundary_edges,axis=0,return_counts=True);assert counts.max()==2
    fixed=np.zeros(len(v),bool);fixed[np.unique(boundary_edges[counts==1])]=True;fixed[v[:,2]<=.3]=True
    changed=[]
    for i,(x,y,z) in enumerate(v):
        if fixed[i] or not 41<math.degrees(math.atan2(y-52.5,x))<92:continue
        a=math.atan2(y-52.5,x);r=math.hypot(x,y-52.5);o,_=ray(oldface,a,z);n,_=ray(newface,a,z);b,_=ray(original,a,z)
        if None in [o,n,b] or abs(n-o)<=.002 or abs(r-b)>.3 or r>=n+.4:continue
        rr=n+.4;v[i,:2]=[rr*math.cos(a),52.5+rr*math.sin(a)];changed.append(i)
    assert changed and np.array_equal(v[fixed],before[fixed])
    n0=np.cross(before[f[:,1]]-before[f[:,0]],before[f[:,2]]-before[f[:,0]]);n1=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    moved=np.any(v!=before,axis=1);affected=moved[f].any(1);area=np.linalg.norm(n1,axis=1)*.5
    geometry=dict(changed_vertices=len(changed),affected_triangles=int(affected.sum()),minimum_changed_area_m2=float(area[affected].min()),flipped_changed_triangles=int(((n0*n1).sum(1)[affected]<=0).sum()),maximum_shift_m=float(np.linalg.norm(v-before,axis=1).max()))
    assert area[affected].min()>1e-10 and geometry['flipped_changed_triangles']==0,geometry
    new=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True);checks=[];violations=[]
    for degrees in np.arange(41,92,.3):
        a=math.radians(degrees)
        for z in np.arange(.5,46,.75):
            o,_=ray(oldface,a,z);n,_=ray(newface,a,z);b,_=ray(original,a,z);q,_=ray(new,a,z)
            assert (b is None)==(q is None),('coverage',degrees,z)
            if None in [o,n,b,q]:continue
            changed_surface=abs(n-o)>.002
            row=dict(angle=float(degrees),height=float(z),new_surface=n,previous_surface=o,backing_before=b,backing_after=q)
            checks.append(row)
            if changed_surface and q<n-.02:violations.append(row)
    report=dict(result='BACKING_SOURCE_REVIEW',geometry=geometry,rays=len(checks),protrusions=len(violations),violations=violations,all_original_triangles_retained=True,original_boundary_and_submerged_vertices_exact=True)
    (H/'backing-author.json').write_text(json.dumps(report,indent=2));assert not violations,('Backing still protrudes',len(violations))
    np.savez_compressed(H/'backing-geometry.npz',vertices=v,triangles=f,before=before,changed=moved,boundary=boundary_edges[counts==1])
    for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
    m=bpy.data.meshes.new('HomeLagoonBacking_02');m.from_pydata(v.tolist(),[],f.tolist());m.update();ob=bpy.data.objects.new(m.name,m);bpy.context.scene.collection.objects.link(ob)
    blend=H/'HomeLagoonBacking.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)
    m.vertices.foreach_set('co',(np.array([p.co[:] for p in m.vertices])*100).ravel());m.update();ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
    file=H/'HomeLagoonBacking_02.fbx'
    assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(file),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=False,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
    cm=np.array([p.co[:] for p in m.vertices]);report.update(result='RECESSED_BACKING_SOURCE_SAVED',file=str(file),sha256=hashlib.sha256(file.read_bytes()).hexdigest(),blend_sha256=hashlib.sha256(blend.read_bytes()).hexdigest(),triangles=len(f),bounds_cm=[cm.min(0).tolist(),cm.max(0).tolist()])
    (H/'backing-export.json').write_text(json.dumps(report,indent=2));(H/'backing-rays.json').write_text(json.dumps(checks,indent=2))
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False);return {k:v for k,v in report.items() if k!='violations'}

def author():
    source=H/'HomeLagoonFourWalls.blend';assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    data=np.load(H/'backing-source.npz');v=data['vertices'];f=data['triangles'];newdata=np.load(H/'Beach02A/geometry.npz');nv=newdata['vertices'];nf=newdata['triangles']
    original=tree(H/'backing-source.npz');oldface=tree(H/'SM_CliffStructure_02A-source.npz');newface=tree(H/'Beach02A/geometry.npz')
    def ray(t,angle,z):
        p,_,face,dist=t.ray_cast(Vector((0,52.5,z)),Vector((math.cos(angle),math.sin(angle),0)),250);return (dist,face) if p is not None else (None,None)
    # Only discard superseded front triangles. Keep every retained original vertex
    # exact, including the back, end caps and all submerged backing faces.
    match=np.zeros(len(v),bool)
    for i,(x,y,z) in enumerate(v):
        if z<=2.5:continue
        a=math.atan2(y-52.5,x);r=math.hypot(x,y-52.5)
        if not 41<math.degrees(a)<92:continue
        surface,_=ray(oldface,a,z)
        if surface is not None and abs(r-surface)<.75:match[i]=True
    removed=match[f].all(1)
    # The replacement is the exact complete new above-water surface, with its
    # original fixed perimeter. The existing query wall remains a separate actor.
    added=nf[(nv[nf,2]>2.5).any(1)]
    combined=np.r_[v,nv];combined_f=np.r_[f[~removed],added+len(v)]
    replacement=BVHTree.FromPolygons(combined.tolist(),combined_f.tolist(),all_triangles=True)
    checks=[];violations=[];outside_errors=[];misses=[]
    for degrees in np.arange(-12,95,.3):
        a=math.radians(degrees)
        for z in [-42,-30,-20,-2,.3,1,2.5,*np.arange(3,50,.75)]:
            o,_=ray(oldface,a,z);n,_=ray(newface,a,z);b,_=ray(original,a,z);q,face=ray(replacement,a,z)
            if b is not None and q is None:misses.append([float(degrees),float(z)])
            if b is None or q is None:continue
            row=dict(angle=float(degrees),height=float(z),old_visible=o,new_visible=n,backing_before=b,backing_after=q,face=face)
            checks.append(row)
            if n is not None and o is not None and abs(n-o)>.002 and q<n-.02:violations.append(row)
            if n is None or z<=2.5:outside_errors.append(abs(q-b))
    result=dict(result='EXACT_FRONT_BACKING_REVIEW',original_faces=len(f),retained_original_faces=int((~removed).sum()),removed_front_faces=int(removed.sum()),added_exact_surface_faces=len(added),rays=len(checks),protrusions=len(violations),coverage_misses=misses,maximum_outside_change_m=max(outside_errors),violations=violations)
    (H/'backing-author.json').write_text(json.dumps(result,indent=2))
    assert not violations and not misses and max(outside_errors)<.002,result
    assert np.array_equal(combined[combined_f[:int((~removed).sum())]],v[f[~removed]])
    np.savez_compressed(H/'backing-geometry.npz',vertices=combined,triangles=combined_f,removed_original_faces=removed)
    for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
    m=bpy.data.meshes.new('HomeLagoonBacking_02');m.from_pydata(combined.tolist(),[],combined_f.tolist());m.update();ob=bpy.data.objects.new(m.name,m);bpy.context.scene.collection.objects.link(ob)
    blend=H/'HomeLagoonBacking.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)
    m.vertices.foreach_set('co',(np.array([p.co[:] for p in m.vertices])*100).ravel());m.update();ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01;file=H/'HomeLagoonBacking_02.fbx'
    assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(file),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=False,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
    cm=np.array([p.co[:] for p in m.vertices]);result.update(result='EXACT_FRONT_BACKING_SAVED',file=str(file),sha256=hashlib.sha256(file.read_bytes()).hexdigest(),blend_sha256=hashlib.sha256(blend.read_bytes()).hexdigest(),triangles=len(combined_f),bounds_cm=[cm.min(0).tolist(),cm.max(0).tolist()])
    (H/'backing-export.json').write_text(json.dumps(result,indent=2));(H/'backing-rays.json').write_text(json.dumps(checks,indent=2))
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False);return {k:v for k,v in result.items() if k not in ['violations','coverage_misses']}
