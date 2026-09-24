"""Widen the six inspected broad crowns inside their existing placement envelopes."""
from pathlib import Path
import hashlib,importlib.util,json
import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
CONFIG=ROOT/'scripts/game/new_island_bough_broad_v2.json'
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def points(mesh):
    v=np.empty(len(mesh.vertices)*3,np.float32);mesh.vertices.foreach_get('co',v);return v.reshape(-1,3).astype(np.float64)
def main():
    cfg=read(CONFIG);source=ROOT/cfg['source_blend'];out=ROOT/cfg['source_directory']
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==cfg['source_sha256']
    assert out.is_dir() and out.resolve()==Path(cfg['source_storage_directory']).resolve() and not any(out.iterdir())
    old=read(source.parent/'manifest.json');placement=read(ROOT/cfg['placement_recipe'])
    path=ROOT/'scripts/game/new_island_crown_fill.py';spec=importlib.util.spec_from_file_location('crown_fill',path);F=importlib.util.module_from_spec(spec);spec.loader.exec_module(F)
    rows=[];fits=[]
    for variant in cfg['variants']:
        objects=[bpy.data.objects[variant['name']+(f'_LOD{i}' if i else '')] for i in range(4)]
        values=[points(o.data) for o in objects];cloud=np.concatenate(values);height=float(cloud[:,2].max())
        bounds=np.asarray(next(p['bounds_cm'] for p in placement['prototypes'] if p['name']==variant['replaces']))
        converted=bounds*[.01,-.01,.01];lo=converted.min(0);hi=converted.max(0)
        setting=F.fit(cloud,lo,hi,height);proof=F.validate(cloud,setting,height)
        fits.append(dict(name=variant['name'],height_m=height,fill=setting,proof=proof))
        for lod,(obj,xyz) in enumerate(zip(objects,values)):
            mesh=obj.data;mesh.calc_loop_triangles();tri=np.asarray([tuple(t.vertices) for t in mesh.loop_triangles]);uv=np.asarray([tuple(v.uv) for v in mesh.uv_layers.active.data]);roles=[f.material_index for f in mesh.polygons]
            normals=np.asarray([tuple(n.vector) for n in mesh.corner_normals]);corners=np.asarray([l.vertex_index for l in mesh.loops])
            output,jac=F.deform(xyz,setting,height);desired=np.linalg.solve(jac[corners].transpose(0,2,1),normals[...,None])[...,0];desired/=np.linalg.norm(desired,axis=1)[:,None]
            mesh.vertices.foreach_set('co',output.astype(np.float32).ravel());mesh.attributes['custom_normal'].data.foreach_set('vector',desired.astype(np.float32).ravel());mesh.update();mesh.calc_loop_triangles()
            actual=points(mesh);native=actual*[100,-100,100];observed=np.asarray([tuple(n.vector) for n in mesh.corner_normals])
            error=float(np.degrees(np.arccos(np.clip(np.sum(desired*observed,axis=1),-1,1))).max());assert error<.1
            assert np.array_equal(np.asarray([tuple(t.vertices) for t in mesh.loop_triangles]),tri)
            assert np.array_equal(np.asarray([tuple(v.uv) for v in mesh.uv_layers.active.data]),uv) and [f.material_index for f in mesh.polygons]==roles
            assert np.linalg.norm(np.cross(actual[tri[:,1]]-actual[tri[:,0]],actual[tri[:,2]]-actual[tri[:,0]]),axis=1).min()>1e-12
            assert np.all(native.min(0)>=bounds[0]-.001) and np.all(native.max(0)<=bounds[1]+.001)
            rows.append(dict(name=obj.name,replaces=variant['replaces'],lod=lod,triangles=len(tri),normal_fit_error_deg=error,zero_normals=0,zero_area_triangles=0,bounds_unreal_cm=[native.min(0).tolist(),native.max(0).tolist()],allowed_bounds_cm=bounds.tolist(),materials=[m.name for m in mesh.materials],original_topology_uv_material_roles_preserved=True))
    for image in bpy.data.images:
        if image.source=='FILE':
            p=Path(bpy.path.abspath(image.filepath));assert p.is_file()
            for directory in cfg['repo_texture_roots']:
                candidate=ROOT/directory/p.name
                if candidate.is_file() and candidate.resolve()==p.resolve():p=candidate;break
            image.filepath=bpy.path.relpath(str(p),start=str(out))
    dest=out/cfg['blend_name'];bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
    result=dict(result='ISLAND02_BROAD_FILL_SAVED',blend_sha256=sha(dest),source_sha256=sha(source),recipe_sha256=sha(CONFIG),author_sha256=sha(__file__),fill_helper_sha256=sha(path),lods=rows,fits=fits,placement_recipe_sha256=sha(ROOT/cfg['placement_recipe']),runtime_rollout=False,AAA_accepted=False)
    (out/'authoring-config.json').write_bytes(CONFIG.read_bytes());(out/'authoring-script.py').write_bytes(Path(__file__).read_bytes());(out/'fill-helper.py').write_bytes(path.read_bytes());(out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    bpy.ops.wm.open_mainfile(filepath=str(dest),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and len(bpy.data.objects)==24 and sha(source)==cfg['source_sha256']
    return {k:v for k,v in result.items() if k!='lods'}
