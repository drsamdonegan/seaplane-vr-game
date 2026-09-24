"""Blender MCP: one continuous face carrying measured scan relief over its height."""
from pathlib import Path
import bpy, numpy as np, math, json, hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/coastal-cliff-02-source/coastal_cliff_02_4k.blend'
BACKING=ROOT/'artifacts/environment/cliff-structure-v8/CliffStructure.blend'
OUT=ROOT/'artifacts/environment/cliff-mass-v10'

def smooth(t):
    t=float(np.clip(t,0,1));return t*t*(3-2*t)

def measured_relief():
    scan=bpy.data.objects['coastal_cliff_02_LOD3'];m=scan.data
    p=np.array([v.co[:] for v in m.vertices]);a=math.atan(.6);c,s=math.cos(a),math.sin(a)
    q=p.copy();q[:,1]=p[:,1]*c-p[:,2]*s;q[:,2]=p[:,1]*s+p[:,2]*c
    tree=BVHTree.FromPolygons(q.tolist(),[list(f.vertices) for f in m.polygons],all_triangles=True)
    # Read the actual eroded surface as a single non-repeating relief chart.
    xs=np.linspace(np.quantile(q[:,0],.025),np.quantile(q[:,0],.975),281)
    zs=np.linspace(np.quantile(q[:,2],.05),np.quantile(q[:,2],.94),181)
    field=np.full((len(xs),len(zs)),np.nan);valid=[]
    for i,x in enumerate(xs):
        for j,z in enumerate(zs):
            hit,n,f,d=tree.ray_cast(Vector((float(x),-30,float(z))),Vector((0,1,0)),60)
            if hit is not None:field[i,j]=hit.y;valid.append((i,j))
    assert len(valid)>.8*field.size,(len(valid),field.size)
    kd=KDTree(len(valid))
    for n,(i,j) in enumerate(valid):kd.insert((i,j,0),n)
    kd.balance();missing=int(np.isnan(field).sum())
    for i,j in np.argwhere(np.isnan(field)):
        co,n,d=kd.find((int(i),int(j),0));ii,jj=valid[n];field[i,j]=field[ii,jj]
    xx,zz=np.meshgrid(xs,zs,indexing='ij')
    fit=np.linalg.lstsq(np.stack((xx.ravel(),zz.ravel(),np.ones(field.size)),axis=1),field.ravel(),rcond=None)[0]
    relief=field-(fit[0]*xx+fit[1]*zz+fit[2])
    # Metre-scale erosion, with the scan's overall lean removed independently.
    relief*=.75
    return xs,zs,relief,missing

def main():
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
    assert not OUT.exists()
    xs,zs,relief,missing=measured_relief()
    field=relief
    with bpy.data.libraries.load(str(BACKING),link=False) as (src,dst):dst.objects=['SM_NAV_InteriorCliff_01']
    wall=dst.objects[0];bpy.context.scene.collection.objects.link(wall)
    angles=np.linspace(-56,-14,281);rows=[];tops=[];fits=[]
    for angle in angles:
        a=math.radians(angle);direction=Vector((math.cos(a),math.sin(a),0));samples=[]
        for z in np.arange(-1,46,.25):
            hit,p,n,f=wall.ray_cast(Vector((0,100,float(z))),direction,distance=350)
            if not hit:break
            samples.append((z,math.hypot(p.x,p.y-100)*.7))
        assert len(samples)>95,(angle,len(samples))
        top=samples[-1][0]-.35;heights=np.linspace(-1,top,181);radii=[]
        for z in heights:
            hit,p,n,f=wall.ray_cast(Vector((0,100,float(z))),direction,distance=350)
            assert hit,(angle,z);radii.append(math.hypot(p.x,p.y-100)*.7)
        rows.append(radii);tops.append(top);fits.append(np.polyfit(heights,np.array(radii),1))
    vertices=[];clearances=[]
    for i,angle in enumerate(angles):
        heights=np.linspace(-1,tops[i],181);old=np.array(rows[i]);base=np.polyval(fits[i],heights)
        proposed=base+relief[i];shift=float(np.max(proposed-old))+.35
        for j,z in enumerate(heights):
            weight=smooth((angle+56)/4)*smooth((-14-angle)/4)*smooth((z+1)/3)*smooth((tops[i]-z)/3)
            target=proposed[j]-shift
            assert target<=old[j]-.349
            r=(old[j]+.25)*(1-weight)+target*weight
            a=math.radians(angle);vertices.append((r*math.cos(a)/.7,100+r*math.sin(a)/.7,float(z)))
        clearances.append(shift)
    faces=[]
    for i in range(280):
        for j in range(180):
            a=i*181+j;b=(i+1)*181+j;faces.extend([(a,a+1,b),(a+1,b+1,b)])
    mesh=bpy.data.meshes.new('EasternMeasuredRelief');mesh.from_pydata(vertices,[],faces);mesh.update()
    for f in mesh.polygons:
        assert f.normal.dot(Vector((-f.center.x,100-f.center.y,0)))>0;f.use_smooth=True
    uv=mesh.uv_layers.new(name='UVMap')
    for loop in mesh.loops:
        i,j=divmod(loop.vertex_index,181);uv.data[loop.index].uv=(i/280,j/180)
    obj=bpy.data.objects.new('SM_CliffMass_01',mesh);bpy.context.scene.collection.objects.link(obj)
    OUT.mkdir()
    for image in bpy.data.images:
        if image.filepath:image.filepath=bpy.path.abspath(image.filepath)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffMass.blend'))
    result=dict(result='SOURCE_CANDIDATE',triangles=len(faces),vertices=len(vertices),scan_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),backing_sha256=hashlib.sha256(BACKING.read_bytes()).hexdigest(),scan_grid=list(field.shape),scan_missing_filled=missing,scan_relief_range_m=[float(relief.min()),float(relief.max())],top_range_m=[min(tops),max(tops)],front_shift_range_m=[min(clearances),max(clearances)],perimeter_burial_world_m=.25,native_changed=False,method='One scan relief chart projected over the full wall; vertically rescaled, no repeated instances. Source comparison required.')
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');return result
