"""Blender MCP: reduce the outer right cliff's repeated deep ledges."""
from pathlib import Path
import bpy,bmesh,numpy as np,math,json,hashlib,runpy
from mathutils import Vector
from mathutils.kdtree import KDTree
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/navigation/island-nav-900x30-runtime-v1/Island_Navigable_Runtime.blend'
OUT=ROOT/'artifacts/environment/cliff-mass-v36'

def smooth(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)

def main(revision=36):
    global OUT
    assert revision in [36,37,39]
    OUT=ROOT/(f"artifacts/environment/continuation/cliff-mass-v{revision}" if revision==39 else f"artifacts/environment/cliff-mass-v{revision}")
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
    assert not OUT.exists()
    wall=bpy.data.objects['SM_NAV_EntranceCliffs' if revision==39 else 'SM_NAV_OuterCliff_F_R']
    scanfile=ROOT/'artifacts/environment/coastal-cliff-02-source/coastal_cliff_02_4k.blend'
    with bpy.data.libraries.load(str(scanfile),link=False) as (src,dst):dst.objects=['coastal_cliff_02_LOD3']
    scan=dst.objects[0];bpy.context.scene.collection.objects.link(scan)
    xs,zs,field,missing=runpy.run_path(str(ROOT/'scripts/game/author_eastern_field.py'))['measured_relief']()
    # A continuous Y(x,z) displacement carries all depth layers together.
    profiles=[]
    for x in np.arange(*((-124,122.01,.5) if revision==39 else (116,320.01,.5))):
        rows=[]
        for z in np.arange(-1,40 if revision==39 else 31,.25):
            hit,p,n,f=wall.ray_cast(Vector((float(x),-500,float(z))),Vector((0,1,0)),distance=280)
            if hit:rows.append((z,p.y))
        fit=np.array([r for r in rows if 2<=r[0]<=(39 if revision==39 else 27)])
        if len(fit)>(10 if revision==39 else 40):profiles.append((float(x),np.array(rows),np.polyfit(fit[:,0],fit[:,1],1)))
    stations=np.array([r[0] for r in profiles]);assert len(profiles)>(120 if revision==39 else 320)
    def relief(x,z):
        # Broad phase drift avoids aligning the same erosion at every station.
        u=(x*.7/1.35+13.8+.22*z-xs[0])/(xs[-1]-xs[0]);u=u%2;u=u if u<=1 else 2-u
        v=(z/.95-zs[0])/(zs[-1]-zs[0]);v=v%2;v=v if v<=1 else 2-v
        ix=u*(len(xs)-1);iz=v*(len(zs)-1);i=min(int(ix),len(xs)-2);j=min(int(iz),len(zs)-2);a=ix-i;b=iz-j
        return .5/.7*float((1-a)*((1-b)*field[i,j]+b*field[i,j+1])+a*((1-b)*field[i+1,j]+b*field[i+1,j+1]))
    wall.name='SM_NAV_EntranceCliffs_Previous' if revision==39 else 'SM_NAV_OuterCliff_F_R_Previous';o=wall.copy();o.data=wall.data.copy();o.name='SM_CliffMass_EntranceUpper' if revision==39 else 'SM_CliffMass_OuterFront_R';bpy.context.scene.collection.objects.link(o);m=o.data
    bm=bmesh.new();bm.from_mesh(m)
    for _ in range(3 if revision==39 else 4):
        edges=[e for e in bm.edges if e.calc_length()>.65 and all((-14 if revision in [37,39] else -1)<v.co.z<(41 if revision==39 else 32) for v in e.verts)]
        bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
    bmesh.ops.poke(bm,faces=[f for f in bm.faces if len(f.verts)>3],center_mode='MEAN_WEIGHTED')
    bm.verts.ensure_lookup_table();bm.verts.index_update()
    boundary=sorted({v.index for e in bm.edges if e.is_boundary for v in e.verts})
    assert all(e.is_manifold or e.is_boundary for e in bm.edges)
    bm.to_mesh(m);bm.free();m.update()
    before=np.array([v.co[:] for v in m.vertices]);after=before.copy();weights=[]
    kd=KDTree(len(boundary))
    for n,i in enumerate(boundary):kd.insert((float(before[i,0]),float(before[i,2]),0),n)
    kd.balance()
    for i,(x,y,z) in enumerate(before):
        _,_,distance=kd.find((float(x),float(z),0))
        weight=float(smooth((z+12)/10 if revision in [37,39] else (z+1)/5)*smooth(distance/3.5)*(smooth((x+124)/6)*smooth((122-x)/6) if revision==39 else smooth((x-122)/10)*smooth((316-x)/8)))
        j=min(max(int(np.searchsorted(stations,x))-1,0),len(profiles)-2);a,b=profiles[j:j+2]
        if b[0]-a[0]>.51:weight=0
        low=max(a[1][0,0],b[1][0,0]);high=min(a[1][-1,0],b[1][-1,0]);weight*=float(smooth((high-z)/2)) if revision in [37,39] else float(smooth((z-low)/1.5)*smooth((high-z)/2))
        for p in [a,b]:
            k=int(np.searchsorted(p[1][:,0],z))
            if revision==36 and 0<k<len(p[1]) and p[1][k,0]-p[1][k-1,0]>.251:weight=0
        if weight:
            t=float(np.clip((x-a[0])/(b[0]-a[0]),0,1))
            surface=(1-t)*np.interp(z,a[1][:,0],a[1][:,1])+t*np.interp(z,b[1][:,0],b[1][:,1])
            fitted=(1-t)*np.polyval(a[2],z)+t*np.polyval(b[2],z)
            if revision in [37,39]:
                # Retain12% depth separation: the Y derivative is at least .12.
                # The deformation stays continuous across front-ray occlusions.
                after[i,1]+=weight*(.88*(fitted-y)+relief(x,z))
            else:after[i,1]+=weight*(12*math.tanh(.92*(fitted-surface)/12)+relief(x,z))
        weights.append(weight)
    assert np.array_equal(after[boundary],before[boundary]) and np.array_equal(after[:,[0,2]],before[:,[0,2]])
    assert np.array_equal(after[before[:,2]<=(-12 if revision in [37,39] else -1)],before[before[:,2]<=(-12 if revision in [37,39] else -1)])
    m.vertices.foreach_set('co',after.ravel())
    for name in ['custom_normal','sharp_edge']:
        attr=m.attributes.get(name)
        if attr:m.attributes.remove(attr)
    for f in m.polygons:f.use_smooth=True
    m.update();bm=bmesh.new();bm.from_mesh(m)
    assert all(e.is_manifold or e.is_boundary for e in bm.edges) and all(f.calc_area()>1e-10 for f in bm.faces)
    bm.free()
    # Retain only review context in this new source; the original bundle is untouched.
    keep={o,wall} if revision==39 else {o,wall,bpy.data.objects['SM_NAV_EntranceCliffs']}
    for obj in list(bpy.data.objects):
        if obj not in keep:bpy.data.objects.remove(obj,do_unlink=True)
    if revision!=39:
        with bpy.data.libraries.load(str(ROOT/'artifacts/environment/cliff-mass-v35/CliffMass.blend'),link=False) as (src,dst):dst.objects=['SM_CliffMass_Cave_R']
        bpy.context.scene.collection.objects.link(dst.objects[0])
    OUT.mkdir();np.savez_compressed(OUT/'shape-comparison.npz',before=before,after=after,boundary=np.array(boundary),weights=np.array(weights))
    for im in bpy.data.images:
        if im.filepath:im.filepath=bpy.path.abspath(im.filepath)
    result=dict(result='SOURCE_CANDIDATE',revision=revision,minimum_y_derivative=.12 if revision in [37,39] else None,source=str(SOURCE.relative_to(ROOT)),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),original_object=wall.name,candidate_object=o.name,vertices=len(m.vertices),triangles=len(m.polygons),boundary_vertices=len(boundary),uv_channels=len(m.uv_layers),all_xz_preserved=True,boundary_positions_preserved=True,changed_vertices=int(np.count_nonzero(weights)),max_displacement_m=float(np.abs(after-before).max()),stations=len(profiles),scan_missing_filled=missing,scope='Outer front right shelf reduction. Continuous Y(x,z) offset with protected projected boundary and underwater/crown fade. Source candidate only; boundary shading, native geometry/collision/lighting and visual review required.')
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffMass.blend'))
    return result

def render(revision=36):
    global OUT
    assert revision in [36,37,38]
    OUT=ROOT/f"artifacts/environment/cliff-mass-v{revision}"
    assert Path(bpy.data.filepath).resolve()==(OUT/'CliffMass.blend').resolve()
    scene=bpy.context.scene
    for obj in scene.objects:obj.hide_render=True
    previous=bpy.data.objects['SM_NAV_OuterCliff_F_R_Previous'];candidate=bpy.data.objects['SM_CliffMass_OuterFront_R']
    for name in ['SM_NAV_EntranceCliffs','SM_CliffMass_Cave_R']:bpy.data.objects[name].hide_render=False
    material=bpy.data.materials.new('OuterCliffReviewClay');material.use_nodes=True;material.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.45,.42,.36,1);material.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.85
    scene.view_layers[0].material_override=material
    camera=bpy.data.objects.new('OuterCliffReviewCamera',bpy.data.cameras.new('OuterCliffReviewCamera'));scene.collection.objects.link(camera);scene.camera=camera
    light=bpy.data.objects.new('OuterCliffReviewSun',bpy.data.lights.new('OuterCliffReviewSun','SUN'));scene.collection.objects.link(light);light.data.energy=3;light.rotation_euler=Vector((.2,.4,-.8)).to_track_quat('-Z','Y').to_euler()
    scene.world=bpy.data.worlds.new('OuterCliffReviewWorld');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.55
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=12;scene.render.threads_mode='FIXED';scene.render.threads=8
    scene.render.resolution_x=1400;scene.render.resolution_y=850;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
    for view,origin,target,lens in [('terminal',(65,-370,2),(145,-302,16),24),('front',(205,-365,2),(205,-290,16),26)]:
        camera.location=origin;camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.lens=lens
        for label in ['previous','candidate']:
            previous.hide_render=label!='previous';candidate.hide_render=label!='candidate';scene.render.filepath=str(OUT/(label+'-'+view+'.png'));bpy.ops.render.render(write_still=True)
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'CliffMass.blend'),use_scripts=False,load_ui=False)
    return dict(result='SOURCE_REVIEW_RENDERED',native_evidence=False)
