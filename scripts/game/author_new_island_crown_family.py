"""Fit the retained natural crown into five original broadleaf prototype envelopes."""
from pathlib import Path
import hashlib,json,math
import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
CONFIG=ROOT/'scripts/game/new_island_crown_family_v1.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def points(mesh):
    result=np.empty(len(mesh.vertices)*3,np.float32);mesh.vertices.foreach_get('co',result)
    return result.reshape(-1,3).astype(np.float64)

def main(config_path=None):
    config_path=Path(config_path or CONFIG)
    cfg=json.loads(config_path.read_text(encoding='utf-8-sig'));source=ROOT/cfg['source_blend'];out=ROOT/cfg['source_directory']
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    assert sha(source)==cfg['source_sha256'] and out.resolve()==Path(cfg['source_storage_directory']).resolve()
    assert out.is_dir() and not any(out.iterdir())
    placement=json.loads((ROOT/cfg['placement_recipe']).read_text())
    originals=[bpy.data.objects[cfg['source_object']+(f'_LOD{i}' if i else '')] for i in range(4)]
    for index,tint in cfg.get('preview_material_tints',{}).items():
        material=originals[0].data.materials[int(index)]
        gains=[n for n in material.node_tree.nodes if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY']
        assert len(gains)==1 and not gains[0].inputs[2].is_linked
        gains[0].inputs[2].default_value=tint
    source_points=[points(o.data) for o in originals];aggregate=np.concatenate(source_points)
    original_normals=[np.asarray([tuple(n.vector) for n in o.data.corner_normals]) for o in originals]
    for image in bpy.data.images:
        if image.source=='FILE':image.filepath=str(Path(bpy.path.abspath(image.filepath)).resolve());assert Path(image.filepath).is_file()
    rows=[];made=[];fits=[]
    shape_module=None;fill_module=None
    if any(v.get('crown_shape') for v in cfg['variants']):
        import importlib.util
        spec=importlib.util.spec_from_file_location('crown_shape',ROOT/'scripts/game/new_island_crown_shape.py')
        shape_module=importlib.util.module_from_spec(spec);spec.loader.exec_module(shape_module)
    if cfg.get('fill_crown_envelope',False):
        import importlib.util
        spec=importlib.util.spec_from_file_location('crown_fill',ROOT/'scripts/game/new_island_crown_fill.py')
        fill_module=importlib.util.module_from_spec(spec);spec.loader.exec_module(fill_module)
    for variant in cfg['variants']:
        old=next(p for p in placement['prototypes'] if p['name']==variant['replaces'])
        bounds=np.asarray(old['bounds_cm']);target=bounds*[.01,-.01,.01];lo=target.min(0);hi=target.max(0)
        angle=math.radians(variant['yaw_deg']);rotation=np.array([[math.cos(angle),-math.sin(angle),0],[math.sin(angle),math.cos(angle),0],[0,0,1]])
        shape=variant.get('crown_shape');shape_proof=None;shaped_points=source_points;shaped_normals=original_normals
        if shape:
            height=float(aggregate[:,2].max());shape_proof=shape_module.validate(aggregate,shape,height)
            shaped_points=[];shaped_normals=[]
            for source_xyz,source_normal,original in zip(source_points,original_normals,originals):
                shaped,jac=shape_module.deform(source_xyz,shape,height);shaped_points.append(shaped)
                corners=np.asarray([loop.vertex_index for loop in original.data.loops])
                normals=np.linalg.solve(jac[corners].transpose(0,2,1),source_normal[...,None])[...,0]
                normals/=np.linalg.norm(normals,axis=1)[:,None];shaped_normals.append(normals)
        shaped_aggregate=np.concatenate(shaped_points)
        rotated=shaped_aggregate@rotation.T;rlo=rotated.min(0);rhi=rotated.max(0)
        xy_scale=min(*(lo[:2]/rlo[:2]),*(hi[:2]/rhi[:2]))*cfg['bounds_margin']
        z_scale=hi[2]/aggregate[:,2].max()*cfg['bounds_margin']
        below_scale=lo[2]/aggregate[:,2].min()*cfg['bounds_margin']
        transform=np.diag([xy_scale,xy_scale,z_scale])@rotation
        below_transform=np.diag([xy_scale,xy_scale,below_scale])@rotation
        normal_transform=np.linalg.inv(transform).T;below_normal_transform=np.linalg.inv(below_transform).T
        fit=dict(name=variant['name'],yaw_deg=variant['yaw_deg'],xy_scale=xy_scale,z_scale=z_scale,below_scale=below_scale)
        if shape:fit.update(crown_shape=shape,shape_proof=shape_proof)
        fill_setting=None
        if fill_module:
            fitted=shaped_aggregate@transform.T;below=fitted[:,2]<0
            fitted[below]=shaped_aggregate[below]@below_transform.T
            fill_height=float(fitted[:,2].max())
            fill_setting=fill_module.fit(fitted,lo,hi,fill_height)
            fit.update(crown_fill=fill_setting,fill_proof=fill_module.validate(fitted,fill_setting,fill_height))
        fits.append(fit)
        for lod,original in enumerate(originals):
            oldmesh=original.data;oldmesh.calc_loop_triangles();xyz=shaped_points[lod]
            name=variant['name']+(f'_LOD{lod}' if lod else '')
            transformed=xyz@transform.T;below=xyz[:,2]<0;transformed[below]=xyz[below]@below_transform.T
            normals=shaped_normals[lod];desired=normals@normal_transform.T
            below_loops=below[np.asarray([loop.vertex_index for loop in oldmesh.loops])]
            desired[below_loops]=normals[below_loops]@below_normal_transform.T
            if fill_setting:
                transformed,jac=fill_module.deform(transformed,fill_setting,fill_height)
                corners=np.asarray([loop.vertex_index for loop in oldmesh.loops])
                desired=np.linalg.solve(jac[corners].transpose(0,2,1),desired[...,None])[...,0]
            desired/=np.linalg.norm(desired,axis=1)[:,None]
            oldtri=np.asarray([tuple(t.vertices) for t in oldmesh.loop_triangles])
            loops=np.asarray([tuple(t.loops) for t in oldmesh.loop_triangles])
            uv=np.asarray([tuple(v.uv) for v in oldmesh.uv_layers.active.data])[loops]
            roles=np.asarray([t.material_index for t in oldmesh.loop_triangles])
            desired=desired[loops].reshape(-1,3)
            # Fix the source's evaluated triangulation before transforming its nonplanar
            # leaf outlines, so a changed projection cannot select a different diagonal.
            mesh=bpy.data.meshes.new(name);mesh.from_pydata(transformed.astype(np.float32).tolist(),[],oldtri.tolist())
            for material in oldmesh.materials:mesh.materials.append(material)
            mesh.polygons.foreach_set('material_index',roles);mesh.polygons.foreach_set('use_smooth',np.ones(len(roles),bool))
            mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.astype(np.float32).ravel())
            mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',desired.astype(np.float32).ravel())
            obj=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(obj)
            mesh.update();mesh.calc_loop_triangles()
            actual=points(mesh);actual_normals=np.asarray([tuple(n.vector) for n in mesh.corner_normals])
            normal_error=float(np.degrees(np.arccos(np.clip(np.sum(actual_normals*desired,axis=1),-1,1))).max())
            assert normal_error<.1 and np.linalg.norm(actual_normals,axis=1).min()>.99
            triangles=np.asarray([tuple(t.vertices) for t in mesh.loop_triangles])
            assert np.array_equal(triangles,oldtri)
            assert np.array_equal(np.asarray([tuple(v.uv) for v in mesh.uv_layers.active.data]),uv.reshape(-1,2))
            assert np.array_equal([f.material_index for f in mesh.polygons],roles)
            assert np.linalg.norm(np.cross(actual[triangles[:,1]]-actual[triangles[:,0]],actual[triangles[:,2]]-actual[triangles[:,0]]),axis=1).min()>1e-12
            native=actual*[100,-100,100]
            assert np.all(native.min(0)>=bounds[0]-.001) and np.all(native.max(0)<=bounds[1]+.001)
            obj.hide_render=bool(lod);obj['island_feature']='island_02';obj['source_prototype']=variant['replaces'];obj['lod']=lod
            rows.append(dict(name=name,replaces=variant['replaces'],lod=lod,triangles=len(triangles),
                normal_fit_error_deg=normal_error,zero_normals=0,zero_area_triangles=0,
                bounds_unreal_cm=[native.min(0).tolist(),native.max(0).tolist()],allowed_bounds_cm=bounds.tolist(),
                materials=[m.name for m in mesh.materials],original_topology_uv_material_roles_preserved=True))
            made.append(obj)
    for obj in list(bpy.data.objects):
        if obj not in made:bpy.data.objects.remove(obj,do_unlink=True)
    for image in bpy.data.images:
        if image.source=='FILE':
            image_path=Path(image.filepath)
            for directory in cfg.get('repo_texture_roots',[]):
                candidate=ROOT/directory/image_path.name
                if candidate.is_file() and candidate.resolve()==image_path.resolve():
                    image_path=candidate;break
            image.filepath=bpy.path.relpath(str(image_path),start=str(out))
    destination=out/cfg['blend_name'];bpy.ops.wm.save_as_mainfile(filepath=str(destination),compress=True,relative_remap=False)
    result=dict(result='ISLAND02_NATURAL_CROWN_FAMILY_SAVED',blend_sha256=sha(destination),source_sha256=sha(source),
        recipe_sha256=sha(config_path),author_sha256=sha(__file__),lods=rows,fits=fits,
        placement_recipe_sha256=sha(ROOT/cfg['placement_recipe']),runtime_rollout=False,AAA_accepted=False)
    (out/'authoring-config.json').write_bytes(config_path.read_bytes());(out/'authoring-script.py').write_bytes(Path(__file__).read_bytes())
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    if shape_module:
        result['crown_shape_helper_sha256']=sha(shape_module.__file__)
        (out/'crown-shape-helper.py').write_bytes(Path(shape_module.__file__).read_bytes())
        (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    if fill_module:
        result['crown_fill_helper_sha256']=sha(fill_module.__file__)
        (out/'crown-fill-helper.py').write_bytes(Path(fill_module.__file__).read_bytes())
        (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    bpy.ops.wm.open_mainfile(filepath=str(destination),use_scripts=False)
    assert not bpy.data.is_dirty and len(bpy.data.objects)==4*len(cfg['variants']) and sha(source)==cfg['source_sha256']
    return result
