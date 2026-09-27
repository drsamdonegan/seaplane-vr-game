"""Blender MCP: rebuild an eroded limestone wall on a regular coastal chart.

The old horizontal folds are sampled only for the shoreline and rim. Interior
vertices are new topology, not radial displacements of folded source triangles.
"""
from pathlib import Path
import bpy,numpy as np,math,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;R=H.parents[3];OLD=H.with_name('home-geology-v001')
SOURCE=R/'artifacts/environment/outer-cliff-lighting-v1/nav/OuterCliffLighting.blend'
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def main():
    assert not bpy.data.is_dirty
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()=='69aafae7e436cc17c00bc7471976fba7d98e1fa28934b5e1ee9fcc2f6d9ab5e5'
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False)
    names=json.loads((OLD/'source-candidate.json').read_text())['original_sectors'];verts=[];faces=[];offset=0
    for name in names:
        o=bpy.data.objects[name];v=np.array([o.matrix_world@p.co for p in o.data.vertices]);v[:,:2]*=.525
        verts.extend(v.tolist());faces.extend([[i+offset for i in p.vertices] for p in o.data.polygons]);offset+=len(v)
    tree=BVHTree.FromPolygons(verts,faces,all_triangles=True);before=np.array(verts);centre=np.array([0,105])
    oldangle=np.arctan2(before[:,1]-105,before[:,0]);angles=np.linspace(float(oldangle.min())+.001,float(oldangle.max())-.001,1351);profiles=[]
    def hit(a,z):
        d=Vector((math.cos(a),math.sin(a),0));p,n,f,dist=tree.ray_cast(Vector((d.x*600,105+d.y*600,float(z))),-d,600)
        return None if p is None else (600-dist,p[:])
    # Bracket the actual visible upper edge rather than carrying over old ledges.
    for a in angles:
        samples=[(z,hit(a,z)) for z in np.arange(-.05,32.05,.4)];good=[(z,p) for z,p in samples if p is not None]
        if not good:profiles.append(None);continue
        bottom=good[0];top=good[-1];lo=top[0];hi=min(32.2,lo+.41)
        for _ in range(14):
            mid=(lo+hi)*.5
            if hit(a,mid) is None:hi=mid
            else:lo=mid
        top=hit(a,lo-.003);bottom=hit(a,bottom[0]+.005)
        assert top and bottom
        profiles.append(dict(angle=float(a),bottom=bottom[1],top=top[1],bottom_radius=bottom[0],top_radius=top[0]))
    good=[i for i,p in enumerate(profiles) if p is not None];assert len(good)==len(angles),len(good)
    # Mean shoreline arclength controls fracture scale independently of angle.
    xy=np.array([p['bottom'][:2] for p in profiles]);distances=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
    scan=np.load(OLD/'measured-relief.npz');xs,zs,field=scan['xs'],scan['zs'],scan['field']
    def erosion(s,z):
        u=(s*.78+.15*z-xs[0])/(xs[-1]-xs[0]);u=u%2;u=u if u<=1 else 2-u
        v=(z*.92-zs[0])/(zs[-1]-zs[0]);v=v%2;v=v if v<=1 else 2-v
        x=u*(len(xs)-1);y=v*(len(zs)-1);i=min(int(x),len(xs)-2);j=min(int(y),len(zs)-2);a=x-i;b=y-j
        return (1-a)*((1-b)*field[i,j]+b*field[i,j+1])+a*((1-b)*field[i+1,j]+b*field[i+1,j+1])
    beds=np.array([-.5,.7,2.1,3.35,5.05,6.25,8.35,9.8,11.65,13.4,14.6,16.7,18.0,20.15,21.45,23.6,25.0,26.35,28.15,29.7,31.8,34.])
    joints=[];q=0;i=0
    while q<distances[-1]+30:
        joints.append((q,.032*math.sin(i*2.71),.32+.25*(.5+.5*math.cos(i*1.37)),.6+.55*(.5+.5*math.sin(i*2.19))))
        q+=7.3+9.6*(.5+.5*math.sin(i*3.77+1.3));i+=1
    nv=141;vertices=[];offsets=[]
    for i,p in enumerate(profiles):
        a=p['angle'];s=distances[i];near=[j for j in joints if abs(j[0]-s)<12]
        for t in np.linspace(0,1,nv):
            z=(1-t)*p['bottom'][2]+t*p['top'][2];base=(1-t)*p['bottom_radius']+t*p['top_radius']
            warped=z+.25*math.sin(s/13.7)+.17*math.sin(s/29.3+1.4)
            layer=int(np.clip(np.searchsorted(beds,warped)-1,0,len(beds)-2));f=(warped-beds[layer])/(beds[layer+1]-beds[layer])
            # Unequal beds with broken edges, interrupted by leaning vertical joints.
            bed=.43*math.sin(layer*2.31+s/83)+.20*math.cos(layer*4.11+s/21)
            seam=-.36*math.exp(-(min(abs(f),abs(1-f))/.075)**2)
            fracture=max((depth*math.exp(-((s-q-lean*(z-14)-.14*math.sin(z/3+q))/width)**2) for q,lean,width,depth in near),default=0)
            macro=.7*math.sin(s/18.7)+.36*math.sin(s/7.4+1.8)
            detail=.48*math.tanh(erosion(s,z)*1.25)
            w=float(smooth(t/.08)*smooth((1-t)/.10)*smooth(i/18)*smooth((len(profiles)-1-i)/18))
            delta=w*(macro+bed+seam+detail-fracture)
            rad=base+delta;vertices.append((rad*math.cos(a),105+rad*math.sin(a),z));offsets.append(delta)
    tri=[]
    for i in range(len(profiles)-1):
        for j in range(nv-1):
            a=i*nv+j;b=a+nv;tri.extend([(a,b,a+1),(a+1,b,b+1)])
    v=np.array(vertices);f=np.array(tri);normal=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);middle=v[f].mean(1);outward=np.column_stack((middle[:,0],middle[:,1]-105,np.zeros(len(f))))
    assert (np.einsum('ij,ij->i',normal,outward)>0).all()
    areas=np.linalg.norm(normal,axis=1)*.5;assert areas.min()>1e-8
    mesh=bpy.data.meshes.new('HomeCoastRebuilt02');mesh.from_pydata(vertices,[],tri);mesh.update()
    for p in mesh.polygons:p.use_smooth=True
    uv=mesh.uv_layers.new(name='UV0WorldPlanar')
    for l in mesh.loops:
        i,j=divmod(l.vertex_index,nv);uv.data[l.index].uv=(distances[i]/8,v[l.vertex_index,2]/8)
    ob=bpy.data.objects.new('SM_HomeCoastRebuilt02',mesh);bpy.context.scene.collection.objects.link(ob)
    oldmesh=bpy.data.meshes.new('PreviousCoast');oldmesh.from_pydata(verts,[],faces);oldmesh.update();old=bpy.data.objects.new('Previous_HomeEast',oldmesh);bpy.context.scene.collection.objects.link(old)
    for p in oldmesh.polygons:p.use_smooth=True
    for o in list(bpy.data.objects):
        if o not in (ob,old):bpy.data.objects.remove(o,do_unlink=True)
    proof=dict(result='REBUILT_SOURCE_REQUIRES_VISUAL_AND_BOUNDARY_REVIEW',source=str(SOURCE),original_sectors=names,vertices=len(v),triangles=len(f),outward_triangles=len(f),minimum_triangle_area_m2=float(areas.min()),coast_length_m=float(distances[-1]),rim_height_range_m=[min(p['top'][2] for p in profiles),max(p['top'][2] for p in profiles)],interior_relief_range_m=[min(offsets),max(offsets)],native_changed=False,boundary_integration=False,collision_ready=False)
    np.savez_compressed(H/'rebuilt-geometry.npz',vertices=v,triangles=f,angles=angles,profiles=np.array([[p['bottom_radius'],p['bottom'][2],p['top_radius'],p['top'][2]] for p in profiles]),distances=distances)
    (H/'source-candidate.json').write_text(json.dumps(proof,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(H/'HomeCoastRebuilt.blend'),compress=True);return proof
def render():
    assert Path(bpy.data.filepath).resolve()==(H/'HomeCoastRebuilt.blend').resolve() and not bpy.data.is_dirty
    # Reuse identical neutral-clay comparison cameras from the previous study.
    import runpy
    m=runpy.run_path(str(OLD/'author.py'));f=m['render'];f.__globals__['H']=H
    bpy.data.objects['SM_HomeCoastRebuilt02'].name='SM_HomeEastGeology01'
    # The review helper reopens this pinned temporary source after rendering.
    bpy.ops.wm.save_as_mainfile(filepath=str(H/'HomeEastGeology.blend'),compress=True)
    return f()
