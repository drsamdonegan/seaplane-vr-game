"""Blender MCP: reshape the seaward terminal in its own Y(x,z) chart."""
from pathlib import Path
import bpy,bmesh,numpy as np,math,json,hashlib,heapq,runpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/cliff-mass-v24/CliffMass.blend'

def smooth(t):
    t=float(np.clip(t,0,1));return t*t*(3-2*t)

def preserve_right_waterline(revision=30):
    """Retain solid source23 footing below 2m; fade into source28 above 8m."""
    assert revision==30
    source=ROOT/'artifacts/environment/cliff-mass-v29/CliffMass.blend'
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    out=ROOT/f'artifacts/environment/cliff-mass-v{revision}';assert not out.exists()
    prior=bpy.data.objects['SM_CliffMass_Cave_R'];m=prior.data
    comparison=ROOT/'artifacts/environment/cliff-mass-v28/shape-comparison.npz'
    data=np.load(comparison);original=data['before'];sculpt=data['after']
    current=np.array([v.co[:] for v in m.vertices])
    assert np.array_equal(current.astype(np.float32),sculpt.astype(np.float32))
    t=np.clip((original[:,2]-2)/6,0,1);weight=t*t*(3-2*t)
    after=original+(sculpt-original)*weight[:,None]
    boundary=data['boundary'];low=original[:,2]<=2;upper=original[:,2]>=8;inner=original[:,1]>=-235
    assert np.array_equal(after[low],original[low]) and np.array_equal(after[upper],sculpt[upper])
    assert np.array_equal(after[:,2],original[:,2]) and np.array_equal(after[boundary],original[boundary])
    assert np.array_equal(after[inner],original[inner])
    prior.name='SM_CliffMass_Cave_R_Previous';o=prior.copy();o.data=m.copy();o.name='SM_CliffMass_Cave_R';bpy.context.scene.collection.objects.link(o);m=o.data
    m.vertices.foreach_set('co',after.ravel())
    for name in ['custom_normal','sharp_edge']:
        attr=m.attributes.get(name)
        if attr:m.attributes.remove(attr)
    for f in m.polygons:f.use_smooth=True
    m.update();bm=bmesh.new();bm.from_mesh(m)
    assert all(e.is_manifold or e.is_boundary for e in bm.edges)
    assert all(f.calc_area()>1e-10 for f in bm.faces)
    bm.free()
    out.mkdir();np.savez_compressed(out/'shape-comparison.npz',before=current,after=after,original=original,boundary=boundary,weights=weight)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'CliffMass.blend'))
    result=dict(result='SOURCE_CANDIDATE',original_object=prior.name,candidate_object=o.name,triangles=len(m.polygons),vertices=len(m.vertices),uv_channels=len(m.uv_layers),boundary_vertices=len(boundary),low_original_vertices=int(low.sum()),upper_sculpt_vertices=int(upper.sum()),inner_preserved_vertices=int(inner.sum()),all_heights_preserved=True,boundary_positions_preserved=True,source=str(source.relative_to(ROOT)),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),comparison_sha256=hashlib.sha256(comparison.read_bytes()).hexdigest(),scope='Preserve original right rock mass through 2m above water; smooth transition to corrected terminal at8m. Geometry and UV topology unchanged; boundary normals and actual Unreal contact review still required.')
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');return result

def lower_right_projection(revision=32):
    """Lower the ray-identified thin apron locally, retaining source29's wall."""
    assert revision in [32,34]
    source=ROOT/'artifacts/environment/cliff-mass-v29/CliffMass.blend'
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    out=ROOT/f'artifacts/environment/cliff-mass-v{revision}';assert not out.exists()
    prior=bpy.data.objects['SM_CliffMass_Cave_R'];before=np.array([v.co[:] for v in prior.data.vertices]);after=before.copy()
    distance=np.sqrt(((before[:,0]-44)/17)**2+((before[:,1]+302)/17)**2)
    t=np.clip(distance,0,1);radial=1-t*t*(3-2*t)
    t=np.clip((np.abs(before[:,2]-1)-3)/4,0,1);height=1-t*t*(3-2*t)
    if revision==34:
        # A4m displacement requires a wider lower transition to keep the
        # vertical mapping monotonic; source32's4m fade allowed a negative
        # vertical derivative and rotated293 face normals beyond90degrees.
        low=np.clip((before[:,2]+12)/10,0,1);high=np.clip((before[:,2]-4)/4,0,1)
        height=low*low*(3-2*low)*(1-high*high*(3-2*high))
    weight=radial*height;after[:,2]-=4*weight
    bm=bmesh.new();bm.from_mesh(prior.data);bm.verts.ensure_lookup_table();bm.verts.index_update()
    boundary=np.array(sorted({v.index for e in bm.edges if e.is_boundary for v in e.verts}));bm.free()
    assert np.array_equal(after[boundary],before[boundary]),'Local correction must not reach any adjoining boundary'
    assert np.array_equal(after[:,:2],before[:,:2]) and np.array_equal(after[weight==0],before[weight==0])
    assert np.isfinite(after).all()
    prior.name='SM_CliffMass_Cave_R_Previous';o=prior.copy();o.data=prior.data.copy();o.name='SM_CliffMass_Cave_R';bpy.context.scene.collection.objects.link(o);m=o.data
    m.vertices.foreach_set('co',after.ravel())
    for name in ['custom_normal','sharp_edge']:
        attr=m.attributes.get(name)
        if attr:m.attributes.remove(attr)
    for f in m.polygons:f.use_smooth=True
    m.update();bm=bmesh.new();bm.from_mesh(m)
    assert all(e.is_manifold or e.is_boundary for e in bm.edges) and all(f.calc_area()>1e-10 for f in bm.faces)
    bm.free()
    faces=np.array([f.vertices[:] for f in m.polygons]);a=before[faces];b=after[faces]
    before_normal=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);after_normal=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0])
    reversed_faces=int(np.count_nonzero(np.einsum('ij,ij->i',before_normal,after_normal)<0))
    orientation_disagreements=None
    if revision==34:
        centre=a.mean(axis=1);dx=centre[:,0]-44;dy=centre[:,1]+302;r=np.sqrt(dx*dx+dy*dy)/17
        rr=np.clip(r,0,1);rad=1-rr*rr*(3-2*rr)
        lo=np.clip((centre[:,2]+12)/10,0,1);hi=np.clip((centre[:,2]-4)/4,0,1)
        l=lo*lo*(3-2*lo);h=1-hi*hi*(3-2*hi);height=l*h
        gz=1-4*rad*(6*lo*(1-lo)/10*h-l*6*hi*(1-hi)/4)
        gx=24*height*(1-rr)*dx/(17*17);gy=24*height*(1-rr)*dy/(17*17)
        assert gz.min()>=.4-1e-12,'Monotonic vertical deformation'
        # Compare against the analytically transformed normal, not the old
        # direction: a valid shear can turn an oblique face beyond90degrees.
        expected=np.column_stack((gz*before_normal[:,0]-gx*before_normal[:,2],gz*before_normal[:,1]-gy*before_normal[:,2],before_normal[:,2]))
        # One pre-existing needle triangle crosses the curved deformation
        # between its three samples. Correct only its sampled Z coordinates
        # by centimetres, then recheck every shared neighbouring triangle.
        sample_repairs=[]
        for attempt in range(6):
            dots=np.einsum('ij,ij->i',expected,after_normal);failed=np.flatnonzero(dots<=0)
            if not len(failed):break
            for fi in failed:
                options=[];target=.5*float(expected[fi]@expected[fi])
                for corner,vi in enumerate(faces[fi]):
                    if vi in boundary or weight[vi]==0:continue
                    trial=b[fi].copy();trial[corner,2]+=.001
                    slope=(np.cross(trial[1]-trial[0],trial[2]-trial[0])@expected[fi]-dots[fi])/.001
                    if abs(slope)>1e-12:options.append(((target-dots[fi])/slope,int(vi)))
                assert options,'Repairable local triangle sample'
                delta,vi=min(options,key=lambda x:abs(x[0]));assert abs(delta)<.05,'Bounded centimetre sample correction'
                after[vi,2]+=delta;sample_repairs.append(dict(vertex=vi,delta_z_m=float(delta)))
            b=after[faces];after_normal=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0])
        orientation_disagreements=int(np.count_nonzero(np.einsum('ij,ij->i',expected,after_normal)<=0))
        if orientation_disagreements:
            failed=np.flatnonzero(np.einsum('ij,ij->i',expected,after_normal)<=0)
            diagnostic=dict(faces=failed.tolist(),before=a[failed].tolist(),after=b[failed].tolist(),expected_normals=expected[failed].tolist(),actual_normals=after_normal[failed].tolist())
            (ROOT/'.runtime_logs/right34-orientation-diagnosis.json').write_text(json.dumps(diagnostic,indent=2)+'\n')
        assert orientation_disagreements==0,'Triangle orientation disagrees with invertible deformation'
        m.vertices.foreach_set('co',after.ravel());m.update()
        assert np.array_equal(after[boundary],before[boundary]) and np.array_equal(after[:,:2],before[:,:2])
    out.mkdir();np.savez_compressed(out/'shape-comparison.npz',before=before,after=after,boundary=boundary,weights=weight)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'CliffMass.blend'))
    result=dict(result='SOURCE_CANDIDATE',original_object=prior.name,candidate_object=o.name,triangles=len(m.polygons),vertices=len(m.vertices),uv_channels=len(m.uv_layers),boundary_vertices=len(boundary),boundary_positions_preserved=True,xy_preserved=True,changed_vertices=int(np.count_nonzero(weight)),maximum_lowering_m=float((before[:,2]-after[:,2]).max()),source=str(source.relative_to(ROOT)),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),diagnosis='gates/cliff-continuous/right29-waterline-picks.json',scope='Lower only the identified thin waterline apron in a17m horizontal radius around(44,-302), with4m maximum lowering and a vertical fade outside-2..4m to zero at-6/8m. Preserve all boundary vertices and all X/Y coordinates. Native waterline and collision review required.')
    result['reversed_faces']=reversed_faces
    result['reversed_faces_metric']='Count of face normals rotated beyond90degrees from their prior direction; not by itself an inversion test.'
    result['orientation_disagreements']=orientation_disagreements
    if revision==34:result['sample_repairs']=sample_repairs
    if revision==34:result['scope']='Lower identified thin apron locally, same17m radius and4m maximum, with a10m lower transition from-12m to-2m and4m upper transition4..8m. Analytic vertical derivative>=0.4 and every triangle agrees with the transformed normal. All boundary vertices and X/Y fixed. Native contact/collision review required.'
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');return result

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
