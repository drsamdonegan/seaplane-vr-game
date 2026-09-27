"""Blender MCP: reference-led limestone relief on the complete home pier wall."""
from pathlib import Path
import bpy,numpy as np,math,json,hashlib,importlib.util,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
SOURCE=H/'SM_ContinuousCliff_02B-source.npz'
def ramp(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)
def blur(a,sigma,axis):
    n=math.ceil(sigma*3);k=np.exp(-.5*(np.arange(-n,n+1)/sigma)**2);k/=k.sum()
    return np.apply_along_axis(lambda x:np.convolve(np.pad(x,n,mode='edge'),k,mode='valid'),axis,a)
def sample(field,angles,heights,a,z):
    x=np.clip((a-angles[0])/(angles[1]-angles[0]),0,len(angles)-1.000001);y=np.clip((z-heights[0])/(heights[1]-heights[0]),0,len(heights)-1.000001)
    i=x.astype(int);j=y.astype(int);u=x-i;v=y-j
    return (1-u)*((1-v)*field[i,j]+v*field[i,j+1])+u*((1-v)*field[i+1,j]+v*field[i+1,j+1])
def main():
    assert not bpy.data.is_dirty and not (H/'HomeLagoonLimestone.blend').exists()
    started=time.monotonic()
    def phase(name):
        (H/'author-progress.json').write_text(json.dumps(dict(phase=name,elapsed_seconds=time.monotonic()-started)))
    phase('READING_NATIVE_GEOMETRY')
    d=np.load(SOURCE);before=d['vertices'];f=d['triangles'];boundary=np.unique(d['boundary']);material_indices=d['materials']
    tree=BVHTree.FromPolygons(before.tolist(),f.tolist(),all_triangles=True)
    angles=np.radians(np.arange(-9,50,.18));heights=np.arange(.3,49.6,.18);raw=np.full((len(angles),len(heights)),np.nan)
    for i,a in enumerate(angles):
        direction=Vector((math.cos(a),math.sin(a),0))
        for j,z in enumerate(heights):
            p,normal,face,dist=tree.ray_cast(Vector((0,52.5,float(z))),direction,220)
            if p is not None:raw[i,j]=dist
    phase('ENVELOPE_SAMPLED');filled=raw.copy();validcols=np.any(np.isfinite(raw),axis=1)
    for i in np.flatnonzero(validcols):
        ok=np.isfinite(raw[i]);filled[i]=np.interp(heights,heights[ok],raw[i,ok])
    for j in range(len(heights)):filled[:,j]=np.interp(angles,angles[validcols],filled[validcols,j])
    base=blur(blur(filled,5.5/.18,1),2.3/(.18*math.pi/180*110),0)
    a=np.arctan2(before[:,1]-52.5,before[:,0]);z=before[:,2];radius=np.hypot(before[:,0],before[:,1]-52.5)
    surface=sample(filled,angles,heights,a,z);calm=sample(base,angles,heights,a,z)
    observed=sample(np.isfinite(raw).astype(float),angles,heights,a,z)
    kd=KDTree(len(boundary))
    for i,idx in enumerate(boundary):kd.insert(Vector(before[idx]),i)
    kd.balance();distance=np.array([kd.find(Vector(v))[2] for v in before])
    q=json.loads((H.with_name('cliff-topology-v011')/'config.json').read_text())['scan']
    spec=importlib.util.spec_from_file_location('_home201scan',R/'scripts/game/new_island_massing_geometry_v4.py');scan=importlib.util.module_from_spec(spec);spec.loader.exec_module(scan);scan.initialize({'geology':q});tex=scan.FIELD
    # Physical arclength keeps strata at the smaller island's measured scale.
    mid=base[:,int(np.argmin(abs(heights-24)))];xy=mid[:,None]*np.c_[np.cos(angles),np.sin(angles)];arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
    s=np.interp(a,angles,arc);su=s+.45*np.sin(s*.05)+.18*np.sin(z*.12);sz=z+.24*np.sin(s*.047+.8)
    tx=(su/q['scan_width_m']%1)*tex.shape[1];tz=(sz/q['scan_height_m']%1)*tex.shape[0]
    ix=np.floor(tx).astype(int)%tex.shape[1];iz=np.floor(tz).astype(int)%tex.shape[0];fx=tx-np.floor(tx);fz=tz-np.floor(tz);jx=(ix+1)%tex.shape[1];jz=(iz+1)%tex.shape[0]
    detail=((1-fx)*((1-fz)*tex[iz,ix]+fz*tex[jz,ix])+fx*((1-fz)*tex[iz,jx]+fz*tex[jz,jx]))*q['scan_relief_m']
    target=calm-detail
    delta=target-surface
    # Translate the visible front in its radial chart; the fixed source perimeter,
    # submerged surface and rear/support faces are guarded independently.
    weight=ramp(distance/(2.5+.6*abs(delta)))*ramp((z-.3)/3.5)*ramp((48-z)/3)
    weight*=ramp((np.degrees(a)+7)/3)*ramp((48-np.degrees(a))/3)
    weight*=ramp((2.0-abs(radius-surface))/1.6)
    weight[observed<.999999]=0;weight[boundary]=0
    after=before.copy();rr=radius+delta*weight;after[:,:2]=np.c_[rr*np.cos(a),52.5+rr*np.sin(a)];after[weight==0]=before[weight==0]
    changed=np.any(after!=before,axis=1);tri=after[f];old=before[f];n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);n0=np.cross(old[:,1]-old[:,0],old[:,2]-old[:,0]);area=np.linalg.norm(n,axis=1)*.5;oldarea=np.linalg.norm(n0,axis=1)*.5
    assert area.min()>1e-10 and np.array_equal(after[boundary],before[boundary]) and np.array_equal(after[z<=.3],before[z<=.3])
    phase('DEFORMATION_CHECKED')
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    for name,v in [('Previous_HomePierWall',before),('SM_HomeLagoonLimestone01',after)]:
        m=bpy.data.meshes.new(name);m.from_pydata(v.tolist(),[],f.tolist());m.update();ob=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(ob)
        for mat in ['HomeDryLimestone','HomeSubmergedLimestone']:m.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat))
        m.polygons.foreach_set('use_smooth',np.ones(len(f),bool));m.polygons.foreach_set('material_index',material_indices)
        uv=m.uv_layers.new(name='UV0World')
        for l in m.loops:uv.data[l.index].uv=(s[l.vertex_index]/4,z[l.vertex_index]/4)
    affected=changed[f].any(1);flips=(n*n0).sum(1)<=0
    report=dict(result='HOME_LAGOON_SOURCE_REVIEW_PENDING',native_source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),vertices=len(after),triangles=len(f),changed_vertices=int(changed.sum()),affected_triangles=int(affected.sum()),maximum_shift_m=float(np.linalg.norm(after-before,axis=1).max()),maximum_relief_m=float(abs(detail).max()),minimum_area_m2=float(area.min()),original_zero_area_faces=int((oldarea<=1e-10).sum()),rotations_over90=int(flips.sum()),boundary_vertices_exact=len(boundary),submerged_exact=True,z_exact=True,small_island_scan=q,production_ready=False)
    np.savez_compressed(H/'candidate.npz',vertices=after,triangles=f,materials=material_indices,before=before,weights=weight,boundary=boundary,angles=angles,heights=heights,raw=raw,base=base)
    (H/'source-candidate.json').write_text(json.dumps(report,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(H/'HomeLagoonLimestone.blend'),compress=True);phase('SOURCE_SAVED');return report

def render(source_name='HomeLagoonLimestone.blend',prefix=''):
    source=H/source_name;assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    scene=bpy.context.scene;old=bpy.data.objects['Previous_HomePierWall'];candidate=bpy.data.objects['SM_HomeLagoonLimestone01']
    mat=bpy.data.materials.new('ReviewClay');mat.use_nodes=True;mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.44,.41,.36,1);mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9;scene.view_layers[0].material_override=mat
    camera=bpy.data.objects.new('ReviewCamera',bpy.data.cameras.new('ReviewCamera'));scene.collection.objects.link(camera);scene.camera=camera;camera.data.lens=38
    sun=bpy.data.objects.new('ReviewSun',bpy.data.lights.new('ReviewSun','SUN'));scene.collection.objects.link(sun);sun.data.energy=3;sun.rotation_euler=Vector((.65,.4,-.75)).to_track_quat('-Z','Y').to_euler()
    scene.world=bpy.data.worlds.new('ReviewWorld');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.25,.32,.45,1);scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.65
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=12;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1400;scene.render.resolution_y=950;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
    for view,origin,target in [('wall',(5,29.75,5),(88,103,22)),('close',(53,69,18),(99,111,23))]:
        camera.location=origin;camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()
        for label in ['previous','candidate']:
            old.hide_render=label!='previous';candidate.hide_render=label!='candidate';scene.render.filepath=str(H/(prefix+label+'-'+view+'.png'));bpy.ops.render.render(write_still=True)
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);return dict(result='FOUR_CLAY_COMPARISONS_RENDERED',native=False)
