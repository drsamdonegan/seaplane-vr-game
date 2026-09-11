"""Blender MCP: reshape the existing eastern cliff into interrupted broad masses.

Keep the source boundary, underwater surface and crown; compare before native use.
"""
from pathlib import Path
import bpy,bmesh,numpy as np,math,json,hashlib
from mathutils import Vector,noise
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/cliff-structure-v8/CliffStructure.blend'
OUT=ROOT/'artifacts/environment/cliff-mass-v1'

def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)

def main(revision=1):
    global OUT
    OUT=ROOT/('artifacts/environment/cliff-mass-v'+str(revision))
    assert revision in [1,2]
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
    assert not OUT.exists(),'Preserve previous candidates'
    wall=bpy.data.objects['SM_NAV_InteriorCliff_01']
    angles=np.arange(-66,-10.99,.5);fits=[];tops=[]
    for a in angles:
        direction=Vector((math.cos(math.radians(a)),math.sin(math.radians(a)),0));samples=[]
        for z in np.arange(3,38,1):
            hit,p,n,f=wall.ray_cast(Vector((0,100,float(z))),direction,distance=350)
            if hit:samples.append((z,math.hypot(p.x,p.y-100)))
        assert len(samples)>=3,(a,len(samples))
        fits.append(np.polyfit(np.array(samples)[:,0],np.array(samples)[:,1],1));tops.append(max(t[0] for t in samples))
    fits=np.array(fits)
    candidate=wall.copy();candidate.data=wall.data.copy();candidate.name='SM_CliffMass_01';bpy.context.scene.collection.objects.link(candidate)
    bm=bmesh.new();bm.from_mesh(candidate.data)
    for iteration in range(2):
        edges=[e for e in bm.edges if e.calc_length()>1.0 and all(-66<math.degrees(math.atan2(v.co.y-100,v.co.x))<-9 and -.1<v.co.z<42 for v in e.verts)]
        bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
    bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(candidate.data);bm.free()
    mesh=candidate.data;old=np.array([v.co[:] for v in mesh.vertices]);changed=old.copy();weights=[]
    for i,(x,y,z) in enumerate(old):
        angle=math.degrees(math.atan2(y-100,x));radius=math.hypot(x,y-100)
        top=float(np.interp(angle,angles,tops))
        weight=float(smooth(-66,-60,angle)*(1-smooth(-18,-11,angle))*smooth(.25,4,z)*(1-smooth(top-5,top,z)))
        if weight:
            direction=Vector((math.cos(math.radians(angle)),math.sin(math.radians(angle)),0))
            hit,p,n,f=wall.ray_cast(Vector((0,100,float(z))),direction,distance=350)
            # Only the visible cove surface; retain the island's back and crown.
            if revision==1 and (not hit or abs(math.hypot(p.x,p.y-100)-radius)>.25):weight=0
        weights.append(weight)
        if not weight:continue
        fitted=np.interp(angle,angles,fits[:,0])*z+np.interp(angle,angles,fits[:,1])
        # Broad planar buttresses have distinct widths and a few inclined recesses.
        broad=np.interp(angle,[-66,-59,-53,-47,-39,-34,-27,-20,-9],[0,-.6,-2.4,.8,-1.7,-2.9,1.2,-1.5,0])
        recess=0
        joints=[(-58,1.5,2.4,.07),(-44,2.1,3.2,-.045),(-31,1.1,1.8,.035),(-20,1.7,2.5,-.055)] if revision==1 else [(-53,4.5,3.7,.1),(-35,2.8,2.4,-.07),(-20,5.1,4.1,.035)]
        for centre,width,depth,lean in joints:
            distance=abs(angle-centre-lean*(z-18))
            recess+=depth*max(0,1-distance/width)
        # Thin, irregular beds remain; the old multi-metre shelf signal is reduced.
        bed=0
        for height,depth in [(3.4,.18),(7.8,.25),(11.1,.12),(16.3,.28),(21.6,.16),(28.2,.24),(32.8,.14)]:
            level=height+.045*(angle+35)+.25*math.sin(angle*.23+height)
            strength=.6+.4*math.sin(angle*.17+height)**2
            bed+=depth*max(0,1-abs(z-level)/.24)*strength
        detail=(.11 if revision==1 else .018)*noise.noise(Vector((x*.65,y*.65,z*.9)))
        target=fitted+(.12 if revision==1 else .025)*(radius-fitted)+broad+recess+bed*(1 if revision==1 else .35)+detail
        delta=(target-radius)*weight
        changed[i,:2]=[x+delta*x/radius,y+delta*(y-100)/radius]
    mesh.vertices.foreach_set('co',changed.ravel())
    for name in ['custom_normal','sharp_edge']:
        a=mesh.attributes.get(name)
        if a:mesh.attributes.remove(a)
    for p in mesh.polygons:p.use_smooth=True
    mesh.update();mesh.calc_loop_triangles()
    assert np.isfinite(changed).all() and np.array_equal(old[np.array(weights)==0],changed[np.array(weights)==0])
    OUT.mkdir(parents=True)
    np.savez_compressed(OUT/'source.npz',vertices=changed.astype(np.float32),previous_vertices=old.astype(np.float32),faces=np.array([p.vertices[:] for p in mesh.polygons],np.int32),normals=np.array([n.vector[:] for n in mesh.corner_normals],np.float32),weights=np.array(weights))
    for im in bpy.data.images:
        if im.filepath:im.filepath=bpy.path.abspath(im.filepath)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffMass.blend'))
    result=dict(result='SOURCE_CANDIDATE',source=str(SOURCE.relative_to(ROOT)),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),vertices=len(old),triangles=len(mesh.polygons),changed_vertices=int(np.count_nonzero(weights)),max_shift_m=float(np.linalg.norm(changed-old,axis=1).max()),unchanged_boundary=True,native_changed=False)
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');return result

def render(revision=1, review_suffix="", replaces_wall=False, context_objects=(), baseline_object=None):
    global OUT
    OUT=ROOT/('artifacts/environment/cliff-mass-v'+str(revision))
    manifest=json.loads((OUT/'manifest.json').read_text())
    s=bpy.context.scene;candidate=bpy.data.objects[manifest.get('candidate_object','SM_CliffMass_01')];wall=bpy.data.objects[baseline_object or manifest.get('original_object','SM_NAV_InteriorCliff_01')]
    for o in s.objects:o.hide_render=True
    for name in context_objects:bpy.data.objects[name].hide_render=False
    wall.hide_render=False
    mat=bpy.data.materials.new('MassReviewClay');mat.use_nodes=True
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.45,.42,.36,1)
    mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.85
    s.view_layers[0].material_override=mat
    cam=bpy.data.objects.new('MassReviewCamera',bpy.data.cameras.new('MassReviewCamera'));s.collection.objects.link(cam);s.camera=cam
    cam.location=(62,108,5);cam.rotation_euler=(Vector((150,-10,19))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=30
    if revision==15:
        cam.location=(-10,32,5);cam.rotation_euler=(Vector((-140,20,19))-cam.location).to_track_quat('-Z','Y').to_euler()
    if 'Cave_' in candidate.name:
        side=1 if candidate.name.endswith('_R') else -1;cam.location=(14.2857*side,-102.8571,5);cam.rotation_euler=(Vector((110*side,-120,19))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=18
        if review_suffix.startswith('-seaward'):
            end_y=-260 if side==1 else -300
            cam.location=(0,end_y,1.8);cam.rotation_euler=(Vector((100*side,end_y-8.75,1.8))-cam.location).to_track_quat('-Z','Y').to_euler()
        if review_suffix.startswith('-terminal'):
            cam.location=(65*side,-395,2);cam.rotation_euler=(Vector((78*side,-347,5))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=30
            if revision in [28,29,30,31,32,34,35]:cam.location=(65,-370,2);cam.rotation_euler=(Vector((90,-309,6))-cam.location).to_track_quat('-Z','Y').to_euler()
    sun=bpy.data.objects.new('MassReviewSun',bpy.data.lights.new('MassReviewSun','SUN'));s.collection.objects.link(sun);sun.data.energy=3;sun.rotation_euler=Vector((.5,-.2,-.8)).to_track_quat('-Z','Y').to_euler()
    if revision==15 or (candidate.name.endswith('Cave_L') and review_suffix.endswith('-lit')):sun.rotation_euler=Vector((-.5,-.2,-.8)).to_track_quat('-Z','Y').to_euler()
    if review_suffix.startswith('-terminal'):sun.rotation_euler=Vector((.2,.4,-.8)).to_track_quat('-Z','Y').to_euler()
    s.world=bpy.data.worlds.new('MassReviewWorld');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.55
    s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=12;s.render.threads_mode='FIXED';s.render.threads=8
    s.render.resolution_x=1400;s.render.resolution_y=850;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX'
    for name in ['previous','candidate']:
        wall.hide_render=name!='previous' if replaces_wall or revision<4 else False;candidate.hide_render=name!='candidate'
        s.render.filepath=str(OUT/(name+review_suffix+'.png'));bpy.ops.render.render(write_still=True)
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'CliffMass.blend'),use_scripts=False,load_ui=False)
    return dict(result='SOURCE_REVIEW_RENDERED',views=['previous','candidate'],native_evidence=False)
