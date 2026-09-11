"""Blender MCP: reshape the seaward terminal in its own Y(x,z) chart."""
from pathlib import Path
import bpy,bmesh,numpy as np,math,json,hashlib,heapq,runpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/cliff-mass-v24/CliffMass.blend'

def smooth(t):
    t=float(np.clip(t,0,1));return t*t*(3-2*t)

def main(revision=25):
    assert revision in [25,26,28]
    right=revision==28;source=ROOT/'artifacts/environment/cliff-mass-v23/CliffMass.blend' if right else SOURCE
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    boundary_y=-235 if right else -245;wall_name='SM_CliffMass_Cave_R' if right else 'SM_CliffMass_Cave_L'
    out=ROOT/f'artifacts/environment/cliff-mass-v{revision}';assert not out.exists()
    wall=bpy.data.objects[wall_name];profiles=[]
    curved=revision in [26,28];centre=np.array([120.,-220.] if right else [-120.,-260.])
    for x in (np.arange(-180,-65,.5) if right else np.arange(-115,0,.5) if curved else np.arange(-116,-28,.5)):
        rows=[]
        for z in np.arange(-15,15,.25):
            if curved:
                angle=math.radians(x);direction=Vector((math.cos(angle),math.sin(angle),0))
                hit,p,n,f=wall.ray_cast(Vector((centre[0],centre[1],float(z))),direction,distance=180)
                if hit and p.y<boundary_y:rows.append((z,float(np.linalg.norm(np.array(p[:2])-centre))))
            else:
                hit,p,n,f=wall.ray_cast(Vector((float(x),-500,float(z))),Vector((0,1,0)),distance=205)
                if hit:rows.append((z,p.y))
        fit_rows=np.array([r for r in rows if r[0]>=-1])
        if len(fit_rows)>=12:
            rows=np.array(rows);profiles.append((float(x),rows[:,0],rows[:,1],np.polyfit(fit_rows[:,0],fit_rows[:,1],1)))
    stations=np.array([p[0] for p in profiles]);assert len(profiles)>70
    xs,zs,field,missing=runpy.run_path(str(ROOT/'scripts/game/author_eastern_field.py'))['measured_relief']()
    def relief(x,z):
        u=(x*.7/1.15+(61.7 if right else 32.4)-xs[0])/(xs[-1]-xs[0]);u=u%2;u=u if u<=1 else 2-u
        v=(z/.85-zs[0])/(zs[-1]-zs[0]);v=v%2;v=v if v<=1 else 2-v
        ix=u*(len(xs)-1);iz=v*(len(zs)-1);i=min(int(ix),len(xs)-2);j=min(int(iz),len(zs)-2);a=ix-i;b=iz-j
        return float((1-a)*((1-b)*field[i,j]+b*field[i,j+1])+a*((1-b)*field[i+1,j]+b*field[i+1,j+1]))*.55/.7
    wall.name=wall_name+'_Previous';o=wall.copy();o.data=wall.data.copy();o.name=wall_name;bpy.context.scene.collection.objects.link(o);m=o.data
    bm=bmesh.new();bm.from_mesh(m)
    for _ in range(3):
        edges=[e for e in bm.edges if e.calc_length()>.5 and all(v.co.y<(boundary_y if curved else -290) and -15<v.co.z<15 for v in e.verts)]
        bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
    bmesh.ops.poke(bm,faces=[f for f in bm.faces if len(f.verts)>3],center_mode='MEAN_WEIGHTED')
    assert all(e.is_manifold or e.is_boundary for e in bm.edges)
    bm.verts.ensure_lookup_table();bm.verts.index_update();boundary={v.index for e in bm.edges if e.is_boundary for v in e.verts}
    distance=np.full(len(bm.verts),np.inf);adj=[[] for v in bm.verts];queue=[]
    for e in bm.edges:
        a,b=[v.index for v in e.verts];d=e.calc_length();adj[a].append((b,d));adj[b].append((a,d))
    for i in boundary:distance[i]=0;heapq.heappush(queue,(0,i))
    while queue:
        d,i=heapq.heappop(queue)
        if d!=distance[i]:continue
        for j,length in adj[i]:
            if d+length<distance[j]:distance[j]=d+length;heapq.heappush(queue,(d+length,j))
    bm.normal_update();bm.to_mesh(m);bm.free();m.update();before=np.array([v.co[:] for v in m.vertices]);after=before.copy();weights=[]
    for i,(x,y,z) in enumerate(before):
        original_xy=np.array([x,y]);radius=float(np.linalg.norm(original_xy-centre))
        if curved:x=math.degrees(math.atan2(y-centre[1],x-centre[0]))
        weight=smooth(((boundary_y if curved else -295)-y)/(30 if curved else 20))*smooth((z+15)/10)*smooth(distance[i]/3.5)*smooth((x-stations[0])/7)*smooth((stations[-1]-x)/7)
        if not weight:weights.append(0);continue
        j=min(max(int(np.searchsorted(stations,x))-1,0),len(profiles)-2);a,b=profiles[j:j+2]
        if b[0]-a[0]>.51:weights.append(0);continue
        low=max(a[1][0],b[1][0]);high=min(a[1][-1],b[1][-1]);weight*=smooth((z-low)/1.5)*smooth((high-z)/1.5)
        for p in [a,b]:
            k=int(np.searchsorted(p[1],z))
            if 0<k<len(p[1]) and p[1][k]-p[1][k-1]>.251:weight=0
        t=float(np.clip((x-a[0])/(b[0]-a[0]),0,1));surface=(1-t)*np.interp(z,a[1],a[2])+t*np.interp(z,b[1],b[2]);fit=(1-t)*np.polyval(a[3],z)+t*np.polyval(b[3],z)
        # Move the shallow whole rock volume by the front-surface correction.
        # This retains separation of overlapping front/underside vertices,
        # unlike collapsing every vertex onto one fitted sheet.
        if curved:
            weight*=1-smooth((abs(radius-surface)-18)/15)
            target=fit+.10*(radius-fit)+relief(math.radians(x)*100,z)
            delta=16*math.tanh((target-radius)/16)*weight
            after[i,:2]+=(original_xy-centre)/max(radius,.001)*delta
        else:
            weight*=1-smooth((y-surface-12)/15)
            delta=10*math.tanh(.9*(fit-surface)/10)+relief(x,z)
            after[i,1]+=weight*delta
        weights.append(weight)
    assert np.array_equal(before[:,2],after[:,2]) and np.array_equal(before[sorted(boundary)],after[sorted(boundary)])
    protected_y=boundary_y if curved else -295
    assert np.array_equal(before[before[:,1]>=protected_y],after[before[:,1]>=protected_y])
    displacement=np.linalg.norm(after-before,axis=1);assert np.isfinite(after).all() and displacement.max()<(17 if curved else 14)
    m.vertices.foreach_set('co',after.ravel())
    for name in ['custom_normal','sharp_edge']:
        a=m.attributes.get(name)
        if a:m.attributes.remove(a)
    for face in m.polygons:face.use_smooth=True
    m.update();out.mkdir();np.savez_compressed(out/'shape-comparison.npz',before=before,after=after,boundary=np.array(sorted(boundary)),weights=np.array(weights))
    for im in bpy.data.images:
        if im.filepath:im.filepath=bpy.path.abspath(im.filepath)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'CliffMass.blend'))
    result=dict(result='SOURCE_CANDIDATE',original_object=wall.name,candidate_object=o.name,triangles=len(m.polygons),vertices=len(m.vertices),boundary_vertices=len(boundary),boundary_positions_preserved=True,all_heights_preserved=True,all_x_preserved=True,protected_front_y_min=-295,source=str(source.relative_to(ROOT)),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),new_nonmanifold_edges=0,changed_vertices=int(np.count_nonzero(weights)),max_displacement_m=float(displacement.max()),station_count=len(profiles),scan_missing_filled=missing,scope='Seaward terminal Y(x,z) chart; preserve accepted front at y>=-295, X/Z and boundaries. Correct the shallow terminal volume together; actual clay and native review required.')
    if curved:result.update(all_x_preserved=False,protected_front_y_min=boundary_y,chart_centre=centre.tolist(),scope='Curved radial terminal chart: reshape the entire wrapping end by height with 10% original radius residual and measured erosion. All Z and boundaries fixed; accepted inner face y>=-245 preserved. Clay/native review required.')
    if right:result['scope']='Right terminal curved radial chart around (120,-220), measured erosion phase61.7, fixed Z and boundary positions. Accepted inner face y>=-235 preserved; native review required.'
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');return result
