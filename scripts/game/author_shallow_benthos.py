"""Original small marine plants and coral meshes, executed in inspected Blender MCP."""
from pathlib import Path
import bpy, math, json, hashlib
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/continuation/shallow-benthos-v1'

def h(i):return (math.sin(i*127.1+31.7)*43758.5453)%1

def mesh(name,vertices,faces,colours):
    m=bpy.data.meshes.new(name);m.from_pydata(vertices,[],faces);m.update()
    o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o)
    uv=m.uv_layers.new(name='UVMap');c=m.color_attributes.new(name='Benthos',type='FLOAT_COLOR',domain='POINT')
    for a,b in zip(c.data,colours):a.color=b
    for p in m.polygons:
        p.use_smooth=True
        for li in p.loop_indices:
            v=m.vertices[m.loops[li].vertex_index].co;uv.data[li].uv=(v.x*.05,v.z*.04)
    return o

def grass(variant):
    vs=[];fs=[];cs=[]
    for blade in range(38+variant*7):
        k=blade+variant*179;a=h(k+3)*math.tau;r=math.sqrt(h(k+9))*27
        base=Vector((math.cos(a)*r,math.sin(a)*r,0));yaw=a+(h(k+7)-.5)*2
        side=Vector((math.cos(yaw),math.sin(yaw),0));lean=Vector((-side.y,side.x,0))
        length=24+47*h(k+1);width=.7+1.2*h(k+4);bend=8+25*h(k+6)
        start=len(vs)
        for j in range(8):
            t=j/7;tip=base+lean*(bend*t*t)+Vector((0,0,length*(t-.28*t*t)))+side*(3*math.sin(t*4+k)*t*t)
            w=width*(1-t)**.65+.015
            for column in [-1,0,1]:
                v=tip+side*w*column+Vector((0,0,.12*w*(1-abs(column))))
                vs.append(tuple(v));shade=.55+.45*t;variation=.8+.4*h(k+10)
                cs.append((.048*shade*variation,.078*shade*variation,.012*shade,t))
        for j in range(7):
            for col in range(2):
                a=start+j*3+col;b=a+3;fs.extend([(a,b,b+1),(a,b+1,a+1)])
    return mesh('SM_Seagrass_'+str(variant+1).zfill(2),vs,fs,cs)

def coral(variant):
    vs=[];fs=[];cs=[]
    def branch(points,radius,key):
        first=len(vs)
        for j,p in enumerate(points):
            t=j/(len(points)-1);axis=(points[min(j+1,len(points)-1)]-points[max(0,j-1)]).normalized()
            u=axis.cross(Vector((0,1,0))).normalized();v=axis.cross(u).normalized()
            for n in range(6):
                a=n*math.tau/6;rr=radius*(1-.9*t)*(1+.12*math.sin(n*3+j*5+key))
                vs.append(tuple(p+rr*(u*math.cos(a)+v*math.sin(a))))
                tone=.7+.3*h(key+n+j);cs.append((.14*tone,.067*tone,.053*tone,t))
        for j in range(len(points)-1):
            for n in range(6):
                a=first+j*6+n;b=first+j*6+(n+1)%6;fs.extend([(a,a+6,b+6),(a,b+6,b)])
        fs.append(tuple(first+(len(points)-1)*6+n for n in range(6)))
    for stem in range(9+variant*3):
        k=stem+variant*69;angle=h(k+40)*math.tau
        base=Vector((math.cos(angle)*h(k+3)*14,math.sin(angle)*h(k+3)*14,0))
        height=17+h(k+5)*22;direction=Vector((math.cos(angle),math.sin(angle),0))
        pts=[base+direction*(j/5)**1.6*12+Vector((0,0,j/5*height)) for j in range(6)]
        branch(pts,1.1+.5*h(k+8),k)
        for fork in range(3):
            p=pts[2+fork];d=Vector((math.cos(angle+1.5+fork*1.7),math.sin(angle+1.5+fork*1.7),1.3)).normalized()
            branch([p+d*j*(2.5+h(k+fork)*2) for j in range(4)],.7,k+fork*17)
    return mesh('SM_Coral_'+str(variant+1).zfill(2),vs,fs,cs)

def main():
    assert not OUT.exists(),'Fresh source output required'
    assert bpy.data.filepath=='' and not bpy.data.is_dirty,'Inspected clean dedicated startup required'
    bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True)
    OUT.mkdir(parents=True);bpy.context.scene.unit_settings.scale_length=.01
    made=[grass(i) for i in range(3)]+[coral(i) for i in range(2)];rows=[]
    mat=bpy.data.materials.new('Benthos_VertexColour');mat.use_nodes=True
    n=mat.node_tree.nodes.new('ShaderNodeVertexColor');n.layer_name='Benthos'
    mat.node_tree.links.new(n.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    for o in made:
        o.data.materials.append(mat);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
        tri=o.modifiers.new('Explicit triangles','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=tri.name)
        path=OUT/(o.name+'.fbx')
        bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        rows.append(dict(name=o.name,triangles=len(o.data.polygons),vertices=len(o.data.vertices),bounds_cm=[[min(v.co[i] for v in o.data.vertices) for i in range(3)],[max(v.co[i] for v in o.data.vertices) for i in range(3)]],sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Benthos.blend'))
    result=dict(result='SOURCE_SAVED',provenance='Original deterministic authored meshes; no third-party inputs',assets=rows,AAA_accepted=False)
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');return result
