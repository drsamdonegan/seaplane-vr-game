"""Blender MCP: integrate scan-scale bedding into a complete cliff replacement."""
from pathlib import Path
import bpy,bmesh,numpy as np,math,json,hashlib,runpy,heapq
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/cliff-mass-v2/CliffMass.blend'
SCAN=ROOT/'artifacts/environment/coastal-cliff-02-source/coastal_cliff_02_4k.blend'
OUT=ROOT/'artifacts/environment/cliff-mass-v11'

def smooth(t):
    t=float(np.clip(t,0,1));return t*t*(3-2*t)

def main(revision=11):
    global SOURCE,OUT
    assert revision in [11,12,13,14,15]
    if revision>=12:SOURCE=ROOT/'artifacts/environment/cliff-structure-v8/CliffStructure.blend'
    OUT=ROOT/('artifacts/environment/cliff-mass-v'+str(revision))
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
    assert not OUT.exists()
    with bpy.data.libraries.load(str(SCAN),link=False) as (src,dst):dst.objects=['coastal_cliff_02_LOD3']
    for o in dst.objects:bpy.context.scene.collection.objects.link(o)
    xs,zs,field,missing=runpy.run_path(str(ROOT/'scripts/game/author_eastern_field.py'))['measured_relief']()
    def sample(u,z):
        # Blend differently offset scan strips at their ends; retain physical bed heights.
        period=(zs[-1]-zs[0])*(.85 if revision>=13 else 1.6);band=math.floor(z/period);fraction=z/period-band
        def strip(k,f):
            x=(u/(1.15 if revision>=13 else 1.8)+11.73*k-xs[0])/(xs[-1]-xs[0]);x=x%2;x=x if x<=1 else 2-x
            iy=float(np.clip(f,0,1))*(len(zs)-1);ix=x*(len(xs)-1)
            i=min(int(ix),len(xs)-2);j=min(int(iy),len(zs)-2);a=ix-i;b=iy-j
            return (1-a)*((1-b)*field[i,j]+b*field[i,j+1])+a*((1-b)*field[i+1,j]+b*field[i+1,j+1])
        v=strip(band,fraction)
        if fraction>.82:
            t=smooth((fraction-.82)/.18);v=v*(1-t)+strip(band+1,0)*t
        return float(v)*(.55 if revision>=13 else 1)
    amin,amax=(-169,-116) if revision==15 else ((-69,-7) if revision==13 else (-64,-11))
    original_name='SM_NAV_InteriorCliff_04' if revision==15 else 'SM_NAV_InteriorCliff_01'
    candidate_name='SM_CliffMass_04' if revision==15 else 'SM_CliffMass_01'
    if revision>=12:
        wall=bpy.data.objects[original_name];o=wall.copy();o.data=wall.data.copy();o.name=candidate_name;bpy.context.scene.collection.objects.link(o)
        angles=[];fits=[]
        for a in np.arange(amin-2,amax+.01,.5):
            d=Vector((math.cos(math.radians(a)),math.sin(math.radians(a)),0));rows=[]
            for z in np.arange(3,38,1):
                hit,p,n,f=wall.ray_cast(Vector((0,100,float(z))),d,distance=350)
                if hit:rows.append((z,math.hypot(p.x,p.y-100)))
            if len(rows)>2:
                angles.append(a);fits.append(np.polyfit(np.array(rows)[:,0],np.array(rows)[:,1],1))
        assert min(angles)<=amin+5 and max(angles)>=amax-5,('Measured support across full-weight face',min(angles),max(angles),amin,amax)
        angles=np.array(angles);fits=np.array(fits)
    else:o=bpy.data.objects['SM_CliffMass_01']
    m=o.data
    bm=bmesh.new();bm.from_mesh(m)
    for _ in range(3 if revision>=12 else 2):
        edges=[e for e in bm.edges if e.calc_length()>(.6 if revision>=12 else .45) and all(amin<math.degrees(math.atan2(v.co.y-100,v.co.x))<amax and -1<v.co.z<39 for v in e.verts)]
        bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
    if revision>=12:
        bmesh.ops.poke(bm,faces=[f for f in bm.faces if len(f.verts)>3],center_mode='MEAN_WEIGHTED')
        assert all(e.is_manifold or e.is_boundary for e in bm.edges)
    else:bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.verts.ensure_lookup_table();bm.verts.index_update()
    boundary={v.index for e in bm.edges if e.is_boundary for v in e.verts}
    distance=np.full(len(bm.verts),np.inf);queue=[];adj=[[] for _ in bm.verts]
    for e in bm.edges:
        a,b=[v.index for v in e.verts];length=e.calc_length();adj[a].append((b,length));adj[b].append((a,length))
    for i in boundary:distance[i]=0;heapq.heappush(queue,(0,i))
    while queue:
        d,i=heapq.heappop(queue)
        if d!=distance[i]:continue
        for j,length in adj[i]:
            if d+length<distance[j]:distance[j]=d+length;heapq.heappush(queue,(d+length,j))
    bm.to_mesh(m);bm.free()
    before=np.array([v.co[:] for v in m.vertices]);after=before.copy();weights=[]
    for i,(x,y,z) in enumerate(before):
        angle=math.degrees(math.atan2(y-100,x));r=math.hypot(x,y-100)
        weight=smooth((angle-amin)/5)*smooth((amax-angle)/5)*smooth((z+1)/4)*smooth((35-z)/4)
        if revision>=12:weight*=smooth(distance[i]/3.5)
        weights.append(weight)
        if not weight:continue
        arc=math.radians(angle-amin)*100+27.4 if revision==15 else math.radians(angle+64)*100
        shift=sample(arc,z)*weight/.7
        if revision>=12:
            fitted=np.interp(angle,angles,fits[:,0])*z+np.interp(angle,angles,fits[:,1])
            broad=np.interp(angle,[-171,-161,-155,-148,-139,-132,-126,-120,-114],[0,-1.2,.4,-1.8,-.7,1.1,-1.4,.6,0]) if revision==15 else np.interp(angle,[-66,-59,-53,-47,-39,-34,-27,-20,-9],[0,-.6,-2.4,.8,-1.7,-2.9,1.2,-1.5,0])
            shift+=(fitted+.025*(r-fitted)+broad-r)*weight
        after[i,0]+=shift*x/r;after[i,1]+=shift*(y-100)/r
    m.vertices.foreach_set('co',after.ravel())
    for name in ['custom_normal','sharp_edge']:
        attr=m.attributes.get(name)
        if attr:m.attributes.remove(attr)
    for f in m.polygons:f.use_smooth=True
    m.update();assert np.isfinite(after).all()
    assert np.array_equal(before[np.array(weights)==0],after[np.array(weights)==0])
    if revision>=12:assert np.array_equal(before[sorted(boundary)],after[sorted(boundary)])
    assert np.array_equal(before[:,2],after[:,2]),'Preserve every height'
    if revision==15:assert np.linalg.norm(after-before,axis=1).max()<15,'Bounded removal of existing terraces'
    OUT.mkdir()
    for image in bpy.data.images:
        if image.filepath:image.filepath=bpy.path.abspath(image.filepath)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffMass.blend'))
    result=dict(result='SOURCE_CANDIDATE',triangles=len(m.polygons),vertices=len(m.vertices),base_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),scan_sha256=hashlib.sha256(SCAN.read_bytes()).hexdigest(),max_detail_displacement_m=float(np.linalg.norm(after-before,axis=1).max()),scan_missing_filled=missing,boundary_vertices=len(boundary),boundary_positions_preserved=revision>=12,new_nonmanifold_edges=0 if revision>=12 else None,erosion_scale=dict(horizontal=1.15 if revision>=13 else 1.8,vertical=.85 if revision>=13 else 1.6,depth_multiplier=.55 if revision>=13 else 1),angle_range=[amin,amax],scope='Full cliff with metre-scale scanned erosion. Revision12+ starts from the original manifold source and preserves every subdivided boundary point. Source review required; no native acceptance.')
    result.update(original_object=original_name,candidate_object=candidate_name,all_heights_preserved=True)
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');return result
