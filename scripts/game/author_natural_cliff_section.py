"""Blender MCP: fit one continuous coastal face, retaining its scan UVs and detail."""
from pathlib import Path
import json, hashlib, math
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'artifacts/environment/coastal-cliff-02-source/coastal_cliff_02_4k.blend'
BACKING = ROOT / 'artifacts/environment/lagoon-reshape-v1/LagoonReshape.blend'
OUT = ROOT / 'artifacts/environment/natural-cliff-section-v1'


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()


def main(revision=1):
    global OUT
    assert revision in [1, 2, 3]
    OUT = ROOT / ('artifacts/environment/natural-cliff-section-v'+str(revision)+('-corrected' if revision==3 else ''))
    assert not OUT.exists() or not any(OUT.iterdir()), 'Preserve prior source review'
    OUT.mkdir(parents=True, exist_ok=True)
    pins = {str(p): sha(p) for p in [SOURCE, BACKING]}
    # Reopen the unmodified downloaded source; the temporary review is expendable.
    assert Path(bpy.data.filepath).resolve() in [SOURCE.resolve(), (ROOT/'artifacts/environment/natural-cliff-section-v1/NaturalCliffSection.blend').resolve(), (ROOT/'artifacts/environment/natural-cliff-section-v2/NaturalCliffSection.blend').resolve(), (ROOT/'artifacts/environment/natural-cliff-section-v3/NaturalCliffSection.blend').resolve()]
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE), use_scripts=False, load_ui=False)
    assert not bpy.data.is_dirty
    with bpy.data.libraries.load(str(BACKING), link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n in ['SM_NAV_InteriorCliff_01', 'SM_NAV_InteriorCliff_02_A', 'SM_NAV_InteriorCliff_02_B', 'SM_NAV_InteriorCliff_03', 'SM_NAV_InteriorCliff_04', 'SM_NAV_Beach']]
    context = list(dst.objects)
    for o in context: bpy.context.scene.collection.objects.link(o)
    vertices, faces = [], []
    for o in context:
        if 'Cliff' not in o.name: continue
        o.data.calc_loop_triangles(); base = len(vertices)
        vertices.extend(o.matrix_world @ v.co for v in o.data.vertices)
        faces.extend(tuple(base + i for i in t.vertices) for t in o.data.loop_triangles)
    tree = BVHTree.FromPolygons(vertices, faces, all_triangles=True)
    angles = np.linspace(53, 91, 153)
    heights = np.linspace(-5, 33, 153) if revision==3 else np.linspace(2, 33, 125)
    radii = np.zeros((len(angles), len(heights)))
    for i, a in enumerate(angles):
        direction = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
        for j, z in enumerate(heights):
            hit, normal, face, distance = tree.ray_cast(Vector((0, 80, float(z))), direction, 500)
            assert hit is not None, (a, z)
            radii[i, j] = distance
    # A continuous best-fit face across height removes the old terrace profile.
    fit_mask = heights >= 3.2
    fit = np.asarray([np.polyfit(heights[fit_mask], row[fit_mask], 1) for row in radii])
    np.savez_compressed(OUT / 'backing-profile.npz', angles=angles, heights=heights, radii=radii, fit=fit)
    scans = sorted([o for o in bpy.data.objects if o.name.startswith('coastal_cliff_02_LOD')], key=lambda o: o.name)
    assert len(scans) == 4
    original = scans[0].data
    xyz0 = np.asarray([v.co[:] for v in original.vertices]); lo, hi = xyz0.min(0), xyz0.max(0)
    edge_counts = {}
    for face in original.polygons:
        for edge in face.edge_keys: edge_counts[edge] = edge_counts.get(edge, 0) + 1
    boundary = sorted({v for e, count in edge_counts.items() if count == 1 for v in e})
    kd = KDTree(len(boundary))
    for i, v in enumerate(boundary): kd.insert(Vector(xyz0[v]), i)
    kd.balance()
    records = []
    for lod, o in enumerate(scans):
        mesh = o.data; mesh.calc_loop_triangles()
        old = np.asarray([v.co[:] for v in mesh.vertices]); triangles = np.asarray([t.vertices[:] for t in mesh.loop_triangles], dtype=np.int32)
        uv = np.asarray([v.uv[:] for v in mesh.uv_layers.active.data])
        angle = 91 - (old[:, 0] - lo[0]) / (hi[0] - lo[0]) * 38
        z = 3.2 + (old[:, 2] - lo[2]) / (hi[2] - lo[2]) * 28
        if revision==3: z = -5 + (old[:,2]-lo[2])/(hi[2]-lo[2])*36.2
        ia = np.clip((angle - 53) / .25, 0, 151.999999); iz = np.clip((z-heights[0]) / .25, 0, len(heights)-1.000001)
        a, h = ia.astype(int), iz.astype(int); af, hf = ia - a, iz - h
        backing_r = (1-af)*((1-hf)*radii[a,h]+hf*radii[a,h+1])+af*((1-hf)*radii[a+1,h]+hf*radii[a+1,h+1])
        slope = np.interp(angle, angles, fit[:,0]); intercept = np.interp(angle, angles, fit[:,1])
        target = slope*z+intercept + old[:,1]*1.2 - 7
        if revision >= 2:
            maximum_fit_error = np.max((fit[:,0,None]*heights[None,:]+fit[:,1,None]-radii)[:,fit_mask],axis=1)
            assert maximum_fit_error.max()<4, 'Upper wall fit must exclude submerged ledges'
            target = slope*z+intercept-np.interp(angle,angles,maximum_fit_error)+(old[:,1]-hi[1])*.5-.08
        # Fade only the scan's actual open boundary into the saved shell. No skirts.
        distance = np.asarray([kd.find(Vector(v))[2] for v in old])
        t = np.clip(distance / .65, 0, 1); blend = t*t*(3-2*t)
        if revision >= 2:
            side=np.clip(np.minimum(old[:,0]-lo[0],hi[0]-old[:,0])/2.5,0,1)
            low=np.clip((z-3.2)/6,0,1); high=np.clip((31.2-z)/4,0,1)
            blend *= side*side*(3-2*side)*low*low*(3-2*low)*high*high*(3-2*high)
        radius = backing_r + (target-backing_r)*blend + .03*(1-blend)
        theta = np.radians(angle)
        changed = np.column_stack((radius*np.cos(theta),80+radius*np.sin(theta),z)).astype(np.float32)
        assert np.isfinite(changed).all()
        mesh.vertices.foreach_set('co', changed.ravel()); mesh.update()
        bm=bmesh.new(); bm.from_mesh(mesh); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(mesh); bm.free()
        for face in mesh.polygons: face.use_smooth=True
        mesh.update(); mesh.calc_loop_triangles()
        assert np.array_equal(triangles, np.asarray([t.vertices[:] for t in mesh.loop_triangles],dtype=np.int32))
        assert np.allclose(uv,np.asarray([v.uv[:] for v in mesh.uv_layers.active.data]),rtol=0,atol=0)
        o.name='SM_NaturalCliffSection_LOD'+str(lod); o.hide_render=lod!=1
        np.savez_compressed(OUT/(o.name+'.npz'),source_vertices=old,vertices=changed,triangles=triangles,uvs=uv)
        records.append(dict(name=o.name,lod=lod,triangles=len(triangles),bounds_m=[changed.min(0).tolist(),changed.max(0).tolist()],maximum_inward_shift_m=float(np.max(backing_r-radius)),unchanged_uv=True))
    # One restrained limestone tint; preserve the photographic weathering and normal map.
    mat=scans[0].data.materials[0];nodes,links=mat.node_tree.nodes,mat.node_tree.links
    bs=next(n for n in nodes if n.bl_idname=='ShaderNodeBsdfPrincipled')
    link=bs.inputs['Base Color'].links[0];socket=link.from_socket;links.remove(link)
    hue=nodes.new('ShaderNodeHueSaturation');hue.inputs['Saturation'].default_value=.55;links.new(socket,hue.inputs['Color'])
    gain=nodes.new('ShaderNodeMixRGB');gain.blend_type='MULTIPLY';gain.inputs[0].default_value=1;gain.inputs[2].default_value=(1.5,1.4,1.25,1);links.new(hue.outputs['Color'],gain.inputs[1]);links.new(gain.outputs[0],bs.inputs['Base Color'])
    scene=bpy.context.scene
    for o in scene.objects:
        if o not in scans and o not in context:o.hide_render=True
    world=bpy.data.worlds.new('NaturalSectionReviewWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.62,.72,.9,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.7;scene.world=world
    data=bpy.data.lights.new('NaturalSectionSun','SUN');data.energy=3;data.angle=math.radians(3);sun=bpy.data.objects.new('NaturalSectionSun',data);scene.collection.objects.link(sun);sun.rotation_euler=Vector((.5,.45,-.75)).to_track_quat('-Z','Y').to_euler()
    data=bpy.data.cameras.new('NaturalSectionCamera');camera=bpy.data.objects.new('NaturalSectionCamera',data);scene.collection.objects.link(camera);scene.camera=camera;data.clip_end=2000
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=20;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1600;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX';scene.view_settings.exposure=0;scene.render.film_transparent=False;scene.render.image_settings.file_format='PNG'
    for name,eye,aim in [('beach',(79.65,190,2.95),(40,260,20)),('close',(48.80409048,184.66070979,2.95),(52.18503658,191.91117208,16)),('wide',(79.65,135,3),(30,255,20))]:
        camera.location=eye;camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler();data.lens=22;scene.render.filepath=str(OUT/(name+'.png'));bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'NaturalCliffSection.blend'))
    result=dict(result='SOURCE_CANDIDATE_REVIEW',source_campaign='coastal_wall',source_cycle=3+revision,assets=records,pins=pins,production_changed=False,collision_accepted=False,parameters=dict(angle_range_deg=[53,91],height_range_m=[-5 if revision==3 else 3.2,31.2],depth_scale=1.2 if revision==1 else .5,front_offset_m=7 if revision==1 else 'per-angle maximum fit error plus source back',boundary_fade_source_m=.65,side_fade_source_m=0 if revision==1 else 2.5,lower_fade_m=0 if revision==1 else 6,upper_fade_m=0 if revision==1 else 4))
    assert all(sha(Path(p))==value for p,value in pins.items())
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
