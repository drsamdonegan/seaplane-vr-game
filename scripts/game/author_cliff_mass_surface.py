"""Blender MCP: continuous eastern face with its perimeter buried in the old wall."""
from pathlib import Path
import bpy,numpy as np,math,json,hashlib
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/cliff-mass-v4'
SOURCE=ROOT/'artifacts/environment/cliff-structure-v8/CliffStructure.blend'

def smooth(x):
    t=float(np.clip(x,0,1));return t*t*(3-2*t)

def main():
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
    assert not OUT.exists()
    wall=bpy.data.objects['SM_NAV_InteriorCliff_01'];angles=np.linspace(-56,-14,181)
    rows=[];tops=[];fits=[];clearances=[]
    for a in angles:
        direction=Vector((math.cos(math.radians(a)),math.sin(math.radians(a)),0));samples=[]
        for z in np.arange(-1,43,.25):
            hit,p,n,f=wall.ray_cast(Vector((0,100,float(z))),direction,distance=350)
            if not hit:break
            samples.append((z,math.hypot(p.x,p.y-100)))
        assert len(samples)>90,(a,len(samples))
        top=samples[-1][0]-.75;heights=np.linspace(-1,top,131);radii=[]
        for z in heights:
            hit,p,n,f=wall.ray_cast(Vector((0,100,float(z))),direction,distance=350)
            assert hit
            radii.append(math.hypot(p.x,p.y-100))
        heights=np.array(heights);radii=np.array(radii);fit=np.polyfit(heights[(heights>3)&(heights<top-2)],radii[(heights>3)&(heights<top-2)],1)
        clearances.append(float(np.max(np.polyval(fit,heights)-radii)));fits.append(fit);tops.append(top);rows.append(radii)
    vertices=[];weights=[]
    for ai,a in enumerate(angles):
        angle=math.radians(a)
        for zi,z in enumerate(np.linspace(-1,tops[ai],131)):
            old=rows[ai][zi];fit=np.polyval(fits[ai],z)
            recess=0
            for centre,width,depth,lean in [(-48,2.8,2.2,.055),(-29,4.2,2.9,-.065)]:
                recess+=depth*max(0,1-abs(a-centre-lean*(z-18))/width)
            broad=float(np.interp(a,[-56,-50,-41,-34,-23,-14],[0,-1.1,.2,-.6,-1.4,0]))
            target=fit-clearances[ai]-3.3+recess+broad
            # The entire interior is in front of the old surface; recesses remain
            # part of one connected mass, with no repeated rock instances.
            assert target<old-.2
            weight=smooth((a+56)/3)*smooth((-14-a)/3)*smooth((z+1)/3)*smooth((tops[ai]-z)/4)
            radius=old+.2+(target-old-.2)*weight
            vertices.append((radius*math.cos(angle),100+radius*math.sin(angle),float(z)));weights.append(weight)
    faces=[]
    for i in range(180):
        for j in range(130):
            a=i*131+j;b=(i+1)*131+j
            faces.extend([(a,a+1,b),(a+1,b+1,b)])
    m=bpy.data.meshes.new('CliffMassSurface_01');m.from_pydata(vertices,[],faces);m.update()
    # Chart winding must face the lagoon.
    for f in m.polygons:
        assert f.normal.dot(Vector((-f.center.x,100-f.center.y,0)))>0
        f.use_smooth=True
    uv=m.uv_layers.new(name='UVMap')
    for loop in m.loops:
        index=loop.vertex_index;uv.data[loop.index].uv=(index//131/180,index%131/130)
    o=bpy.data.objects.new('SM_CliffMass_01',m);bpy.context.scene.collection.objects.link(o)
    OUT.mkdir(parents=True)
    for im in bpy.data.images:
        if im.filepath:im.filepath=bpy.path.abspath(im.filepath)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffMass.blend'))
    result=dict(result='SOURCE_CANDIDATE',vertices=len(vertices),triangles=len(faces),angle_range=[-56,-14],top_range=[min(tops),max(tops)],perimeter_burial_m=.2,interior_clearance_m=.2,max_fit_clearance_m=max(clearances),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),native_changed=False)
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
