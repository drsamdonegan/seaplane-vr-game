"""Deterministic Blender MCP authoring for the reference-inspired floatplane.

All generated vertices use the established body datum, not the old source's +15 cm
offset. Working cockpit meshes are preview dependencies only and never exported.
Call main() through execute_blender_code after inspecting the dedicated session.
"""
from pathlib import Path
import json, math, hashlib
import bpy, bmesh
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
P = json.loads((ROOT/'scripts/game/reference_aircraft.json').read_text())
OUT = ROOT/P['output']
ROLES = ['Red','Cream','Metal','Rubber','Wood','Leather','Green','Black','Repair']

def write(path, value): path.write_text(json.dumps(value, indent=2)+'\n')
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

class Mesh:
    def __init__(self): self.v=[]; self.f=[]; self.roles=[]
    def face(self, ids, role='Red'): self.f.append(ids); self.roles.append(ROLES.index(role))
    def tube(self, a, b, radius, role='Metal', sides=12, ry=None):
        a,b=Vector(a),Vector(b); d=(b-a).normalized(); ref=Vector((0,0,1)) if abs(d.z)<.9 else Vector((0,1,0)); u=d.cross(ref).normalized(); v=d.cross(u); s=len(self.v)
        for c in [a,b]:
            for j in range(sides):
                t=2*math.pi*j/sides; self.v.append(tuple(c+u*radius*math.cos(t)+v*(ry or radius)*math.sin(t)))
        self.face([s+j for j in reversed(range(sides))],role); self.face([s+sides+j for j in range(sides)],role)
        for j in range(sides): k=(j+1)%sides; self.face([s+j,s+k,s+sides+k,s+sides+j],role)
    def box(self, c, h, role='Metal'):
        s=len(self.v)
        self.v.extend([(c[0]+x*h[0],c[1]+y*h[1],c[2]+z*h[2]) for z in [-1,1] for y in [-1,1] for x in [-1,1]])
        for f in [[0,2,3,1],[4,5,7,6],[0,1,5,4],[2,6,7,3],[0,4,6,2],[1,3,7,5]]: self.face([s+i for i in f],role)
    def ribbon(self, pts, radius, role='Metal'):
        # Joined sweep, avoiding overlapping cylinders at every curve segment.
        s=len(self.v); n=len(pts); sides=8
        for i,p in enumerate(pts):
            p=Vector(p); d=(Vector(pts[min(i+1,n-1)])-Vector(pts[max(0,i-1)])).normalized(); ref=Vector((0,0,1)) if abs(d.z)<.9 else Vector((0,1,0)); u=d.cross(ref).normalized(); v=d.cross(u)
            for j in range(sides): t=j*math.tau/sides; self.v.append(tuple(p+radius*(u*math.cos(t)+v*math.sin(t))))
        for i in range(n-1):
            for j in range(sides): k=(j+1)%sides; self.face([s+i*sides+j,s+i*sides+k,s+(i+1)*sides+k,s+(i+1)*sides+j],role)
        self.face([s+j for j in reversed(range(sides))],role); self.face([s+(n-1)*sides+j for j in range(sides)],role)
    def create(self, part, pivot=(0,0,0)):
        name='SM_Reference_'+part; mesh=bpy.data.meshes.new(name)
        mesh.from_pydata([(x-pivot[0],y-pivot[1],z-pivot[2]) for x,y,z in self.v],[],self.f)
        for role in ROLES: mesh.materials.append(bpy.data.materials[role])
        for f,r in zip(mesh.polygons,self.roles): f.material_index=r; f.use_smooth=True
        bm=bmesh.new(); bm.from_mesh(mesh); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(mesh); bm.free(); mesh.update()
        obj=bpy.data.objects.new(name,mesh); bpy.context.scene.collection.objects.link(obj); obj.location=pivot; obj['reference_part']=part; obj['pivot_unreal_cm']=[pivot[0],-pivot[1],pivot[2]]
        return obj

def interpolate(stations, x):
    for index,(a,b) in enumerate(zip(stations,stations[1:])):
        if a[0]<=x<=b[0]:
            t=(x-a[0])/(b[0]-a[0]); before=stations[max(0,index-1)]; after=stations[min(len(stations)-1,index+2)]; width=b[0]-a[0]
            # Cubic tangents, clamped to each interval to keep convex section sizes.
            values=[]
            for k in range(1,len(a)):
                da=(b[k]-before[k])/(b[0]-before[0]); db=(after[k]-a[k])/(after[0]-a[0])
                v=(2*t**3-3*t*t+1)*a[k]+(t**3-2*t*t+t)*width*da+(-2*t**3+3*t*t)*b[k]+(t**3-t*t)*width*db
                values.append(max(min(a[k],b[k]),min(max(a[k],b[k]),v)))
            return values
    return stations[0][1:] if x<stations[0][0] else stations[-1][1:]

def hull():
    m=Mesh(); stations=P['hull_stations']; steps=int((stations[-1][0]-stations[0][0])/P['hull_step_cm'])+1; sides=P['hull_ring_sides']; lip=[[],[]]
    for i,x in enumerate(np.linspace(stations[0][0],stations[-1][0],steps)):
        ry,rz,zc=interpolate(stations,x); cx,rx,half=P['cockpit_opening']; u=(x-cx)/rx
        opening=half*min(1,math.sqrt(max(0,1-u*u))*2.2) if abs(u)<1 else 0
        cut=math.asin(min(.98,opening/ry))
        for j,t in enumerate(np.linspace(cut,math.tau-cut,sides+1)):
            m.v.append((x,ry*math.sin(t),zc+rz*math.cos(t)))
            if opening and j in [0,sides]: lip[0 if j==0 else 1].append(m.v[-1])
        if i:
            for j in range(sides): a=(i-1)*(sides+1)+j; b=i*(sides+1)+j; m.face([a,b,b+1,a+1])
    for start,reverse in [(0,True),((steps-1)*(sides+1),False)]:
        ids=[start+j for j in range(sides+1)]; m.face(ids[::-1] if reverse else ids)
    for path in lip: m.ribbon(path,1.5,'Leather')
    # Maintained access latches and small nose-side exhausts, clear of the cockpit.
    for side in [-1,1]:
        for x in [242,264,286,307]:
            ry,rz,zc=interpolate(stations,x); m.tube((x,side*(ry-2),zc+20),(x-13,side*(ry+9),zc+15),3.2,'Black',12)
        for x in [-155,-72,10,225,285]:
            ry,rz,zc=interpolate(stations,x); m.tube((x,side*ry,zc),(x,side*(ry+.5),zc),1.4,'Metal',8)
    return m.create('Hull')

def nose():
    m=Mesh(); rows=[(310,53),(320,55),(340,53),(356,48),(363,40),(363,29),(346,29)]; sides=64; z=P['nose_centre_z_cm']
    for x,r in rows:
        for j in range(sides): t=j*math.tau/sides; m.v.append((x,r*math.sin(t),z+r*math.cos(t)))
    for i in range(len(rows)-1):
        for j in range(sides): k=(j+1)%sides; m.face([i*sides+j,i*sides+k,(i+1)*sides+k,(i+1)*sides+j],'Black' if i>=5 else 'Red')
    # Visible recessed engine cylinders behind the annular cowling.
    for j in range(9):
        t=j*math.tau/9; d=Vector((0,math.sin(t),math.cos(t))); c=Vector((347,0,z)); m.tube(c+d*12,c+d*29,6,'Black',12)
        for r in [15,19,23,27]: m.tube(c+d*r,c+d*(r+1),7,'Metal',12)
    m.tube((348,0,z),(369,0,z),10,'Metal',24)
    return m.create('Nacelle',(335,0,z))

def airfoil(stations, side, m, control=False, tail=False, split_override=None):
    n=P['wing_chord_steps']; sign=side
    if control:
        low,high=([0,165] if tail else P['aileron_span']); span=sorted(set([low,high]+[r[0] for r in stations if low<r[0]<high]))
    else: span=[r[0] for r in stations]
    span=sorted(set(float(y) for a,b in zip(span,span[1:]) for y in np.linspace(a,b,5)))
    hinge=-355 if tail else P['aileron_hinge_x']; thickness=.09 if tail else P['wing_thickness']
    start=len(m.v)
    for i,y in enumerate(span):
        chord,cx,z=interpolate(stations,y); lead=cx+chord/2; trail=cx-chord/2
        cut=(lead-hinge)/chord
        split=(tail or P['aileron_span'][0]<=y<=P['aileron_span'][1]) if split_override is None else split_override
        lo,hi=(max(0,min(.99,cut+.004)),1) if control else (0,min(1,cut-.004) if split else 1)
        # Cosine sampling gives a rounded leading edge and thin trailing edge.
        ts=[lo+(hi-lo)*(.5-.5*math.cos(j*math.pi/n)) for j in range(n+1)]
        profile=[]
        for surf,values in [(1,ts),(-1,list(reversed(ts)))]:
            for u in values:
                h=5*thickness*chord*(.2969*math.sqrt(max(0,u))-.126*u-.3516*u*u+.2843*u**3-.1015*u**4)
                profile.append((lead-u*chord,sign*y,z+surf*h+chord*.015*math.sin(math.pi*u)))
        m.v.extend(profile); count=len(profile)
        if i:
            a=len(m.v)-2*count; b=len(m.v)-count
            for j in range(count): k=(j+1)%count; m.face([a+j,a+k,b+k,b+j])
    count=2*(n+1); m.face(list(reversed(range(start,start+count)))); m.face(list(range(len(m.v)-count,len(m.v))))

def wings():
    # Include the hinge start/end as stations so aileron gaps don't close diagonally.
    s=P['wing_stations']; s=sorted(s+[[y]+interpolate(s,y) for y in P['aileron_span']],key=lambda a:a[0]); result=[]; wing=Mesh()
    for side,part in [(1,'AileronL'),(-1,'AileronR')]:
        for low,high,cut in [(56,280,False),(280,470,True),(470,525,False)]:
            segment=[r for r in s if low<=r[0]<=high];airfoil(segment,side,wing,split_override=cut)
        m=Mesh(); airfoil(s,side,m,control=True); result.append(m.create(part,(-40,side*375,interpolate(s,375)[2])))
    result.append(wing.create('Wing')); return result

def floats():
    objs=[]; buoy=[]
    # Chined, stepped hull sections, unlike ellipsoids or smooth capsules.
    for cy,part in zip(P['float_centres_y'],['FloatR','FloatL']):
        m=Mesh(); s=P['float_stations']; ring=10
        for x,w,top,keel in s:
            depth=top-keel
            # Ordered ring with a slightly cambered deck.
            section=[(0,top+3),(.66*w,top+1),(w,top-.19*depth),(w,top-.58*depth),(.68*w,keel+.13*depth),(0,keel),(-.68*w,keel+.13*depth),(-w,top-.58*depth),(-w,top-.19*depth),(-.66*w,top+1)]
            m.v.extend([(x,cy+y,z) for y,z in section])
        for i in range(len(s)-1):
            for j in range(ring):
                k=(j+1)%ring; role='Cream' if j in [1,2,7,8] and 0<i<len(s)-2 else 'Black' if j in [3,4,5,6] else 'Red'
                m.face([i*ring+j,(i+1)*ring+j,(i+1)*ring+k,i*ring+k],role)
        m.face(list(reversed(range(ring)))); m.face(list(range((len(s)-1)*ring,len(s)*ring)))
        obj=m.create(part); objs.append(obj)
        # Capture the closed displaced volume before adding cleats/anti-slip detail.
        obj.data.calc_loop_triangles(); buoy.append(dict(part=part,vertices_cm=[list(v.co) for v in obj.data.vertices],triangles=[list(t.vertices) for t in obj.data.loop_triangles]))
        fittings=Mesh()
        for x in [-110,160]:
            w,top,keel=interpolate(s,x); fittings.box((x,cy,top+3),(16,13,.35),'Rubber'); fittings.tube((x,cy,top+3),(x,cy,top+8),1.8,'Metal'); fittings.tube((x,cy-8,top+8),(x,cy+8,top+8),1.5,'Metal')
        for x in [-190,215]:
            w,top,keel=interpolate(s,x); fittings.tube((x,cy,top+3),(x,cy,top+4),6,'Metal',24)
        fittings.create('FloatFittings'+part[-1])
    write(OUT/'buoyancy.json',buoy); return objs

def supports():
    lowering=P['float_support_lowering_cm']
    for cy,side in [(125,'L'),(-125,'R')]:
        m=Mesh()
        for x,bx in [(210,155),(-95,-35)]:
            a=Vector((x,cy,-56-lowering)); b=Vector((bx,math.copysign(46,cy),-20)); d=(b-a).normalized(); m.tube(a,b,5,'Red',16,ry=2.8)
            for c in [a,b]: m.tube(c-d*3,c+d*3,6,'Metal',16,ry=3.4)
        m.tube((-95,cy,-55-lowering),(160,math.copysign(43,cy),-20),1.3,'Metal',10)
        m.create('FloatStrut'+side)
    m=Mesh()
    for x in [-110,195]: m.tube((x,-125,-57-lowering),(x,125,-57-lowering),2.4,'Red',12)
    m.create('Pylon')

def tail():
    s=P['tailplane_stations']; stat=Mesh(); moving=Mesh()
    for side in [-1,1]: airfoil(s,side,stat,tail=True); airfoil(s,side,moving,control=True,tail=True)
    stat.create('Stabiliser',(-345,0,43)); moving.create('Elevator',(-355,0,43))
    for is_rudder,part in [(False,'Fin'),(True,'Rudder')]:
        m=Mesh(); ring=34
        fin=P['fin_stations']; dense=[[float(z)]+interpolate(fin,z) for a,b in zip(fin,fin[1:]) for z in np.linspace(a[0],b[0],6,endpoint=False)]+[fin[-1]]
        for z,chord,cx in dense:
            lead=cx+chord/2; trail=cx-chord/2; hinge=-374; lo,hi=(max(trail,min(lead,hinge)),trail) if is_rudder else (lead,max(trail,min(lead,hinge)))
            for surf in [1,-1]:
                us=np.linspace(0,1,ring//2)
                if surf<0: us=us[::-1]
                for u in us:
                    x=lo+(hi-lo)*u; full=(lead-x)/max(chord,1); y=surf*chord*.048*math.sin(math.pi*full); m.v.append((x,y,z))
        for i in range(len(dense)-1):
            for j in range(ring): k=(j+1)%ring; a=i*ring+j; b=(i+1)*ring+j; m.face([a,b,(i+1)*ring+k,i*ring+k],'Red')
        m.face(list(reversed(range(ring)))); m.face(list(range(len(m.v)-ring,len(m.v))))
        m.create(part,(-374,0,100) if is_rudder else (-345,0,90))

def propeller():
    m=Mesh(); cx,cy,cz=P['propeller_centre']; sides=48; rings=[(cx-12,17),(cx,19),(cx+9,17),(cx+20,10),(cx+27,1)]
    for x,r in rings:
        for j in range(sides): t=j*math.tau/sides; m.v.append((x,r*math.sin(t),cz+r*math.cos(t)))
    for i in range(len(rings)-1):
        for j in range(sides): k=(j+1)%sides; m.face([i*sides+j,i*sides+k,(i+1)*sides+k,(i+1)*sides+j],'Cream')
    m.face(list(reversed(range(sides))),'Cream')
    for sign in [-1,1]:
        start=len(m.v); blade=[(12,6,0),(28,11,2),(56,15,5),(85,13,7),(109,7,5),(120,.8,2)]
        for r,w,sweep in blade:
            for j in range(16):
                t=j*math.tau/16; y=sweep+w*math.cos(t); x=2*math.sin(t)+(1-r/150)*.35*y
                # Clocked 25 degrees like the reference propeller.
                yy=sign*(y*math.cos(.44)+r*math.sin(.44)); zz=sign*(r*math.cos(.44)-y*math.sin(.44)); m.v.append((cx-4+x,yy,cz+zz))
        for i in range(len(blade)-1):
            for j in range(16): k=(j+1)%16; m.face([start+i*16+j,start+i*16+k,start+(i+1)*16+k,start+(i+1)*16+j],'Cream' if i==len(blade)-2 else 'Wood')
        m.face(list(range(start,start+16)),'Wood'); m.face(list(range(len(m.v)-16,len(m.v))),'Cream')
    m.create('PropHub',(cx,cy,cz))

def windscreen():
    m=Mesh(); vertices=[]; seg=24
    # Short curved windscreen, clear above the retained instrument panel.
    for j in range(seg+1):
        t=-math.pi/2+j*math.pi/seg; y=53*math.sin(t); base=58+10*math.cos(t); x=192+20*math.cos(t); top=base+35*math.cos(t)
        vertices.extend([(x,y,base),(x-12*math.cos(t),y,top)])
    glass=bpy.data.meshes.new('ReferenceGlass'); glass.from_pydata(vertices,[],[[2*j,2*j+2,2*j+3,2*j+1] for j in range(seg)]); glass.materials.append(bpy.data.materials['Glass']); ob=bpy.data.objects.new('SM_Reference_WindscreenGlass',glass); bpy.context.scene.collection.objects.link(ob); ob['reference_part']='WindscreenGlass'; ob['pivot_unreal_cm']=[0,0,0]
    m.ribbon(vertices[::2],.9,'Red'); m.ribbon(vertices[1::2],.8,'Metal'); m.tube(vertices[seg],vertices[seg+1],.65,'Red',8); m.create('Windscreen')

def materials():
    colors={'Red':P['paint_linear'],'Cream':P['cream_linear'],'Metal':[.23,.25,.24],'Rubber':[.012,.013,.012],'Wood':[.25,.1,.027],'Leather':[.055,.021,.009],'Green':[.08,.14,.023],'Black':[.024,.021,.018],'Repair':[.31,.025,.014]}
    for role,c in colors.items():
        mat=bpy.data.materials.new(role); mat.diffuse_color=(*c,1); mat.use_nodes=True; bs=mat.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=(*c,1); bs.inputs['Roughness'].default_value=.45; bs.inputs['Metallic'].default_value=.65 if role=='Metal' else .12
    mat=bpy.data.materials.new('Glass'); mat.diffuse_color=(.35,.6,.62,.18); mat.use_nodes=True; bs=mat.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=(.35,.6,.62,1); bs.inputs['Roughness'].default_value=.12; bs.inputs['Transmission Weight'].default_value=.96; bs.inputs['Alpha'].default_value=.18; mat.surface_render_method='DITHERED'

def preview_cockpit():
    source=(ROOT/P['cockpit_source']).resolve()
    with bpy.data.libraries.load(str(source),link=False) as (available,dest): dest.objects=[n for n in available.objects if n in P['cockpit_parts']]
    rows=[]; metrics=json.loads((source.parent/'candidate.json').read_text())['metrics']['parts']
    for obj in dest.objects:
        origin=metrics[obj.name]['source_origin_cm']; obj.parent=None; obj.location=(origin[0],origin[1],origin[2]-15); bpy.context.scene.collection.objects.link(obj); obj.name='Preview_'+obj.name; obj['preview_only']=True; rows.append(dict(name=obj.name,location=list(obj.location)))
    write(OUT/'protected-cockpit-preview.json',dict(source=str(source),sha256=sha(source),objects=rows))

def studio():
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=32; sc.cycles.use_denoising=True; sc.render.resolution_x,sc.render.resolution_y=P['render_resolution']; sc.render.resolution_percentage=100
    sc.world=bpy.data.worlds.new('ReferenceStudio'); sc.world.use_nodes=True; sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.32,.37,.43,1); sc.world.node_tree.nodes['Background'].inputs[1].default_value=.6
    sc.view_settings.view_transform='AgX'; sc.render.image_settings.file_format='PNG'; sc.render.film_transparent=False
    for name,loc,power,size in [('Key',(400,-600,900),4000000,700),('Fill',(-400,450,500),2000000,600),('Rim',(-500,-100,700),3000000,400)]:
        data=bpy.data.lights.new(name,'AREA'); data.energy=power; data.shape='DISK'; data.size=size; ob=bpy.data.objects.new(name,data); sc.collection.objects.link(ob); ob.location=loc; ob.rotation_euler=(Vector((0,0,0))-ob.location).to_track_quat('-Z','Y').to_euler()
    data=bpy.data.cameras.new('ReviewCamera'); cam=bpy.data.objects.new('ReviewCamera',data); sc.collection.objects.link(cam); sc.camera=cam; data.clip_start=1; data.clip_end=10000; data.lens=48

def render(view='quarter'):
    sc=bpy.context.scene; eye,target=P['cameras'][view]; sc.camera.location=eye; sc.camera.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler(); sc.camera.data.lens=24 if view=='pilot' else 48; sc.render.filepath=str(OUT/('review-'+view+'.png')); bpy.ops.render.render(write_still=True); return dict(image=sc.render.filepath)

def main():
    assert not bpy.data.is_dirty, 'Inspect and save the dedicated source before replacing the scene'
    assert not (OUT/'ReferenceFloatplane.blend').exists(), 'Preserve the prior source; use a reviewed revision'
    OUT.mkdir(parents=True,exist_ok=True); bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True); bpy.context.scene.unit_settings.system='METRIC'; bpy.context.scene.unit_settings.scale_length=.01
    materials(); hull(); nose(); wings(); floats(); supports(); tail(); propeller(); windscreen(); preview_cockpit(); studio()
    parts=[]
    for obj in bpy.context.scene.objects:
        if 'reference_part' not in obj: continue
        obj.data.calc_loop_triangles(); parts.append(dict(part=obj['reference_part'],name=obj.name,pivot_unreal_cm=list(obj['pivot_unreal_cm']),triangles=len(obj.data.loop_triangles),vertices=len(obj.data.vertices)))
    assert sum(p['triangles'] for p in parts)<P['maximum_triangles']
    write(OUT/'geometry-manifest.json',dict(parts=parts,triangles=sum(p['triangles'] for p in parts),stage='GEOMETRY'))
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'ReferenceFloatplane.blend')); return dict(result='GEOMETRY_SAVED',parts=len(parts),triangles=sum(p['triangles'] for p in parts),source=bpy.data.filepath)
