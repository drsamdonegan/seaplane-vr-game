"""Blender MCP: reduce coarse repeated relief on the adjoining eastern 01 wall."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,math,runpy
from mathutils import Vector
from mathutils.kdtree import KDTree
ROOT=Path(__file__).resolve().parents[2]

def smooth(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)

def main(revision=71):
    assert revision in [71,72]
    source=ROOT/'artifacts/environment/cliff-mass-v14/CliffMass.blend'
    out=ROOT/('artifacts/environment/continuation/cliff-mass-v'+str(revision))
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and not out.exists()
    assert hashlib.sha256(source.read_bytes()).hexdigest()=='aa41ee6294d778338905793d07b924f914c9c025391666ddbdd9d091fe5c8491'
    previous=bpy.data.objects['SM_CliffMass_01'];assert len(previous.data.polygons)==225278
    rows=[]
    for angle in np.arange(-72,-4.99,.5):
        d=Vector((math.cos(math.radians(angle)),math.sin(math.radians(angle)),0));points=[]
        for z in np.arange(2,46,.5):
            hit,p,_,_=previous.ray_cast(Vector((0,100,float(z))),d,distance=350)
            if hit:points.append([z,math.hypot(p.x,p.y-100)])
        if len(points)>20:
            values=np.asarray(points);rows.append([angle,np.polyfit(values[:,0],values[:,1],1)])
    assert len(rows)>30
    stations=np.array([r[0] for r in rows]);fits=np.array([r[1] for r in rows]);kernel=np.exp(-.5*(np.arange(-4,5)/1.5)**2);kernel/=kernel.sum()
    for i in range(2):fits[:,i]=np.convolve(np.pad(fits[:,i],4,mode='edge'),kernel,mode='valid')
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
    candidate=previous.copy();candidate.data=previous.data.copy();candidate.name='SM_EasternLimestone_'+str(revision);bpy.context.scene.collection.objects.link(candidate);m=candidate.data
    bm=bmesh.new();bm.from_mesh(m)
    if revision>=71:
        # Split triangles at the fixed submerged limit before moving vertices.
        # Vertex-only guards let long faces interpolate deformation below it.
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-7,plane_co=Vector((0,0,.3)),plane_no=Vector((0,0,1)),clear_inner=False,clear_outer=False)
    for _ in range(4):
        edges=[e for e in bm.edges if e.calc_length()>(.45 if revision==71 else .65) and any(.2<v.co.z<49 and -74<math.degrees(math.atan2(v.co.y-100,v.co.x))<-3 for v in e.verts)]
        if not edges:break
        bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
    bmesh.ops.poke(bm,faces=[f for f in bm.faces if len(f.verts)>3],center_mode='MEAN_WEIGHTED');bm.verts.ensure_lookup_table();bm.verts.index_update()
    boundary=sorted({v.index for e in bm.edges if e.is_boundary for v in e.verts});bm.to_mesh(m);bm.free();m.update()
    before=np.array([v.co[:] for v in m.vertices]);x,y,z=before.T;angle=np.degrees(np.arctan2(y-100,x));rad=np.hypot(x,y-100)
    kd=KDTree(len(boundary))
    for n,i in enumerate(boundary):kd.insert(Vector(before[i]),n)
    kd.balance();distance=np.array([kd.find(Vector(v))[2] for v in before])
    weight=smooth(distance/3)*smooth((z-.3)/2.7)*smooth((angle+73)/3)*smooth((-4-angle)/3)
    fitted=np.interp(angle,stations,fits[:,0])*z+np.interp(angle,stations,fits[:,1])
    u=np.radians(angle+64)*fitted*.7;cell=np.floor(u/9);t=smooth(u/9-cell)
    def patch(n):
        h=np.mod(np.sin(n*127.1+31.7)*43758.5453,1);return sample(u/.55+h*31,z/.55+h*11)
    relief=patch(cell)*(1-t)+patch(cell+1)*t;target=fitted+.12*(rad-fitted)+.35*relief
    if revision>=72:
        # The first candidate returned as much as 13m of radial change to the
        # fixed coast in 2.7m of height, making an exposed basal spear. Give
        # that return a broad foot and scale the edge blend to its displacement.
        weight=smooth(distance/(3+.6*np.abs(target-rad)))*smooth((z-.3)/9)*smooth((angle+73)/3)*smooth((-4-angle)/3)
    after=before.copy();radius=rad+weight*(target-rad);after[:,0]=x*radius/rad;after[:,1]=100+(y-100)*radius/rad
    after[weight==0]=before[weight==0];after[boundary]=before[boundary]
    assert np.array_equal(after[:,2],before[:,2]) and np.array_equal(after[z<=.3],before[z<=.3]) and np.array_equal(after[(angle<=-73)|(angle>=-4)],before[(angle<=-73)|(angle>=-4)]) and np.array_equal(after[boundary],before[boundary])
    assert np.isfinite(after).all();m.vertices.foreach_set('co',after.ravel())
    for key in ['custom_normal','sharp_edge']:
        if m.attributes.get(key):m.attributes.remove(m.attributes[key])
    for f in m.polygons:f.use_smooth=True
    m.update();assert all(f.area>1e-10 for f in m.polygons)
    sections=runpy.run_path(str(ROOT/'scripts/game/author_full_pier_cliff.py'))['depth_sections'](m)
    for obj in list(bpy.data.objects):
        if obj not in [previous,candidate]:bpy.data.objects.remove(obj,do_unlink=True)
    out.mkdir();np.savez_compressed(out/'shape-comparison.npz',before=before,after=after,boundary=boundary,weights=weight,stations=stations,fits=fits)
    result=dict(result='SOURCE_CANDIDATE',candidate_object=candidate.name,previous_object=previous.name,triangles=len(m.polygons),vertices=len(m.vertices),uv_channels=len(m.uv_layers),material_sections=sections,boundary_vertices=len(boundary),changed_vertices=int(np.count_nonzero(weight)),max_displacement_m=float(np.linalg.norm(after-before,axis=1).max()),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),scan_missing_filled=missing,scope='Reduce coarse repeated eastern01 relief with filtered scan patches and a fitted coherent wall. All heights, shared boundaries and submerged triangles at/below0.3m remain fixed. Current full02B is untouched. Native review and both exact collision-role replacements required.')
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');bpy.ops.wm.save_as_mainfile(filepath=str(out/'CliffMass.blend'));return result
