"""Source-derived bough projections, with full geometric foliage at the nearest LOD."""
from pathlib import Path
import hashlib,importlib.util,json,math
import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
CONFIG=ROOT/'scripts/game/new_island_bough_crown_v1.json'
spec=importlib.util.spec_from_file_location('bough_helpers',ROOT/'scripts/game/author_new_island_cluster_tree.py')
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C);A=C.A

def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_text(json.dumps(v,indent=2)+'\n')
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def check_source(cfg):
    source=ROOT/cfg['source_blend']
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    assert sha(source)==cfg['source_sha256']
    out=ROOT/cfg['source_directory'];assert out.resolve()==Path(cfg['source_storage_directory']).resolve()
    return source,out

def fit(cfg):
    originals=[bpy.data.objects[cfg['source_object']+(f'_LOD{i}' if i else '')] for i in range(4)]
    xyz=np.concatenate([np.asarray([tuple(v.co) for v in o.data.vertices]) for o in originals])
    old=next(p for p in read(ROOT/cfg['placement_recipe'])['prototypes'] if p['name']==cfg['variants'][0]['replaces'])
    allowed=np.asarray(old['bounds_cm']);box=allowed*[.01,-.01,.01];lo=box.min(0);hi=box.max(0)
    angle=math.radians(cfg['variants'][0]['yaw_deg'])
    rot=np.array([[math.cos(angle),-math.sin(angle),0],[math.sin(angle),math.cos(angle),0],[0,0,1]])
    q=xyz@rot.T
    positive=hi/q.max(0)*cfg['bounds_margin'];negative=lo/q.min(0)*cfg['bounds_margin']
    assert np.all(positive>0) and np.all(negative>0)
    return dict(rotation=rot.tolist(),positive=positive.tolist(),negative=negative.tolist(),allowed_bounds_cm=allowed.tolist())

def warped(mesh,fitting,roles=None):
    rot=np.asarray(fitting['rotation']);positive=np.asarray(fitting['positive']);negative=np.asarray(fitting['negative'])
    rows=[]
    for face in mesh.polygons:
        if roles is not None and face.material_index not in roles:continue
        xyz=np.asarray([tuple(mesh.vertices[i].co) for i in face.vertices]);q=xyz@rot.T
        scales=np.where(q>=0,positive,negative);points=q*scales
        normals=np.asarray([tuple(mesh.corner_normals[i].vector) for i in face.loop_indices])@rot.T/scales
        normals/=np.linalg.norm(normals,axis=1)[:,None]
        rows.append(dict(xyz=points,normals=normals,uv=np.asarray([tuple(mesh.uv_layers.active.data[i].uv) for i in face.loop_indices]),role=face.material_index))
    return rows

def clusters(rows,count,iterations):
    points=np.asarray([r['xyz'].mean(0) for r in rows])
    selected=[int(np.argmax(np.sum((points-points.mean(0))**2,axis=1)))]
    distances=np.sum((points-points[selected[0]])**2,axis=1)
    while len(selected)<count:
        index=int(np.argmax(distances));assert index not in selected;selected.append(index)
        distances=np.minimum(distances,np.sum((points-points[index])**2,axis=1))
    centres=points[selected]
    for _ in range(iterations):
        assigned=np.argmin(np.sum((points[:,None,:]-centres[None,:,:])**2,axis=2),axis=1)
        assert len(set(assigned))==count
        centres=np.asarray([points[assigned==i].mean(0) for i in range(count)])
    groups=[np.flatnonzero(assigned==i).tolist() for i in range(count)]
    assert sorted(j for group in groups for j in group)==list(range(len(rows)))
    return groups

def hull(points):
    p=sorted(set(map(tuple,points.tolist())))
    def cross(o,a,b):return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lower=[];upper=[]
    for v in p:
        while len(lower)>=2 and cross(lower[-2],lower[-1],v)<=0:lower.pop()
        lower.append(v)
    for v in reversed(p):
        while len(upper)>=2 and cross(upper[-2],upper[-1],v)<=0:upper.pop()
        upper.append(v)
    result=np.asarray(lower[:-1]+upper[:-1]);assert len(result)>=3
    return result

def clipped(points,uv,lo,hi):
    values=[np.r_[p,t] for p,t in zip(points,uv)]
    for axis in range(3):
        for edge,side in [(lo[axis],1),(hi[axis],-1)]:
            result=[]
            for a,b in zip(values,values[1:]+values[:1]):
                da=(a[axis]-edge)*side;db=(b[axis]-edge)*side
                if da>=-1e-10:result.append(a)
                if (da<0)!=(db<0):result.append(a+(b-a)*da/(da-db))
            values=result
            if len(values)<3:return None
    values=np.asarray(values);return values[:,:3],values[:,3:]

def texture_paths_absolute():
    for image in bpy.data.images:
        if image.source=='FILE':
            image.filepath=str(Path(bpy.path.abspath(image.filepath)).resolve());assert Path(image.filepath).is_file()

def bake_atlas():
    cfg=read(CONFIG);source,out=check_source(cfg)
    assert out.is_dir() and not any(out.iterdir())
    fitting=fit(cfg);setting=cfg['atlas'];near=bpy.data.objects[cfg['source_object']]
    leaves=warped(near.data,fitting,{1});groups=clusters(leaves,setting['cluster_count'],setting['lloyd_iterations'])
    write(out/'authoring-config.json',cfg);(out/'authoring-script.py').write_bytes(Path(__file__).read_bytes())
    texture_paths_absolute();colour=bpy.data.images['island_tree_02_leaves_diff.png'];alpha=bpy.data.images['island_tree_02_leaves_alpha.png']
    data=A.empty();cards=[];records=[];tile=0;grid=setting['grid'];pad=setting['tile_padding']
    bounds=np.asarray(fitting['allowed_bounds_cm'])*[.01,-.01,.01];lo=bounds.min(0);hi=bounds.max(0)
    try:
        for index,ids in enumerate(groups):
            cloud=np.concatenate([leaves[i]['xyz'] for i in ids]);centre=cloud.mean(0)
            eig,basis=np.linalg.eigh(np.cov((cloud-centre).T));basis=basis[:,np.argsort(eig)[::-1]]
            for axis in range(3):
                pivot=np.argmax(abs(basis[:,axis]))
                if basis[pivot,axis]<0:basis[:,axis]*=-1
            records.append(dict(cluster=index,leaf_faces=ids,centre=centre.tolist(),bounds=[cloud.min(0).tolist(),cloud.max(0).tolist()]))
            for axis in setting['projection_axes']:
                u=basis[:,(axis+1)%3];v=basis[:,(axis+2)%3];n=np.cross(u,v);frame=np.array([u,v,n])
                projected=(cloud-centre)@frame.T;minimum=projected[:,:2].min(0);maximum=projected[:,:2].max(0);extent=maximum-minimum
                assert extent.min()>.01 and tile<grid*grid
                middle=(minimum+maximum)*.5;z=float(np.median(projected[:,2]));cell=np.array([tile%grid,tile//grid]);offset=cell+.5-grid*.5
                for i in ids:
                    row=leaves[i];local=(row['xyz']-centre)@frame.T
                    atlas_xyz=np.c_[(local[:,:2]-middle)/extent*(1-2*pad)+offset,(local[:,2]-z)/max(extent)]
                    # Atlas normals encode source normals in the projection frame.
                    # UV fitting changes pixel density, not this normal data.
                    A.append_face(data,atlas_xyz,row['normals']@frame.T,row['uv'],0)
                polygon=hull(projected[:,:2]);card_xyz=centre+polygon[:,0,None]*u+polygon[:,1,None]*v+z*n
                card_uv=(cell+pad+(polygon-minimum)/extent*(1-2*pad))/grid
                trimmed=clipped(card_xyz,card_uv,lo,hi)
                if trimmed is not None:
                    xyz,uv=trimmed
                    cards.append(dict(cluster=index,axis=axis,tile=tile,xyz=xyz.tolist(),uv=uv.tolist(),normal=n.tolist()))
                tile+=1
        for obj in list(bpy.data.objects):bpy.data.objects.remove(obj,do_unlink=True)
        materials=[A.bake_material(mode,colour,alpha) for mode in ('ALBEDO','NORMAL')]
        atlas=A.make_mesh('SOURCE_ActualBoughAtlas',data,[materials[0]])
        scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE';scene.eevee.taa_render_samples=setting['samples']
        scene.render.resolution_x=scene.render.resolution_y=setting['size'];scene.render.resolution_percentage=100
        scene.render.film_transparent=True;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.image_settings.color_depth='8'
        camera=bpy.data.objects.new('SOURCE_BoughAtlasCamera',bpy.data.cameras.new('SOURCE_BoughAtlasCamera'));scene.collection.objects.link(camera)
        camera.location=(0,0,20);camera.rotation_euler=(0,0,0);camera.data.type='ORTHO';camera.data.ortho_scale=grid;scene.camera=camera
        scene.world=bpy.data.worlds.new('SOURCE_BoughAtlasWorld');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=0
        scene.view_settings.exposure=0;scene.view_settings.gamma=1;maps=[]
        for mode,mat in zip(('ALBEDO','NORMAL'),materials):
            atlas.data.materials[0]=mat;scene.view_settings.view_transform='Standard' if mode=='ALBEDO' else 'Raw'
            image=out/('LeafCluster_'+mode+'.png');scene.render.filepath=str(image);bpy.ops.render.render(write_still=True)
            maps.append(dict(file=image.name,sha256=sha(image),mode=mode))
        atlas.data.materials[0]=materials[0];scene.view_settings.view_transform='Standard'
        for image in bpy.data.images:
            if image.source=='FILE':image.filepath=bpy.path.relpath(image.filepath,start=str(out))
        atlas_source=out/'BoughAtlasSource.blend';bpy.ops.wm.save_as_mainfile(filepath=str(atlas_source),compress=True,relative_remap=False)
        plan=dict(result='BOUGH_ATLAS_SAVED',source_sha256=sha(source),atlas_source_sha256=sha(atlas_source),recipe_sha256=sha(CONFIG),author_sha256=sha(__file__),
          fit=fitting,groups=records,cards=cards,source_leaf_faces=len(leaves),tiles=tile,atlas_size=setting['size'],maps=maps,
          scope='Actual source leaf projections; no generic bouquet, repeated lobe or whole-tree impostor. Native appearance/cost untested.')
        write(out/'bough-plan.json',plan);write(out/'atlas-manifest.json',dict(result=plan['result'],maps=maps,atlas_source_sha256=plan['atlas_source_sha256']))
        return {k:v for k,v in plan.items() if k not in ('groups','cards','fit')}
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False)
        assert not bpy.data.is_dirty and sha(source)==cfg['source_sha256']

def build_tree():
    cfg=read(CONFIG);source,out=check_source(cfg);plan=read(out/'bough-plan.json')
    assert plan['result']=='BOUGH_ATLAS_SAVED' and plan['recipe_sha256']==sha(CONFIG) and not (out/cfg['blend_name']).exists()
    for row in plan['maps']:assert sha(out/row['file'])==row['sha256']
    fitting=plan['fit'];variant=cfg['variants'][0];originals=[bpy.data.objects[cfg['source_object']+(f'_LOD{i}' if i else '')] for i in range(4)]
    texture_paths_absolute();materials=list(originals[0].data.materials)
    base=bpy.data.images.load(str(out/'LeafCluster_ALBEDO.png'),check_existing=True);normal=bpy.data.images.load(str(out/'LeafCluster_NORMAL.png'),check_existing=True);normal.colorspace_settings.name='Non-Color'
    materials.append(C.leaf_material('LeafClusters',base,normal,None,cfg['leaf_tint']))
    rows=[];made=[];bounds=np.asarray(fitting['allowed_bounds_cm'])
    for lod,wood_lod in enumerate(cfg['wood_source_lods']):
        data=A.empty();source_rows=warped(originals[wood_lod].data,fitting,None if lod==0 else {0,2})
        for row in source_rows:A.append_face(data,row['xyz'],row['normals'],row['uv'],row['role'])
        if lod:
            for card in plan['cards']:
                xyz=np.asarray(card['xyz']);uv=np.asarray(card['uv']);normal=np.asarray(card['normal'])
                centre=xyz.mean(0);centre_uv=uv.mean(0)
                for i in range(len(xyz)):
                    triangle=np.array([centre,xyz[i],xyz[(i+1)%len(xyz)]]);tex=np.array([centre_uv,uv[i],uv[(i+1)%len(xyz)]])
                    if np.linalg.norm(np.cross(triangle[1]-triangle[0],triangle[2]-triangle[0]))<1e-10:continue
                    A.append_face(data,triangle,[normal]*3,tex,3)
        name=variant['name']+(f'_LOD{lod}' if lod else '')
        obj=A.make_mesh(name,data,materials);obj.hide_render=bool(lod);obj['island_feature']='island_02';obj['source_prototype']=variant['replaces'];obj['lod']=lod
        mesh=obj.data;xyz=np.asarray([tuple(v.co) for v in mesh.vertices]);native=xyz*[100,-100,100]
        assert np.all(native.min(0)>=bounds[0]-.001) and np.all(native.max(0)<=bounds[1]+.001)
        tri=np.asarray([tuple(t.vertices) for t in mesh.loop_triangles]);normals=np.asarray([tuple(n.vector) for n in mesh.corner_normals])
        assert np.linalg.norm(np.cross(xyz[tri[:,1]]-xyz[tri[:,0]],xyz[tri[:,2]]-xyz[tri[:,0]]),axis=1).min()>1e-12
        assert np.linalg.norm(normals,axis=1).min()>.99
        rows.append(dict(name=name,replaces=variant['replaces'],lod=lod,triangles=len(tri),materials=[m.name for m in materials],
          bounds_unreal_cm=[native.min(0).tolist(),native.max(0).tolist()],allowed_bounds_cm=bounds.tolist(),zero_normals=0,zero_area_triangles=0,
          bough_cards=len(plan['cards']) if lod else 0,wood_source_lod=wood_lod,source_leaf_geometry=lod==0))
        made.append(obj)
    for obj in list(bpy.data.objects):
        if obj not in made:bpy.data.objects.remove(obj,do_unlink=True)
    for image in bpy.data.images:
        if image.source=='FILE':image.filepath=bpy.path.relpath(image.filepath,start=str(out))
    dest=out/cfg['blend_name'];bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
    result=dict(result='BOUGH_CROWN_SOURCE_SAVED',blend_sha256=sha(dest),source_sha256=sha(source),recipe_sha256=sha(CONFIG),author_sha256=sha(__file__),
      atlas_plan_sha256=sha(out/'bough-plan.json'),lods=rows,runtime_rollout=False,AAA_accepted=False)
    write(out/'manifest.json',result);bpy.ops.wm.open_mainfile(filepath=str(dest),use_scripts=False)
    assert not bpy.data.is_dirty and len(bpy.data.objects)==4
    return result
