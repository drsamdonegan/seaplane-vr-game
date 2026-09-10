"""Blender MCP: connected entrance limestone in a longitudinal height chart."""
from pathlib import Path
import bpy,bmesh,numpy as np,math,json,hashlib,heapq,runpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/cliff-structure-v8/CliffStructure.blend'
SCAN=ROOT/'artifacts/environment/coastal-cliff-02-source/coastal_cliff_02_4k.blend'

def smooth(x):
    x=float(np.clip(x,0,1));return x*x*(3-2*x)

def main(revision=19):
    assert revision in [19,20,21,22,23,24]
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
    side='R' if revision in [19,21,22,23] else 'L';sign=1 if side=='R' else -1
    submerged=revision in [21,22,23,24]
    ymin,ymax=(-318,-36) if side=='R' else (-359,-34)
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
        return float(value)*.55
    profiles=[]
    for y in np.arange(ymin-1,ymax+1.01,1):
        rows=[]
        for z in np.arange(-20 if submerged else -1,36,.5):
            hit,point,normal,face=wall.ray_cast(Vector((0,float(y),float(z))),Vector((sign,0,0)),distance=250)
            if hit:rows.append((z,point.x*sign))
        if len(rows)>=6:
            rows=np.array(rows);fit_rows=rows[rows[:,0]>=-1] if revision in [22,23,24] else rows
            if len(fit_rows)<6:continue
            fit=np.polyfit(fit_rows[:,0],fit_rows[:,1],1)
            profiles.append((float(y),rows[:,0],rows[:,1],fit))
    ys=np.array([row[0] for row in profiles]);assert len(profiles)>150
    o=wall.copy();o.data=wall.data.copy();o.name='SM_CliffMass_Cave_'+side;bpy.context.scene.collection.objects.link(o);m=o.data
    bm=bmesh.new();bm.from_mesh(m)
    for _ in range(3):
        edges=[e for e in bm.edges if e.calc_length()>.6 and all(ymin<v.co.y<ymax and (-15 if submerged else -1)<v.co.z<36 for v in e.verts)]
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
    for i,(x,y,z) in enumerate(before):
        weight=smooth((y-ymin)/10)*smooth((ymax-y)/8)*smooth((z+(15 if submerged else 1))/(10 if submerged else 4))*smooth(distances[i]/3.5)
        # The terminal buttress wraps around the longitudinal chart and has
        # several surfaces at one (y,z). Preserve it and blend into the
        # supported entrance face; reshaping that end requires its own chart.
        if revision in [23,24]:weight*=smooth((y-(ymin+33))/35)
        if not weight:weights.append(0);continue
        j=min(max(int(np.searchsorted(ys,y))-1,0),len(profiles)-2);a,b=profiles[j:j+2]
        low=max(a[1][0],b[1][0]);high=min(a[1][-1],b[1][-1]);weight*=smooth((z-low)/1.5)*smooth((high-z)/2)
        for profile in [a,b]:
            k=int(np.searchsorted(profile[1],z))
            if 0<k<len(profile[1]) and profile[1][k]-profile[1][k-1]>.51:weight=0
        t=float(np.clip((y-a[0])/(b[0]-a[0]),0,1));original=(1-t)*np.interp(z,a[1],a[2])+t*np.interp(z,b[1],b[2])
        weight*=1-smooth((abs(x*sign-original)-(5 if revision==21 else 1))/(6 if revision==21 else 3))
        fit=(1-t)*np.polyval(a[3],z)+t*np.polyval(b[3],z)
        broad=np.interp(y,np.linspace(ymin,ymax,9),[0,-.8,.3,-1.2,.6,-.4,-1,.5,0])
        # Fit can cross the far-end buttress where a ray encounters another
        # part of the curved wall. Limit broad reshaping smoothly, preserving
        # that mass instead of dragging it twenty metres toward the chart.
        base=x*sign+6*math.tanh(.95*(fit-x*sign)/6)
        target=base+broad+relief((y-ymin)*.7+(19.4 if side=='R' else 45.1),z)/.7
        after[i,0]+=sign*(target-x*sign)*weight;weights.append(weight)
    assert np.array_equal(before[:,1:],after[:,1:]) and np.array_equal(before[sorted(boundary)],after[sorted(boundary)])
    displacement=np.linalg.norm(after-before,axis=1)
    assert np.isfinite(after).all() and displacement.max()<12, dict(maximum=float(displacement.max()),quantiles=np.quantile(displacement,[.5,.9,.99,.999]).tolist(),before=before[int(displacement.argmax())].tolist(),after=after[int(displacement.argmax())].tolist())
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
    result=dict(result='SOURCE_CANDIDATE',original_object=wall.name,candidate_object=o.name,triangles=len(m.polygons),vertices=len(m.vertices),boundary_vertices=len(boundary),boundary_positions_preserved=True,all_heights_preserved=True,longitudinal_positions_preserved=True,new_nonmanifold_edges=0,base_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),scan_sha256=hashlib.sha256(SCAN.read_bytes()).hexdigest(),changed_vertices=int(np.count_nonzero(weights)),max_displacement_m=float(np.linalg.norm(after-before,axis=1).max()),longitudinal_range=[ymin,ymax],erosion_scale=dict(horizontal=1.15,vertical=.85,depth_multiplier=.55),scan_missing_filled=missing,scope='Complete curved entrance in an X(y,z) chart: original broad profile fitted by height per longitudinal station, irregular measured limestone relief, fixed Y/Z and all boundaries. Ray-supported front neighbourhood only; native review required.')
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');return result
