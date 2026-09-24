"""Author the separate physical-scale barrel jetty through Blender MCP."""
from pathlib import Path
import hashlib,json,math,random
import bpy,bmesh,numpy as np
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]

def main():
    cfg=ROOT/'scripts/game/new_island_jetty.json';p=json.loads(cfg.read_text());out=ROOT/p['source_directory']
    if out.exists() or bpy.data.filepath or bpy.data.is_dirty:raise RuntimeError('Inspected clean fresh scene and absent source revision required')
    bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True);out.mkdir(parents=True)
    (out/'authoring-config.json').write_bytes(cfg.read_bytes())
    scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
    rng=random.Random(p['seed']);materials={};groups={'SM_Island02_FloatingJetty':[],'SM_Island02_ShoreLink':[]}
    for key,settings in p['materials'].items():
        m=bpy.data.materials.new('Island02Jetty_'+key);m.diffuse_color=(*settings.get('base_colour',[.30,.21,.12]),1);materials[key]=m
    def mesh(name,verts,faces,material,group,grain=0):
        data=bpy.data.meshes.new(name);data.from_pydata([(x,-y,z) for x,y,z in verts],[],[tuple(reversed(f)) for f in faces]);data.update();data.materials.append(materials[material])
        bm=bmesh.new();bm.from_mesh(data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(data);bm.free();data.update()
        uv=data.uv_layers.new(name='UVMap')
        for f in data.polygons:
            axis=max(range(3),key=lambda j:abs(f.normal[j]));axes=[j for j in range(3) if j!=axis]
            if grain in axes:axes=[grain,next(a for a in axes if a!=grain)]
            for li in f.loop_indices:
                v=data.vertices[data.loops[li].vertex_index].co;uv.data[li].uv=(v[axes[0]],v[axes[1]])
        obj=bpy.data.objects.new(name,data);scene.collection.objects.link(obj);groups[group].append(obj)
        return obj
    def box(name,centre,size,material,group,grain=0):
        x,y,z=centre;a,b,c=[v/2 for v in size]
        verts=[(x+dx*a,y+dy*b,z+dz*c) for dx,dy,dz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
        faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        return mesh(name,verts,faces,material,group,grain)
    def cylinder(name,centre,radius,length,material,group,axis=1,sides=24):
        # Closed multi-ring drums; square end rims and rolled shoulders are geometry.
        profile=[(-.5,.93),(-.48,1),(-.43,1),(.43,1),(.48,1),(.5,.93)]
        verts=[];faces=[]
        for axial,r in profile:
            for j in range(sides):
                angle=2*math.pi*j/sides;cross=[radius*r*math.cos(angle),radius*r*math.sin(angle)]
                v=[cross[0],axial*length,cross[1]] if axis==1 else [cross[0],cross[1],axial*length]
                verts.append(tuple(centre[i]+v[i] for i in range(3)))
        for i in range(len(profile)-1):
            for j in range(sides):
                a=i*sides+j;b=i*sides+(j+1)%sides;faces.append((a,b,b+sides,a+sides))
        faces.extend([tuple(reversed(range(sides))),tuple((len(profile)-1)*sides+j for j in range(sides))])
        return mesh(name,verts,faces,material,group,axis)
    def ring(name,centre,radius,tube,material,group,segments=32,sides=8):
        verts=[];faces=[]
        for i in range(segments):
            t=2*math.pi*i/segments
            for j in range(sides):
                s=2*math.pi*j/sides;r=radius+tube*math.cos(s)
                verts.append((centre[0]+r*math.cos(t),centre[1]+tube*math.sin(s),centre[2]+r*math.sin(t)))
        for i in range(segments):
            for j in range(sides):faces.append((i*sides+j,((i+1)%segments)*sides+j,((i+1)%segments)*sides+(j+1)%sides,i*sides+(j+1)%sides))
        return mesh(name,verts,faces,material,group)
    def rope_line(name,a,b,radius,group):
        direction=Vector(b)-Vector(a);normal=direction.normalized();side=normal.cross(Vector((0,0,1)))
        if side.length<.01:side=normal.cross(Vector((1,0,0)))
        side.normalize();up=normal.cross(side);verts=[];faces=[];sides=p['ties']['sides']
        for centre in (Vector(a),Vector(b)):
            for j in range(sides):verts.append(tuple(centre+radius*(side*math.cos(2*math.pi*j/sides)+up*math.sin(2*math.pi*j/sides))))
        for j in range(sides):faces.append((j,(j+1)%sides,(j+1)%sides+sides,j+sides))
        faces.extend([tuple(reversed(range(sides))),tuple(sides+j for j in range(sides))]);mesh(name,verts,faces,'rope',group)
    deck=p['deck'];bar=p['barrels'];beam=p['beams'];tie=p['ties'];g='SM_Island02_FloatingJetty'
    step=deck['plank_width_m']+deck['plank_gap_m'];count=int(deck['length_m']/step);actual_width=(deck['length_m']-(count-1)*deck['plank_gap_m'])/count
    for i in range(count):
        y=-deck['length_m']/2+actual_width/2+i*(actual_width+deck['plank_gap_m']);z=deck['top_m']-deck['plank_thickness_m']/2+rng.uniform(-deck['height_variation_m'],deck['height_variation_m'])
        box(f'DeckPlank_{i:03}',(rng.uniform(-.012,.012),y,z),(deck['width_m']+rng.uniform(-deck['edge_variation_m'],deck['edge_variation_m']),actual_width,deck['plank_thickness_m']),'wood',g)
    for i,x in enumerate(beam['longitudinal_x_m']):box(f'LongBeam_{i}',(x,0,beam['centre_z_m']),(beam['width_m'],deck['length_m'],beam['height_m']),'wood',g,1)
    for row in range(bar['rows']):
        y=-deck['length_m']/2+bar['row_end_margin_m']+row*(deck['length_m']-2*bar['row_end_margin_m'])/(bar['rows']-1)
        box(f'CrossBeam_{row}',(0,y,beam['centre_z_m']),(deck['width_m'],beam['cross_width_m'],beam['cross_height_m']),'wood',g)
        for pair,x in enumerate((-bar['pair_x_m'],bar['pair_x_m'])):
            role='pale_barrel' if (row+pair)%4==0 else 'blue_barrel'
            cylinder(f'Drum_{row:02}_{pair}',(x,y,bar['centre_z_m']),bar['radius_m'],bar['length_m'],role,g,sides=bar['sides'])
            for j,dy in enumerate(bar['band_offsets_m']):
                ring(f'DrumBand_{row}_{pair}_{j}',(x,y+dy,bar['centre_z_m']),bar['band_radius_m'],bar['band_width_m']/2,'rust',g,bar['sides'],6)
                ring(f'BarrelLashing_{row}_{pair}_{j}',(x,y+dy*.72,bar['centre_z_m']),bar['radius_m']+.016,tie['radius_m'],'rope',g,sides=tie['sides'])
                # Lashings run over the timber beam at both sides of the drum.
                rope_line(f'LashSideA_{row}_{pair}_{j}',(x-.30,y+dy*.72,.0),(x-.08,y+dy*.72,deck['top_m']+.015),tie['radius_m'],g)
                rope_line(f'LashTop_{row}_{pair}_{j}',(x-.08,y+dy*.72,deck['top_m']+.015),(x+.08,y+dy*.72,deck['top_m']+.015),tie['radius_m'],g)
                rope_line(f'LashSideB_{row}_{pair}_{j}',(x+.08,y+dy*.72,deck['top_m']+.015),(x+.30,y+dy*.72,.0),tie['radius_m'],g)
    f=p['fenders']
    for row in range(f['rows']):
        y=-deck['length_m']/2+1.2+row*(deck['length_m']-2.4)/(f['rows']-1)
        for sign in (-1,1):
            x=sign*f['x_m'];cylinder(f'Fender_{row}_{sign}',(x,y,f['centre_z_m']),f['radius_m'],f['length_m'],'rubber',g,axis=2,sides=16)
            rope_line(f'FenderTie_{row}_{sign}',(sign*1.13,y,deck['top_m']+.01),(x,y,f['centre_z_m']+f['length_m']/2),tie['radius_m'],g)
    link=p['shore_link'];g='SM_Island02_ShoreLink';count=int(link['length_m']/step)
    for i in range(count):
        y=-(i+.5)*link['length_m']/count
        box(f'LinkPlank_{i:03}',(0,y,-deck['plank_thickness_m']/2),(link['width_m']+rng.uniform(-.025,.025),link['length_m']/count-deck['plank_gap_m'],deck['plank_thickness_m']),'wood',g)
    for i,x in enumerate(beam['longitudinal_x_m']):box(f'LinkBeam_{i}',(x,-link['length_m']/2,-.09),(beam['width_m'],link['length_m']+link['overlap_m'],.10),'wood',g,1)
    records=[];joined=[]
    for name,parts in groups.items():
        bpy.ops.object.select_all(action='DESELECT')
        for obj in parts:obj.select_set(True)
        bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();obj=bpy.context.object;obj.name=name;obj.data.name=name
        meshdata=obj.data;bm=bmesh.new();bm.from_mesh(meshdata)
        if any(not e.is_manifold for e in bm.edges):raise RuntimeError('Open component in '+name)
        if bm.calc_volume(signed=True)<=0:raise RuntimeError('Bad winding in '+name)
        bm.free();coords=np.array([v.co[:] for v in meshdata.vertices],np.float32);tri=np.array([f.vertices[:] for f in meshdata.polygons],np.int32)
        unreal=coords*np.array([100,-100,100],np.float32)
        np.savez_compressed(out/(name+'.npz'),blender_vertices_m=coords,unreal_vertices_cm=unreal,triangles=tri,material_indices=np.array([f.material_index for f in meshdata.polygons],np.int32))
        records.append(dict(name=name,vertices=len(coords),triangles=len(tri),manifold_components=True,bounds_unreal_cm=[unreal.min(axis=0).tolist(),unreal.max(axis=0).tolist()],material_slots=[m.name for m in meshdata.materials]));joined.append(obj)
    blend=out/'DriftwoodCove_BarrelJetty.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    for obj in joined:
        bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj;data=obj.data;coords=np.array([v.co[:] for v in data.vertices],np.float32)
        data.vertices.foreach_set('co',(coords*100).ravel());data.update();scene.unit_settings.scale_length=.01
        bpy.ops.export_scene.fbx(filepath=str(out/(obj.name+'.fbx')),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        data.vertices.foreach_set('co',coords.ravel());data.update()
    bpy.ops.wm.open_mainfile(filepath=str(blend),use_scripts=False,load_ui=False)
    for row in records:
        arr=np.load(out/(row['name']+'.npz'));coords=np.array([v.co[:] for v in bpy.data.objects[row['name']].data.vertices],np.float32)
        if not np.array_equal(coords,arr['blender_vertices_m']):raise RuntimeError('Fresh source readback differs')
        row['fbx_sha256']=hashlib.sha256((out/(row['name']+'.fbx')).read_bytes()).hexdigest()
    report=dict(result='JETTY_SOURCE_PASS',source=str(blend),source_sha256=hashlib.sha256(blend.read_bytes()).hexdigest(),config_sha256=hashlib.sha256(cfg.read_bytes()).hexdigest(),meshes=records,scope='Saved physical-scale source only; runtime motion, collision, shore support and close approach remain to verify')
    (out/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');return report

def preview():
    p=json.loads((ROOT/'scripts/game/new_island_jetty.json').read_text());out=ROOT/p['source_directory'];blend=out/'DriftwoodCove_BarrelJetty.blend'
    if Path(bpy.data.filepath).resolve()!=blend.resolve() or bpy.data.is_dirty:raise RuntimeError('Clean saved jetty source required')
    scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=1400;scene.render.resolution_y=900;scene.render.resolution_percentage=100
    shade=scene.display.shading;shade.light='STUDIO';shade.color_type='MATERIAL';shade.show_shadows=True;shade.show_cavity=True;shade.cavity_type='BOTH';shade.background_type='WORLD'
    if scene.world is None:scene.world=bpy.data.worlds.new('REVIEW_ONLY_WORLD')
    scene.world.color=(.12,.17,.20)
    # Shore link is assembled for review only; source origin remains at its fixed hinge.
    link=bpy.data.objects['SM_Island02_ShoreLink'];a=Vector((0,-24,1.02));b=Vector((0,-13,.45));link.location=a;link.rotation_euler=(b-a).to_track_quat('Y','Z').to_euler();link.scale.y=(b-a).length/11
    camdata=bpy.data.cameras.new('ReviewCamera');cam=bpy.data.objects.new('ReviewCamera',camdata);scene.collection.objects.link(cam);scene.camera=cam;camdata.lens=45;camdata.clip_end=1000
    bpy.ops.mesh.primitive_plane_add(size=140,location=(0,0,-.03));sea=bpy.context.object;sea.name='REVIEW_ONLY_WATER';mat=bpy.data.materials.new('REVIEW_ONLY_SEA');mat.diffuse_color=(.025,.23,.26,1);sea.data.materials.append(mat)
    images=[]
    for name,position,target in [('overview',(18,24,17),(0,-3,.3)),('barrels',(4,9,1.0),(0,3,.15)),('shore',(7,-31,7),(0,-16,.4))]:
        cam.location=position;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(out/(name+'-source.png'));bpy.ops.render.render(write_still=True);images.append(scene.render.filepath)
    bpy.ops.wm.open_mainfile(filepath=str(blend),use_scripts=False,load_ui=False)
    return dict(result='JETTY_SOURCE_PREVIEWS',images=images)
