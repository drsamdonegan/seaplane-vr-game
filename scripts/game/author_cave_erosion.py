"""Blender MCP: weather the existing curved entrance without flattening cave openings."""
from pathlib import Path
import bpy,bmesh,numpy as np,math,json,hashlib,heapq,runpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/cliff-structure-v8/CliffStructure.blend'
SCAN=ROOT/'artifacts/environment/coastal-cliff-02-source/coastal_cliff_02_4k.blend'

def smooth(x):
    x=float(np.clip(x,0,1));return x*x*(3-2*x)

def main(revision=16):
    assert revision in [16,17,18]
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
    side='L' if revision==17 else 'R';amin,amax=(-83,-61) if side=='R' else (-120,-96)
    out=ROOT/f'artifacts/environment/cliff-mass-v{revision}';assert not out.exists()
    wall=bpy.data.objects['SM_NAV_Cave_'+side]
    with bpy.data.libraries.load(str(SCAN),link=False) as (src,dst):dst.objects=['coastal_cliff_02_LOD3']
    for obj in dst.objects:bpy.context.scene.collection.objects.link(obj)
    xs,zs,field,missing=runpy.run_path(str(ROOT/'scripts/game/author_eastern_field.py'))['measured_relief']()
    period=(zs[-1]-zs[0])*.85
    def relief(u,z):
        band=math.floor(z/period);fraction=z/period-band
        def strip(k,f):
            x=(u/1.15+11.73*k-xs[0])/(xs[-1]-xs[0]);x=x%2;x=x if x<=1 else 2-x
            iy=float(np.clip(f,0,1))*(len(zs)-1);ix=x*(len(xs)-1)
            i=min(int(ix),len(xs)-2);j=min(int(iy),len(zs)-2);a=ix-i;b=iy-j
            return (1-a)*((1-b)*field[i,j]+b*field[i,j+1])+a*((1-b)*field[i+1,j]+b*field[i+1,j+1])
        value=strip(band,fraction)
        if fraction>.82:
            t=smooth((fraction-.82)/.18);value=value*(1-t)+strip(band+1,0)*t
        return float(value)*.42
    profiles=[]
    offsets=np.arange(-8,9);kernel=np.exp(-.5*(offsets/3)**2);kernel/=kernel.sum()
    for angle in np.arange(amin-1,amax+1.01,.5):
        direction=Vector((math.cos(math.radians(angle)),math.sin(math.radians(angle)),0));rows=[]
        for height in np.arange(-1,35,.5):
            hit,point,normal,face=wall.ray_cast(Vector((0,100,float(height))),direction,distance=500)
            if hit:rows.append((height,math.hypot(point.x,point.y-100)))
        if len(rows)>=4:
            rows=np.array(rows);heights,radii=rows.T
            filtered=radii.copy()
            for indices in np.split(np.arange(len(radii)),np.flatnonzero(np.diff(heights)>.51)+1):
                filtered[indices]=np.convolve(np.pad(radii[indices],(8,8),mode='edge'),kernel,mode='valid')
            profiles.append((float(angle),heights,radii,filtered))
    angles=np.array([row[0] for row in profiles]);assert len(profiles)>25
    o=wall.copy();o.data=wall.data.copy();o.name='SM_CliffMass_Cave_'+side;bpy.context.scene.collection.objects.link(o);m=o.data
    bm=bmesh.new();bm.from_mesh(m)
    for _ in range(3):
        edges=[e for e in bm.edges if e.calc_length()>.6 and all(amin<math.degrees(math.atan2(v.co.y-100,v.co.x))<amax and -1<v.co.z<35 for v in e.verts)]
        bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
    bmesh.ops.poke(bm,faces=[f for f in bm.faces if len(f.verts)>3],center_mode='MEAN_WEIGHTED')
    assert all(e.is_manifold or e.is_boundary for e in bm.edges)
    bm.verts.ensure_lookup_table();bm.verts.index_update();boundary={v.index for e in bm.edges if e.is_boundary for v in e.verts}
    distances=np.full(len(bm.verts),np.inf);queue=[];adj=[[] for _ in bm.verts]
    for e in bm.edges:
        a,b=[v.index for v in e.verts];length=e.calc_length();adj[a].append((b,length));adj[b].append((a,length))
    for i in boundary:distances[i]=0;heapq.heappush(queue,(0,i))
    while queue:
        d,i=heapq.heappop(queue)
        if d!=distances[i]:continue
        for j,length in adj[i]:
            if d+length<distances[j]:distances[j]=d+length;heapq.heappush(queue,(d+length,j))
    bm.normal_update();bm.to_mesh(m);bm.free();m.update();before=np.array([v.co[:] for v in m.vertices]);after=before.copy();weights=[]
    normals=np.array([v.normal[:] for v in m.vertices])
    for i,(x,y,z) in enumerate(before):
        angle=math.degrees(math.atan2(y-100,x));radius=math.hypot(x,y-100)
        weight=smooth((angle-amin)/3)*smooth((amax-angle)/3)*smooth((z+1)/3)*smooth(distances[i]/3.5)
        if not weight:weights.append(0);continue
        j=min(max(int(np.searchsorted(angles,angle))-1,0),len(profiles)-2);a,b=profiles[j:j+2]
        # Keep the original exposed surface profile. Gaps, rear walls and cave returns are excluded.
        low=max(a[1][0],b[1][0]);high=min(a[1][-1],b[1][-1])
        weight*=smooth((z-low)/1.5)*smooth((high-z)/1.5)
        for profile in [a,b]:
            k=int(np.searchsorted(profile[1],z))
            if 0<k<len(profile[1]) and profile[1][k]-profile[1][k-1]>.51:weight=0
        t=float(np.clip((angle-a[0])/(b[0]-a[0]),0,1))
        original=(1-t)*np.interp(z,a[1],a[2])+t*np.interp(z,b[1],b[2])
        filtered=(1-t)*np.interp(z,a[1],a[3])+t*np.interp(z,b[1],b[3])
        weight*=1-smooth((abs(radius-original)-1)/3)
        weights.append(weight)
        detail=relief(math.radians(angle-amin)*170+(8.3 if side=='R' else 36.8),z)
        if revision==18:
            shift=float(np.clip(filtered-radius,-2.5,2.5))*weight
            world_normal=normals[i]/[.7,.7,1];world_normal/=max(np.linalg.norm(world_normal),1e-12)
            displacement=.85*math.tanh(detail/.85)*weight*smooth((high-z)/3)
            after[i]+=world_normal*displacement/[.7,.7,1]
        else:shift=(np.clip(filtered-radius,-4,4)+detail/.7)*weight
        after[i,0]+=shift*x/radius;after[i,1]+=shift*(y-100)/radius
    assert np.array_equal(before[sorted(boundary)],after[sorted(boundary)])
    if revision<18:assert np.array_equal(before[:,2],after[:,2])
    else:assert abs(before[:,2].max()-after[:,2].max())<1e-6 and np.abs(after[:,2]-before[:,2]).max()<.85
    assert np.isfinite(after).all() and np.linalg.norm(after-before,axis=1).max()<10
    m.vertices.foreach_set('co',after.ravel())
    for name in ['custom_normal','sharp_edge']:
        attr=m.attributes.get(name)
        if attr:m.attributes.remove(attr)
    for face in m.polygons:face.use_smooth=True
    m.update();out.mkdir()
    np.savez_compressed(out/'shape-comparison.npz',before=before,after=after,boundary=np.array(sorted(boundary)),weights=np.array(weights))
    for image in bpy.data.images:
        if image.filepath:image.filepath=bpy.path.abspath(image.filepath)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'CliffMass.blend'))
    result=dict(result='SOURCE_CANDIDATE',original_object=wall.name,candidate_object=o.name,triangles=len(m.polygons),vertices=len(m.vertices),boundary_vertices=len(boundary),boundary_positions_preserved=True,all_heights_preserved=revision<18,crest_height_preserved=True,max_vertical_displacement_m=float(np.abs(after[:,2]-before[:,2]).max()),new_nonmanifold_edges=0,base_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),scan_sha256=hashlib.sha256(SCAN.read_bytes()).hexdigest(),changed_vertices=int(np.count_nonzero(weights)),max_displacement_m=float(np.linalg.norm(after-before,axis=1).max()),angle_range=[amin,amax],erosion_scale=dict(horizontal=1.15,vertical=.85,depth_multiplier=.42),scan_missing_filled=missing,scope='Curved entrance with a locally filtered original radial profile; shaping is limited to ray-supported surface neighbourhoods. Cave boundaries and global crest retained. Revision18 uses surface-normal detail with sub-metre local height variation. Actual native visual/collision review required.')
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');return result
