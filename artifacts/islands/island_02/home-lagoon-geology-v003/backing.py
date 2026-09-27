"""Read-only source comparison for the shared historical aircraft backing."""
from pathlib import Path
import bpy,numpy as np,json,math,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent

def tree(path):
    d=np.load(path);return BVHTree.FromPolygons(d['vertices'].tolist(),d['triangles'].tolist(),all_triangles=True)

def author():
    source=H/'HomeLagoonBeach.blend';assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    data=np.load(H/'backing-source.npz');v=data['vertices'];f=data['triangles'];newdata=np.load(H/'Beach02A/geometry.npz');nv=newdata['vertices'];nf=newdata['triangles']
    original=tree(H/'backing-source.npz');oldface=tree(H/'SM_CliffStructure_02A-source.npz');newface=tree(H/'Beach02A/geometry.npz')
    def ray(t,angle,z):
        p,_,face,dist=t.ray_cast(Vector((0,52.5,z)),Vector((math.cos(angle),math.sin(angle),0)),250);return (dist,face) if p is not None else (None,None)
    # Only discard superseded front triangles. Keep every retained original vertex
    # exact, including the back, end caps and all submerged backing faces.
    match=np.zeros(len(v),bool)
    for i,(x,y,z) in enumerate(v):
        if z<=2.5 or z>=40:continue
        a=math.atan2(y-52.5,x);r=math.hypot(x,y-52.5)
        if not 41<math.degrees(a)<92:continue
        surface,_=ray(oldface,a,z)
        if surface is not None and abs(r-surface)<.75:match[i]=True
    removed=match[f].all(1)
    # The replacement is the exact complete new above-water surface, with its
    # original fixed perimeter. The existing query wall remains a separate actor.
    added=nf[(nv[nf,2]>2.5).all(1)]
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
    (H/'backing-comparison-rays.json').write_text(json.dumps(checks,indent=2))
    assert not violations and not misses and max(outside_errors)<.002,result
    assert np.array_equal(combined[combined_f[:int((~removed).sum())]],v[f[~removed]])
    # Remove loose vertices so exported/native bounds describe the actual faces.
    used=np.unique(combined_f);remap=np.full(len(combined),-1,int);remap[used]=np.arange(len(used))
    combined=combined[used];combined_f=remap[combined_f]
    assert np.array_equal(combined[combined_f[:int((~removed).sum())]],v[f[~removed]])
    np.savez_compressed(H/'backing-geometry.npz',vertices=combined,triangles=combined_f,removed_original_faces=removed)
    for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
    m=bpy.data.meshes.new('HomeLagoonBacking_03');m.from_pydata(combined.tolist(),[],combined_f.tolist());m.update();ob=bpy.data.objects.new(m.name,m);bpy.context.scene.collection.objects.link(ob)
    blend=H/'HomeLagoonBacking.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)
    m.vertices.foreach_set('co',(np.array([p.co[:] for p in m.vertices])*100).ravel());m.update();ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01;file=H/'HomeLagoonBacking_03.fbx'
    assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(file),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=False,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
    cm=np.array([p.co[:] for p in m.vertices]);result.update(result='EXACT_FRONT_BACKING_SAVED',file=str(file),sha256=hashlib.sha256(file.read_bytes()).hexdigest(),blend_sha256=hashlib.sha256(blend.read_bytes()).hexdigest(),triangles=len(combined_f),bounds_cm=[cm.min(0).tolist(),cm.max(0).tolist()])
    (H/'backing-export.json').write_text(json.dumps(result,indent=2));(H/'backing-rays.json').write_text(json.dumps(checks,indent=2))
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False);return {k:v for k,v in result.items() if k not in ['violations','coverage_misses']}
