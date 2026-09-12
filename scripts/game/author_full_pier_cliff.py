"""Blender MCP: replace the complete 02B backing and overlay with one surface."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,math,runpy
from mathutils import Vector,noise
from mathutils.kdtree import KDTree
ROOT=Path(__file__).resolve().parents[2]

def smooth(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)

def depth_sections(mesh):
    mesh.materials.clear()
    for name in ['FullPierDryLimestone','FullPierSubmergedSediment']:
        mesh.materials.append(bpy.data.materials.get(name) or bpy.data.materials.new(name))
    counts=[0,0]
    for face in mesh.polygons:
        face.material_index=int(min(mesh.vertices[i].co.z for i in face.vertices)<-2.5)
        counts[face.material_index]+=1
    return counts

def main():
    source=ROOT/'artifacts/environment/cliff-structure-v8/CliffStructure.blend'
    prior=ROOT/'artifacts/environment/continuation/cliff-mass-v61/CliffMass.blend'
    out=ROOT/'artifacts/environment/continuation/cliff-mass-v68'
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and not out.exists()
    assert hashlib.sha256(source.read_bytes()).hexdigest()=='888a2deb9e40e06b2b07bd387450236055054cb9930344be24a4f82fb6c956d3'
    assert hashlib.sha256(prior.read_bytes()).hexdigest()=='b8f9cafb6e1cdd521a7b9df635ea8e7640a79f92a886c443543b4647e91fc0eb'
    original=bpy.data.objects['SM_NAV_InteriorCliff_02_B']
    with bpy.data.libraries.load(str(prior),link=False) as (src,dst):dst.objects=['SM_PierLimestone_02B']
    overlay=dst.objects[0];bpy.context.scene.collection.objects.link(overlay)
    rows=[]
    for angle in np.arange(-4,45,.25):
        direction=Vector((math.cos(math.radians(angle)),math.sin(math.radians(angle)),0));points=[]
        for z in np.arange(2,45,.5):
            hit,p,_,_=overlay.ray_cast(Vector((0,100,float(z))),direction,distance=350)
            if hit:points.append((z,math.hypot(p.x,p.y-100)))
        if len(points)>20:
            q=np.asarray(points);rows.append((angle,np.polyfit(q[:,0],q[:,1],1)))
    assert len(rows)>120
    stations=np.array([row[0] for row in rows]);fits=np.array([row[1] for row in rows])
    kernel=np.exp(-.5*(np.arange(-8,9)/3)**2);kernel/=kernel.sum()
    for col in range(2):fits[:,col]=np.convolve(np.pad(fits[:,col],8,mode='edge'),kernel,mode='valid')
    scanfile=ROOT/'artifacts/environment/coastal-cliff-02-source/coastal_cliff_02_4k.blend'
    with bpy.data.libraries.load(str(scanfile),link=False) as (src,dst):dst.objects=['coastal_cliff_02_LOD3']
    bpy.context.scene.collection.objects.link(dst.objects[0])
    xs,zs,field,missing=runpy.run_path(str(ROOT/'scripts/game/author_eastern_field.py'))['measured_relief']()
    for axis,sigma in [(0,1.1),(1,1.5)]:
        radius=math.ceil(3*sigma);k=np.exp(-.5*(np.arange(-radius,radius+1)/sigma)**2);k/=k.sum()
        field=np.apply_along_axis(lambda q:np.convolve(np.pad(q,radius,mode='edge'),k,mode='valid'),axis,field)
    def sample(u,z):
        u=u+.45*np.sin(z*.15);z=z+.12*np.sin(u*.17)
        a=((u-xs[0])/(xs[-1]-xs[0]))%2;b=((z-zs[0])/(zs[-1]-zs[0]))%2
        a=np.minimum(a,2-a)*(len(xs)-1);b=np.minimum(b,2-b)*(len(zs)-1)
        i=np.minimum(a.astype(int),len(xs)-2);j=np.minimum(b.astype(int),len(zs)-2);x=a-i;y=b-j
        return (1-x)*((1-y)*field[i,j]+y*field[i,j+1])+x*((1-y)*field[i+1,j]+y*field[i+1,j+1])
    candidate=original.copy();candidate.data=original.data.copy();candidate.name='SM_FullPierLimestone_68';bpy.context.scene.collection.objects.link(candidate);m=candidate.data
    bm=bmesh.new();bm.from_mesh(m)
    for _ in range(4):
        edges=[e for e in bm.edges if e.calc_length()>.5 and any(.2<v.co.z<49 and -6<math.degrees(math.atan2(v.co.y-100,v.co.x))<47 for v in e.verts)]
        if not edges:break
        bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
    bmesh.ops.poke(bm,faces=[f for f in bm.faces if len(f.verts)>3],center_mode='MEAN_WEIGHTED')
    bm.verts.ensure_lookup_table();bm.verts.index_update();boundary=sorted({v.index for e in bm.edges if e.is_boundary for v in e.verts})
    bm.to_mesh(m);bm.free();m.update()
    before=np.array([v.co[:] for v in m.vertices]);x,y,z=before.T;a=np.degrees(np.arctan2(y-100,x));rad=np.hypot(x,y-100)
    kd=KDTree(len(boundary))
    for n,i in enumerate(boundary):kd.insert(Vector(before[i]),n)
    kd.balance();distance=np.array([kd.find(Vector(v))[2] for v in before])
    weight=smooth(distance/6.5)*smooth((z-.3)/2.7)*smooth((a-stations[0])/2)*smooth((stations[-1]-a)/2)
    fitted=np.interp(a,stations,fits[:,0])*z+np.interp(a,stations,fits[:,1])
    u=np.radians(a-stations[0])*fitted*.7;cell=np.floor(u/9);t=smooth(u/9-cell)
    def patch(n):
        h=np.mod(np.sin(n*127.1+31.7)*43758.5453,1)
        return sample(u/.55+h*31,z/.55+h*11)
    relief=patch(cell)*(1-t)+patch(cell+1)*t
    # A complete wall can remove the old cap shelves instead of hiding only its lower face.
    target=fitted+.12*(rad-fitted)+.4*relief
    after=before.copy();new_rad=rad+weight*(target-rad)
    after[:,0]=x*new_rad/rad;after[:,1]=100+(y-100)*new_rad/rad
    after[weight==0]=before[weight==0];after[boundary]=before[boundary]
    assert np.isfinite(after).all() and np.array_equal(before[:,2],after[:,2])
    assert np.array_equal(before[boundary],after[boundary]) and np.array_equal(before[z<=.3],after[z<=.3])
    m.vertices.foreach_set('co',after.ravel())
    for key in ['custom_normal','sharp_edge']:
        if m.attributes.get(key):m.attributes.remove(m.attributes[key])
    for f in m.polygons:f.use_smooth=True
    m.update();assert all(f.area>1e-10 for f in m.polygons)
    for obj in list(bpy.data.objects):
        if obj not in [original,overlay,candidate]:bpy.data.objects.remove(obj,do_unlink=True)
    for im in bpy.data.images:
        if im.filepath:im.filepath=bpy.path.abspath(im.filepath)
    sections=depth_sections(m)
    out.mkdir(parents=True);np.savez_compressed(out/'shape-comparison.npz',before=before,after=after,boundary=boundary,weights=weight,stations=stations,fits=fits)
    result=dict(result='SOURCE_CANDIDATE',candidate_object=candidate.name,original_object=original.name,previous_overlay=overlay.name,triangles=len(m.polygons),vertices=len(m.vertices),uv_channels=len(m.uv_layers),boundary_vertices=len(boundary),changed_vertices=int(np.count_nonzero(weight)),max_displacement_m=float(np.linalg.norm(after-before,axis=1).max()),heights_boundary_submerged_preserved=True,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),overlay_sha256=hashlib.sha256(prior.read_bytes()).hexdigest(),scan_missing_filled=missing,scope='Complete original02B surface replaces native sectors127/128/129/130/227 and overlay354 only after native review. Shared edges, all heights and underwater positions preserved. Visual, tree contacts and collision not yet accepted.')
    result['material_sections']=sections
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');bpy.ops.wm.save_as_mainfile(filepath=str(out/'CliffMass.blend'));return result
