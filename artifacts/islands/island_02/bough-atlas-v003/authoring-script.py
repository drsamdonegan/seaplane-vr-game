"""Blender MCP: match native RGBA16 linear leaf input in an sRGB RGBA8 atlas."""
from pathlib import Path
import hashlib,json,shutil
import bpy
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):Path(p).write_text(json.dumps(v,indent=2)+'\n')
def pixels(img):
    a=np.empty(len(img.pixels),np.float32);img.pixels.foreach_get(a);return a.reshape(img.size[1],img.size[0],4)
def geometry():
    result={}
    for o in bpy.data.objects:
        m=o.data;m.calc_loop_triangles();h=hashlib.sha256()
        for a in [np.asarray([tuple(v.co) for v in m.vertices],np.float32),np.asarray([tuple(t.vertices) for t in m.loop_triangles],np.int32),
          np.asarray([t.material_index for t in m.loop_triangles],np.int32),np.asarray([tuple(n.vector) for n in m.corner_normals],np.float32),
          np.asarray([tuple(v.uv) for v in m.uv_layers.active.data],np.float32)]:h.update(a.tobytes())
        result[o.name]=h.hexdigest()
    return result
def main():
    source=ROOT/'artifacts/islands/island_02/bough-crown-v001'
    out=ROOT/'artifacts/islands/island_02/bough-atlas-v003'
    assert out.resolve()==Path('D:/SeaplaneVR-SourceStorage/island_02/bough-atlas-v003').resolve() and not any(out.iterdir())
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==(source/'BoughAtlasSource.blend').resolve()
    assert sha(bpy.data.filepath)=='6d67c01add074f89bf82d4f1576f95a8f2b9b18d6a54dfd5188bf6c504b5bf32'
    # UE ImageCore treats RGBA16 as linear, irrespective of the texture sRGB flag.
    # Bake from the same linear source interpretation; the resulting PNG is sRGB8.
    colour=bpy.data.images['island_tree_02_leaves_diff.png'];assert colour.colorspace_settings.name=='sRGB'
    colour.colorspace_settings.name='Non-Color'
    scene=bpy.context.scene;assert scene.render.engine=='BLENDER_EEVEE'
    for image in bpy.data.images:
        if image.source=='FILE' and image.filepath:image.filepath=str(Path(bpy.path.abspath(image.filepath)).resolve())
    scene.view_settings.view_transform='Standard';scene.view_settings.exposure=0;scene.view_settings.gamma=1
    scene.render.filepath=str(out/'LeafCluster_ALBEDO.png');bpy.ops.render.render(write_still=True)
    atlas_source=out/'BoughAtlasSource.blend';bpy.ops.wm.save_as_mainfile(filepath=str(atlas_source),compress=True)
    img=bpy.data.images.load(str(out/'LeafCluster_ALBEDO.png'),check_existing=False)
    old=bpy.data.images.load(str(source/'LeafCluster_ALBEDO.png'),check_existing=False)
    a=pixels(img);oldalpha=pixels(old)[:,:,3];a[:,:,3]=oldalpha
    changed=0
    for y in range(16):
      for x in range(16):
        t=a[y*256:(y+1)*256,x*256:(x+1)*256];valid=t[:,:,3]>=.9
        if not valid.any():continue
        rgb=t[:,:,:3].copy()
        for _ in range(16):
          v=valid.copy();r=rgb.copy()
          for dy,dx in ((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)):
            ys=slice(max(0,dy),min(256,256+dy));xs=slice(max(0,dx),min(256,256+dx))
            sy=slice(max(0,-dy),min(256,256-dy));sx=slice(max(0,-dx),min(256,256-dx))
            take=(~valid[ys,xs])&v[sy,sx];rgb[ys,xs][take]=r[sy,sx][take];valid[ys,xs][take]=True
        fill=(t[:,:,3]==0)&valid;t[:,:,:3][fill]=rgb[fill];changed+=int(fill.sum())
    img.pixels.foreach_set(a.ravel());img.update();img.save(filepath=str(out/'LeafCluster_ALBEDO.png'),save_copy=True)
    shutil.copyfile(source/'LeafCluster_NORMAL.png',out/'LeafCluster_NORMAL.png')
    bpy.ops.wm.open_mainfile(filepath=str(source/'DriftwoodCove_BoughCrown.blend'),use_scripts=False,load_ui=False)
    before=geometry()
    # Keep this candidate's source near-leaf interpretation coherent with native RGBA16.
    bpy.data.images['island_tree_02_leaves_diff.png'].colorspace_settings.name='Non-Color'
    for image in bpy.data.images:
        if image.source=='FILE' and image.filepath:
            path=out/image.name if image.name in ('LeafCluster_ALBEDO.png','LeafCluster_NORMAL.png') else Path(bpy.path.abspath(image.filepath)).resolve()
            image.filepath=str(path);assert path.is_file()
    tree=out/'DriftwoodCove_ColourMatchedBough.blend';bpy.ops.wm.save_as_mainfile(filepath=str(tree),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(tree),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and geometry()==before
    maps=[dict(file=name,sha256=sha(out/name)) for name in ('LeafCluster_ALBEDO.png','LeafCluster_NORMAL.png')]
    result=dict(result='BOUGH_LINEAR_COLOUR_SOURCE_SAVED',source_blend_sha256=sha(source/'DriftwoodCove_BoughCrown.blend'),
        blend_sha256=sha(tree),atlas_source_sha256=sha(atlas_source),author_sha256=sha(__file__),maps=maps,geometry_signatures=before,
        source_leaf_colour_space='Non-Color',atlas_colour_space='sRGB',source_native_format='RGBA16-linear',
        transparent_padding_pixels=changed,alpha_source_sha256=sha(source/'LeafCluster_ALBEDO.png'),alpha_preserved_in_memory=True,
        scope='RGBA16 linear source -> sRGB8 atlas; no hand-tuned colour compensation. Native qualification pending.')
    write(out/'atlas-manifest.json',result);(out/'authoring-script.py').write_bytes(Path(__file__).read_bytes());return result
