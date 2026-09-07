"""Blender MCP: coherent support, float, propeller and windscreen construction."""
from pathlib import Path
import hashlib,json,math,os
import bpy
import numpy as np
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
ROLES=['Float','Metal','Steel','Wood','Glass']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def snapshot(mesh):
    mesh.calc_loop_triangles();loops=np.array([tuple(t.loops) for t in mesh.loop_triangles],dtype=np.int32)
    return dict(xyz=np.array([tuple(v.co) for v in mesh.vertices],dtype=np.float32),faces=np.array([tuple(t.vertices) for t in mesh.loop_triangles],dtype=np.int32),normals=np.array([tuple(v.vector) for v in mesh.corner_normals],dtype=np.float32)[loops].reshape(-1,3))
class Mesh:
    def __init__(self):self.v=[];self.f=[];self.n=[];self.roles=[];self.details=[]
    def face(self,ids,normals,role):
        for j in range(1,len(ids)-1):
            order=[0,j,j+1];self.f.append([ids[k] for k in order]);self.n.extend([normals[k] for k in order]);self.roles.append(ROLES.index(role))
    def append_source(self,a,roles):
        start=len(self.v);self.v.extend(a['xyz'].tolist());self.f.extend((a['faces']+start).tolist());self.n.extend(a['normals'].tolist());self.roles.extend(roles)
    def tube(self,a,b,rx,ry,role='Metal',sides=16,tag='tube'):
        a=Vector(a);b=Vector(b);d=(b-a).normalized();ref=Vector((1,0,0)) if abs(d.x)<.9 else Vector((0,1,0));u=(ref-d*d.dot(ref)).normalized();v=d.cross(u).normalized();start=len(self.v)
        normal=[]
        for j in range(sides):
            angle=2*math.pi*j/sides;normal.append(tuple((u*math.cos(angle)/rx+v*math.sin(angle)/ry).normalized()))
        for center in [a,b]:
            for j in range(sides):
                angle=2*math.pi*j/sides;self.v.append(tuple(center+u*rx*math.cos(angle)+v*ry*math.sin(angle)))
        for j in range(sides):
            k=(j+1)%sides;self.face([start+j,start+k,start+sides+k,start+sides+j],[normal[j],normal[k],normal[k],normal[j]],role)
        for ring,axis,reverse in [(0,-d,True),(1,d,False)]:
            center=len(self.v);self.v.append(tuple(a if ring==0 else b))
            for j in range(sides):
                k=(j+1)%sides;ids=[center,start+ring*sides+j,start+ring*sides+k]
                if reverse:ids=ids[::-1]
                self.face(ids,[tuple(axis)]*3,role)
        self.details.append(dict(kind=tag,a=list(a),b=list(b),radii_cm=[rx,ry]))
    def box(self,center,half,role='Metal',axis=(0,0,1)):
        center=Vector(center);d=Vector(axis).normalized();ref=Vector((1,0,0)) if abs(d.x)<.9 else Vector((0,1,0));u=(ref-d*d.dot(ref)).normalized();v=d.cross(u);start=len(self.v);x,y,z=half
        for zz in [-z,z]:
            for xx,yy in [(-x,-y),(x,-y),(x,y),(-x,y)]:self.v.append(tuple(center+u*xx+v*yy+d*zz))
        for local,n in [([0,3,2,1],-d),([4,5,6,7],d),([0,1,5,4],-v),([1,2,6,5],u),([2,3,7,6],v),([3,0,4,7],-u)]:self.face([start+j for j in local],[tuple(n)]*4,role)
    def bolt(self,point,normal,p):
        point=Vector(point);normal=Vector(normal).normalized();r=p['bolt_radius_cm'];h=p['bolt_thickness_cm'];self.tube(point,point+normal*.15,r*1.5,r*1.5,'Steel',12,'washer');self.tube(point+normal*.15,point+normal*(.15+h),r,r,'Steel',6,'bolt')
    def support(self,a,b,radii,p):
        a=Vector(a);b=Vector(b);d=(b-a).normalized();self.tube(a,b,*radii,sides=p['tube_sides'],tag='shaped support')
        length=p['collar_length_cm'];scale=p['collar_scale']
        self.tube(a,a+d*length,radii[0]*scale,radii[1]*scale,'Steel',16,'lower collar');self.tube(b-d*length,b,radii[0]*scale,radii[1]*scale,'Steel',16,'upper collar')
    def create(self,name,materials):
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(self.v,[],self.f)
        for mat in materials:mesh.materials.append(mat)
        for f,role in zip(mesh.polygons,self.roles):f.use_smooth=True;f.material_index=role
        mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',np.array(self.n,dtype=np.float32).ravel());mesh.update()
        obj=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(obj);return obj
def rounded_rectangle(half,radius,steps=5):
    y,z=half;points=[]
    for cy,cz,start in [(y-radius,z-radius,0),(-y+radius,z-radius,90),(-y+radius,-z+radius,180),(y-radius,-z+radius,270)]:
        for i in range(steps+1):
            angle=math.radians(start+i*90/steps);points.append((cy+radius*math.cos(angle),cz+radius*math.sin(angle)))
    return points
def frame(mesh,points,radius,role='Metal'):
    start=len(mesh.v);normals=[];sides=8;count=len(points)
    path=[Vector((0,y,z)) for y,z in points]
    for i,point in enumerate(path):
        tangent=(path[(i+1)%count]-path[(i-1)%count]).normalized();u=Vector((1,0,0));v=tangent.cross(u);row=[]
        for j in range(sides):
            angle=2*math.pi*j/sides;n=u*math.cos(angle)+v*math.sin(angle);mesh.v.append(tuple(point+n*radius));row.append(tuple(n))
        normals.append(row)
    for i in range(count):
        k=(i+1)%count
        for j in range(sides):
            J=(j+1)%sides;mesh.face([start+i*sides+j,start+i*sides+J,start+k*sides+J,start+k*sides+j],[normals[i][j],normals[i][J],normals[k][J],normals[k][j]],role)
def main():
    profile=ROOT/'scripts/game/aircraft_fittings.json';p=json.loads(profile.read_text());source=ROOT/p['source_blend'];out=ROOT/p['source_directory'];g=p['geometry']
    assert p['stage']=='SOURCE_INSPECTED' and sha(source)==p['source_sha256'] and Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and not out.exists()
    survey=json.loads((ROOT/'gates/aircraft-fittings/source-1/inspection.json').read_text());side=json.loads((ROOT/'gates/aircraft-fittings/source-1/side-mounts.json').read_text())['mounts'];originals={n:snapshot(bpy.data.objects[n].data) for n in p['parts']}
    context={o.name:snapshot(o.data) for o in bpy.data.objects if o.type=='MESH'};materials=[]
    for role in ROLES:
        mat=bpy.data.materials.new('Fitting_'+role);mat.use_nodes=True;values=p['materials'][role];b=mat.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*values['base'],1);b.inputs['Roughness'].default_value=values['roughness'];b.inputs['Metallic'].default_value=values['metallic'];mat.diffuse_color=(*values['base'],1);materials.append(mat)
        if role=='Glass':b.inputs['Alpha'].default_value=values['alpha'];mat.diffuse_color=(*values['base'],values['alpha'])
    rows=[];out.mkdir(parents=True)
    for part in p['parts']:
        original=bpy.data.objects[part];origin=original.matrix_world.translation;mesh=Mesh()
        if part in ['FloatL','FloatR']:mesh.append_source(originals[part],[ROLES.index('Float')]*len(originals[part]['faces']))
        elif part=='PropHub':
            row=next(r for r in survey['parts'] if r['name']==part);hub=set(row['groups'][0]['vertices']);roles=[ROLES.index('Metal' if all(int(v) in hub for v in f) else 'Wood') for f in originals[part]['faces']];mesh.append_source(originals[part],roles)
            for i in range(6):
                a=2*math.pi*i/6;mesh.bolt((-12.3,6*math.cos(a),6*math.sin(a)),(-1,0,0),g)
        elif part.startswith('Strut'):
            mount=side[part];a=Vector(mount['lower_world_cm'])-origin;b=Vector(mount['upper_world_cm'])-origin;mesh.support(a,b,g['support_radii_cm'],g)
            hit=Vector(mount['surface_hit_world_cm'])-origin;n=Vector(mount['surface_normal']);mesh.box(hit+n*.15,[*g['mount_plate_half_cm'],g['mount_plate_thickness_cm']/2],'Steel',n)
            for x in [-3.5,3.5]:mesh.bolt(hit+n*.8+Vector((x,0,0)),n,g)
            mesh.box(b-Vector((0,0,.4)),[*g['mount_plate_half_cm'],g['mount_plate_thickness_cm']/2],'Steel')
        elif part.startswith('FloatStrut'):
            legs=survey['mounts'][part]
            for mount in legs:
                a=Vector(mount['lower_world_cm'])-origin;b=Vector(mount['upper_world_cm'])-origin;mesh.support(a,b,g['float_support_radii_cm'],g);hit=Vector(mount['surface_hit_world_cm'])-origin;n=Vector(mount['surface_normal']);mesh.box(hit+n*.15,[*g['mount_plate_half_cm'],g['mount_plate_thickness_cm']/2],'Steel',n);mesh.box(b-Vector((0,0,.4)),[*g['mount_plate_half_cm'],g['mount_plate_thickness_cm']/2],'Steel')
                for x in [-3.5,3.5]:mesh.bolt(hit+n*.8+Vector((x,0,0)),n,g)
            a=Vector(legs[0]['lower_world_cm'])-origin;b=Vector(legs[1]['upper_world_cm'])-origin;mesh.tube(a,b,g['cable_radius_cm'],g['cable_radius_cm'],'Steel',8,'tension wire')
        elif part=='Pylon':
            mesh.tube((0,0,g['pylon_bottom_cm']),(0,0,g['pylon_top_cm']),*g['pylon_radii_cm'],sides=24,tag='streamlined engine pylon')
            for z in g['pylon_flange_z_cm']:
                mesh.box((0,0,z),[*g['pylon_flange_half_cm'],.65],'Steel')
                for x in [-12,12]:
                    for y in [-7.5,7.5]:mesh.bolt((x,y,z+.65),(0,0,1),g)
        elif part=='Windscreen':
            points=rounded_rectangle(g['windscreen_glass_half_cm'],g['windscreen_glass_corner_cm']);start=len(mesh.v);depth=g['windscreen_glass_half_depth_cm'];count=len(points)
            for x in [-depth,depth]:mesh.v.extend([(x,y,z) for y,z in points])
            mesh.face([start+j for j in range(count)][::-1],[(-1,0,0)]*count,'Glass');mesh.face([start+count+j for j in range(count)],[(1,0,0)]*count,'Glass')
            for i in range(count):
                j=(i+1)%count;n=Vector((0,points[j][1]-points[i][1],points[i][0]-points[j][0])).normalized();mesh.face([start+i,start+j,start+count+j,start+count+i],[tuple(n)]*4,'Glass')
            frame(mesh,rounded_rectangle(g['windscreen_frame_half_cm'],g['windscreen_corner_cm']),g['windscreen_frame_radius_cm']);mesh.tube((0,0,-16.8),(0,0,16.8),g['windscreen_mullion_radius_cm'],g['windscreen_mullion_radius_cm'],'Metal',8,'centre mullion')
        name='SM_S21_Fittings_'+part;obj=mesh.create(name,materials);obj.matrix_world=original.matrix_world.copy();a=snapshot(obj.data);normal=np.array(mesh.n,dtype=np.float32);assert np.abs(a['normals']-normal).max()<1e-6
        xyz=a['xyz'].astype(float);faces=a['faces'];cross=np.cross(xyz[faces[:,1]]-xyz[faces[:,0]],xyz[faces[:,2]]-xyz[faces[:,0]]);assert np.linalg.norm(cross,axis=1).min()>1e-8,(part,'degenerate geometry')
        assert (cross*a['normals'].reshape(-1,3,3).mean(1)).sum(1).min()>0,(part,'normal winding')
        np.savez_compressed(out/(name+'-geometry.npz'),**a,roles=np.array(mesh.roles,dtype=np.int32))
        rows.append(dict(part=part,name=name,triangles=len(faces),vertices=len(xyz),details=mesh.details,matrix_world_cm=[list(r) for r in obj.matrix_world],bounds_unreal_local_cm=[(xyz*[1,-1,1]).min(0).tolist(),(xyz*[1,-1,1]).max(0).tolist()]))
    assert sum(r['triangles'] for r in rows)<=p['maximum_total_triangles']
    for name,old in context.items():assert all(np.array_equal(v,snapshot(bpy.data.objects[name].data)[k]) for k,v in old.items()),name
    for part in p['parts']:bpy.data.objects[part].hide_render=True
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'S21_Fittings.blend'));bpy.ops.wm.open_mainfile(filepath=str(out/'S21_Fittings.blend'),use_scripts=False,load_ui=False)
    for row in rows:
        expected=np.load(out/(row['name']+'-geometry.npz'));assert all(np.array_equal(v,expected[k]) for k,v in snapshot(bpy.data.objects[row['name']].data).items())
    assert not bpy.data.is_dirty and sha(source)==p['source_sha256']
    result=dict(result='FITTINGS_GEOMETRY_SAVED',pid=os.getpid(),parts=rows,total_triangles=sum(r['triangles'] for r in rows),original_mesh_arrays_preserved=True,source_reopened_clean=True,files={f.name:sha(f) for f in out.iterdir() if f.is_file()},native_visual_acceptance=False)
    write(out/'geometry-manifest.json',result);p['stage']='GEOMETRY_SAVED';write(profile,p);return dict(result=result['result'],total_triangles=result['total_triangles'],parts=len(rows),source_reopened_clean=True)
