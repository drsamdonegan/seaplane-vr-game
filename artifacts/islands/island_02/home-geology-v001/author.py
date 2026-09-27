"""Blender MCP: continuous eastern coastal limestone, with exact open boundaries."""
from pathlib import Path
import bpy,bmesh,numpy as np,math,json,hashlib,runpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
H=Path(__file__).parent
R=Path('C:/Users/User/Desktop/seaplane-vr-game')
SOURCE=R/'artifacts/environment/outer-cliff-lighting-v1/nav/OuterCliffLighting.blend'

def smooth(v):
    v=np.clip(v,0,1);return v*v*(3-2*v)

def author(uniform=False):
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
    names=[o.name for o in bpy.data.objects if o.name.startswith(('SM_LM_OuterCliff_R_Above','SM_LM_OuterCliff_Rear_R_Above'))]
    assert len(names)==9,names
    # Work in metres at the current runtime scale, then undo this exact transform
    # for export. Joining before subdivision avoids artificial seams between sectors.
    selected=[]
    for name in names:
        original=bpy.data.objects[name];o=original.copy();o.data=original.data.copy();o.name=name+'_Working';bpy.context.scene.collection.objects.link(o)
        o.hide_set(False);o.hide_viewport=False;o.hide_render=False;selected.append(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in selected:o.select_set(True)
    bpy.context.view_layer.objects.active=selected[0];bpy.ops.object.join();o=selected[0];o.name='SM_HomeEastGeology01';m=o.data
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001)
    for v in bm.verts:v.co.x*=.525;v.co.y*=.525
    if uniform:
        bmesh.ops.dissolve_degenerate(bm,dist=.0001,edges=list(bm.edges))
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    for name in ['custom_normal','sharp_edge']:
        a=m.attributes.get(name)
        if a:m.attributes.remove(a)
    for iteration in range(3 if uniform else 5):
        edges=list(bm.edges) if uniform else [e for e in bm.edges if e.calc_length()>.68]
        if not edges:break
        bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
    # Poking remaining n-gons avoids triangulation introducing an existing
    # neighbouring diagonal across locally concave subdivision cells.
    if uniform:
        assert all(len(f.verts)==3 for f in bm.faces)
        bmesh.ops.dissolve_degenerate(bm,dist=.003,edges=list(bm.edges))
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    else:bmesh.ops.poke(bm,faces=[f for f in bm.faces if len(f.verts)>3],center_mode='MEAN_WEIGHTED')
    bm.verts.ensure_lookup_table();bm.verts.index_update()
    boundary=sorted({v.index for e in bm.edges if e.is_boundary for v in e.verts})
    assert all(e.is_manifold or e.is_boundary for e in bm.edges)
    bm.to_mesh(m);bm.free();m.update()
    before=np.array([v.co[:] for v in m.vertices]);faces=np.array([list(f.vertices) for f in m.polygons]);center=np.array([0.,105.])
    bvh=BVHTree.FromPolygons(before.tolist(),faces.tolist(),all_triangles=True)
    angle=np.arctan2(before[:,1]-center[1],before[:,0]);amin,amax=float(angle.min()),float(angle.max())
    stations=np.linspace(amin,amax,601);fits=[];tops=[]
    for a in stations:
        rows=[];d=Vector((math.cos(a),math.sin(a),0))
        for z in np.arange(.5,32,.5):
            p,n,f,dist=bvh.ray_cast(Vector((center[0]+d.x*600,center[1]+d.y*600,float(z))),-d,600)
            if p is not None:rows.append((z,600-dist))
        if len(rows)>12:
            z,r=np.array(rows).T;fitted=np.polyfit(z,r,1);fits.append(fitted);tops.append(max(z))
        else:fits.append([float('nan')]*2);tops.append(float('nan'))
    fits=np.array(fits);tops=np.array(tops);valid=np.isfinite(tops)
    assert valid.mean()>.94,float(valid.mean())
    for j in range(2):fits[:,j]=np.interp(stations,stations[valid],fits[valid,j])
    tops=np.interp(stations,stations[valid],tops[valid])
    # Actual scanned limestone erosion, reused at geological scale rather than
    # stacking repeated rock actors. Reflection at chart ends keeps it continuous.
    scanfile=R/'artifacts/environment/coastal-cliff-02-source/coastal_cliff_02_4k.blend'
    with bpy.data.libraries.load(str(scanfile),link=False) as (src,dst):dst.objects=['coastal_cliff_02_LOD3']
    scan=dst.objects[0];bpy.context.scene.collection.objects.link(scan)
    xs,zs,field,missing=runpy.run_path(str(R/'scripts/game/author_eastern_field.py'))['measured_relief']()
    np.savez_compressed(H/'measured-relief.npz',xs=xs,zs=zs,field=field)
    kd=KDTree(len(boundary))
    for n,i in enumerate(boundary):kd.insert(before[i].tolist(),n)
    kd.balance();after=before.copy();weights=[]
    for i,(x,y,z) in enumerate(before):
        a=angle[i];radius=math.hypot(x-center[0],y-center[1]);top=np.interp(a,stations,tops)
        _,_,edge=kd.find((float(x),float(y),float(z)))
        w=float(smooth(edge/3.0)*smooth((z+.3)/2.8)*smooth((top-z)/3.0))
        fitted=np.interp(a,stations,fits[:,0])*z+np.interp(a,stations,fits[:,1])
        distance=a*240
        u=(distance*.82+.18*z-xs[0])/(xs[-1]-xs[0]);u=u%2;u=u if u<=1 else 2-u
        v=(z/.95-zs[0])/(zs[-1]-zs[0]);v=v%2;v=v if v<=1 else 2-v
        ix=u*(len(xs)-1);iz=v*(len(zs)-1);j=min(int(ix),len(xs)-2);k=min(int(iz),len(zs)-2);tx=ix-j;tz=iz-k
        erosion=float((1-tx)*((1-tz)*field[j,k]+tz*field[j,k+1])+tx*((1-tz)*field[j+1,k]+tz*field[j+1,k+1]))
        # Unequal, gently leaning vertical joints interrupt the old rounded bands.
        phase=distance/9.7+.12*math.sin(distance/17)+z*.015
        joint=math.exp(-((phase-round(phase))/.075)**2)
        broad=.55*math.sin(distance/11.9)+.31*math.sin(distance/4.7+1.7)
        target=.10*radius+.90*fitted+.80*erosion+broad-.65*joint
        delta=0 if uniform else w*(target-radius)
        after[i,0]+=delta*math.cos(a);after[i,1]+=delta*math.sin(a);weights.append(w)
    assert np.array_equal(after[boundary],before[boundary]) and np.array_equal(after[:,2],before[:,2])
    oldn=np.cross(before[faces[:,1]]-before[faces[:,0]],before[faces[:,2]]-before[faces[:,0]])
    newn=np.cross(after[faces[:,1]]-after[faces[:,0]],after[faces[:,2]]-after[faces[:,0]])
    flips=int(np.count_nonzero(np.einsum('ij,ij->i',oldn,newn)<0));areas=np.linalg.norm(newn,axis=1)/2
    assert areas.min()>1e-9,float(areas.min())
    m.vertices.foreach_set('co',after.ravel())
    for name in ['custom_normal','sharp_edge']:
        attr=m.attributes.get(name)
        if attr:m.attributes.remove(attr)
    for p in m.polygons:p.use_smooth=True
    m.update()
    # Retain an exact before surface for a direct neutral-clay comparison.
    old=o.copy();old.data=m.copy();old.name='Previous_HomeEast';bpy.context.scene.collection.objects.link(old);old.data.vertices.foreach_set('co',before.ravel());old.data.update()
    for ob in list(bpy.data.objects):
        if ob not in [old,o]:bpy.data.objects.remove(ob,do_unlink=True)
    np.savez_compressed(H/'geometry-comparison.npz',before=before,after=after,faces=faces,boundary=boundary,weights=weights)
    report=dict(result='SOURCE_CANDIDATE_REQUIRES_REVIEW',source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),original_sectors=names,vertices=len(before),triangles=len(faces),boundary_vertices=len(boundary),boundary_exact=True,z_exact=True,max_horizontal_delta_m=float(np.linalg.norm(after[:,:2]-before[:,:2],axis=1).max()),triangles_rotated_beyond_90deg=flips,minimum_area_m2=float(areas.min()),scan_missing_filled=missing)
    (H/'source-candidate.json').write_text(json.dumps(report,indent=2))
    bpy.ops.wm.save_as_mainfile(filepath=str(H/'HomeEastGeology.blend'))
    return report

def render():
    assert Path(bpy.data.filepath).resolve()==(H/'HomeEastGeology.blend').resolve()
    scene=bpy.context.scene;old=bpy.data.objects['Previous_HomeEast'];o=bpy.data.objects['SM_HomeEastGeology01']
    mat=bpy.data.materials.new('ReviewClay');mat.diffuse_color=(.44,.41,.36,1);mat.use_nodes=True;mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.44,.41,.36,1);mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9
    scene.view_layers[0].material_override=mat
    camera=bpy.data.objects.new('ReviewCamera',bpy.data.cameras.new('ReviewCamera'));scene.collection.objects.link(camera);scene.camera=camera
    sun=bpy.data.objects.new('ReviewSun',bpy.data.lights.new('ReviewSun','SUN'));scene.collection.objects.link(sun);sun.data.energy=3;sun.rotation_euler=Vector((-.55,.25,-.8)).to_track_quat('-Z','Y').to_euler()
    scene.world=bpy.data.worlds.new('ReviewWorld');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.25,.32,.45,1);scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.65
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=12;scene.render.threads_mode='FIXED';scene.render.threads=8
    scene.render.resolution_x=1400;scene.render.resolution_y=850;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
    for view,origin,target in [('coast',(410,144.75,65),(245,119.75,18)),('close',(315,170,16),(266,175,16))]:
        camera.location=origin;camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.lens=45
        for label in ['previous','candidate']:
            old.hide_render=label!='previous';o.hide_render=label!='candidate';scene.render.filepath=str(H/(label+'-'+view+'.png'));bpy.ops.render.render(write_still=True)
    bpy.ops.wm.open_mainfile(filepath=str(H/'HomeEastGeology.blend'),use_scripts=False,load_ui=False)
    return dict(result='CLAY_COMPARISONS_RENDERED',native=False)
