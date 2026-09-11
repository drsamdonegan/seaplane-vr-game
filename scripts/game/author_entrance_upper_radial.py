"""Blender MCP: reshape the two upper entrance masses in radial surface charts."""
from pathlib import Path
import bpy,bmesh,numpy as np,math,json,hashlib,runpy
from mathutils import Vector
from mathutils.kdtree import KDTree
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/navigation/island-nav-900x30-runtime-v1/Island_Navigable_Runtime.blend'
OUT=ROOT/'artifacts/environment/continuation/cliff-mass-v40'

def smooth(t):
    t=float(np.clip(t,0,1));return t*t*(3-2*t)

def main(revision=40):
    global OUT
    assert revision in [40,42]
    OUT=ROOT/f'artifacts/environment/continuation/cliff-mass-v{revision}'
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty and not OUT.exists()
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()=='2aabed0fb74245bd38cca73bbb3821cd17098b7b9e6f2938d9d299b79124de56'
    wall=bpy.data.objects['SM_NAV_EntranceCliffs'];charts=[]
    for side,centre,angles,phase in [(1,(120,-220),np.arange(-179,-59.9,.5),61.7),(-1,(-120,-260),np.arange(-119,45.1,.5),32.4)]:
        rows=[]
        for angle in angles:
            theta=math.radians(angle);direction=Vector((math.cos(theta),math.sin(theta),0));samples=[]
            for z in np.arange(10,40,.25):
                start=Vector((centre[0],centre[1],float(z)))+direction*210
                hit,p,n,f=wall.ray_cast(start,-direction,distance=210)
                if hit and p.x*side>0:samples.append((z,math.hypot(p.x-centre[0],p.y-centre[1])))
            if len(samples)>10:
                a=np.array(samples);fit=np.polyfit(a[:,0],a[:,1],1);rows.append((float(angle),a,fit))
        assert len(rows)>35,(side,len(rows))
        charts.append(dict(side=side,centre=np.array(centre),phase=phase,rows=rows,angles=np.array([r[0] for r in rows])))
    scanfile=ROOT/'artifacts/environment/coastal-cliff-02-source/coastal_cliff_02_4k.blend'
    with bpy.data.libraries.load(str(scanfile),link=False) as (src,dst):dst.objects=['coastal_cliff_02_LOD3']
    bpy.context.scene.collection.objects.link(dst.objects[0])
    xs,zs,field,missing=runpy.run_path(str(ROOT/'scripts/game/author_eastern_field.py'))['measured_relief']()
    def relief(angle,z,phase):
        u=(math.radians(angle)*100*.7/1.3+phase-xs[0])/(xs[-1]-xs[0]);u=u%2;u=u if u<=1 else 2-u
        v=(z/.95-zs[0])/(zs[-1]-zs[0]);v=v%2;v=v if v<=1 else 2-v
        ix=u*(len(xs)-1);iz=v*(len(zs)-1);i=min(int(ix),len(xs)-2);j=min(int(iz),len(zs)-2);a=ix-i;b=iz-j
        return .5/.7*float((1-a)*((1-b)*field[i,j]+b*field[i,j+1])+a*((1-b)*field[i+1,j]+b*field[i+1,j+1]))
    wall.name='SM_NAV_EntranceCliffs_Previous';o=wall.copy();o.data=wall.data.copy();o.name='SM_CliffMass_EntranceUpper';bpy.context.scene.collection.objects.link(o);m=o.data
    bm=bmesh.new();bm.from_mesh(m)
    for _ in range(3):bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.65],cuts=1,use_grid_fill=True)
    bmesh.ops.poke(bm,faces=[f for f in bm.faces if len(f.verts)>3],center_mode='MEAN_WEIGHTED')
    bm.verts.ensure_lookup_table();bm.verts.index_update();boundary=sorted({v.index for e in bm.edges if e.is_boundary for v in e.verts});assert all(e.is_manifold or e.is_boundary for e in bm.edges)
    bm.to_mesh(m);bm.free();m.update();before=np.array([v.co[:] for v in m.vertices]);after=before.copy();weights=np.zeros(len(before))
    for chart in charts:
        centre=chart['centre'];side=chart['side'];rows=chart['rows'];stations=chart['angles']
        ids=np.flatnonzero(before[:,0]*side>0);angles=np.degrees(np.arctan2(before[:,1]-centre[1],before[:,0]-centre[0]));radii=np.linalg.norm(before[:,:2]-centre,axis=1)
        band=[i for i in boundary if before[i,0]*side>0];kd=KDTree(len(band))
        for n,i in enumerate(band):kd.insert((float(math.radians(angles[i])*100),float(before[i,2]),0),n)
        kd.balance()
        for i in ids:
            angle=float(angles[i]);z=float(before[i,2]);radius=float(radii[i]);_,_,distance=kd.find((math.radians(angle)*100,z,0))
            nearest=float(np.min(np.abs(stations-angle)));weight=smooth(distance/(8 if revision==42 else 3.5))*(1-smooth((nearest-1)/2))
            if not weight:continue
            j=min(max(int(np.searchsorted(stations,angle))-1,0),len(rows)-2);a,b=rows[j:j+2];t=float(np.clip((angle-a[0])/(b[0]-a[0]),0,1))
            low=(1-t)*a[1][0,0]+t*b[1][0,0];high=(1-t)*a[1][-1,0]+t*b[1][-1,0];fade=5 if revision==42 else 2;weight*=smooth((z-low)/fade)*smooth((high-z)/fade)
            fit=(1-t)*np.polyval(a[2],z)+t*np.polyval(b[2],z)
            delta=.85*(fit-radius)+relief(angle,z,chart['phase'])
            if revision==42:delta=8*math.tanh(delta/8)
            target=radius+weight*delta;assert target>1
            after[i,:2]=centre+(before[i,:2]-centre)*(target/radius);weights[i]=weight
    assert np.array_equal(before[:,2],after[:,2]) and np.array_equal(before[boundary],after[boundary])
    m.vertices.foreach_set('co',after.ravel())
    for name in ['custom_normal','sharp_edge']:
        attr=m.attributes.get(name)
        if attr:m.attributes.remove(attr)
    for f in m.polygons:f.use_smooth=True
    m.update();bm=bmesh.new();bm.from_mesh(m);assert all(e.is_manifold or e.is_boundary for e in bm.edges) and all(f.calc_area()>1e-10 for f in bm.faces);bm.free()
    for obj in list(bpy.data.objects):
        if obj not in {wall,o}:bpy.data.objects.remove(obj,do_unlink=True)
    OUT.mkdir();np.savez_compressed(OUT/'shape-comparison.npz',before=before,after=after,boundary=np.array(boundary),weights=weights)
    for im in bpy.data.images:
        if im.filepath:im.filepath=bpy.path.abspath(im.filepath)
    result=dict(result='SOURCE_CANDIDATE',source=str(SOURCE.relative_to(ROOT)),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),original_object=wall.name,candidate_object=o.name,vertices=len(m.vertices),triangles=len(m.polygons),boundary_vertices=len(boundary),uv_channels=len(m.uv_layers),all_heights_preserved=True,boundary_positions_preserved=True,changed_vertices=int(np.count_nonzero(weights)),max_displacement_m=float(np.linalg.norm(after-before,axis=1).max()),charts=[dict(side=c['side'],centre=c['centre'].tolist(),stations=len(c['rows'])) for c in charts],minimum_radial_derivative=.15,scope='Separate radial charts for both upper entrance masses,15% original depth residual, fixed boundary and heights. Soft support across sparse ray columns; source review only.')
    if revision==42:result['scope']='Refine rejected source40/41 using an8m boundary taper,5m vertical fade and smooth8m radial displacement limit. Preserve exact heights and boundary positions; native comparison required.'
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffMass.blend'));return result
