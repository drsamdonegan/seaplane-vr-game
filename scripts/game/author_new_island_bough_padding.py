"""Blender MCP: pad bough atlas RGB inside each tile; preserve alpha and geometry."""
from pathlib import Path
import hashlib,json,shutil
import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):Path(p).write_text(json.dumps(v,indent=2)+'\n')

def main():
    source=ROOT/'artifacts/islands/island_02/bough-crown-v001'
    out=ROOT/'artifacts/islands/island_02/bough-atlas-v002'
    assert out.resolve()==Path('D:/SeaplaneVR-SourceStorage/island_02/bough-atlas-v002').resolve() and not any(out.iterdir())
    assert Path(bpy.data.filepath).resolve()==(source/'DriftwoodCove_BoughCrown.blend').resolve() and not bpy.data.is_dirty
    manifest=json.loads((source/'manifest.json').read_text())
    assert sha(bpy.data.filepath)==manifest['blend_sha256']
    before={o.name:(len(o.data.vertices),len(o.data.polygons),[list(v) for v in o.matrix_world]) for o in bpy.data.objects}
    image=bpy.data.images['LeafCluster_ALBEDO.png']
    assert list(image.size)==[4096,4096] and image.alpha_mode=='STRAIGHT' and image.colorspace_settings.name=='sRGB'
    data=np.empty(4096*4096*4,np.float32);image.pixels.foreach_get(data);data=data.reshape(4096,4096,4)
    original=data.copy();changed=0
    for y in range(16):
      for x in range(16):
        tile=data[y*256:(y+1)*256,x*256:(x+1)*256]
        valid=tile[:,:,3]>=.9
        if not valid.any():continue
        rgb=tile[:,:,:3].copy();initial=valid.copy()
        for _ in range(16):
          old_valid=valid.copy();old_rgb=rgb.copy()
          for dy,dx in ((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)):
            ys=slice(max(0,dy),min(256,256+dy));xs=slice(max(0,dx),min(256,256+dx))
            sy=slice(max(0,-dy),min(256,256-dy));sx=slice(max(0,-dx),min(256,256-dx))
            take=(~valid[ys,xs])&old_valid[sy,sx]
            rgb[ys,xs][take]=old_rgb[sy,sx][take];valid[ys,xs][take]=True
        fill=(tile[:,:,3]==0)&valid&(~initial)
        tile[:,:,:3][fill]=rgb[fill];changed+=int(fill.sum())
    assert changed>0 and np.array_equal(data[:,:,3],original[:,:,3])
    assert np.array_equal(data[:,:,:3][original[:,:,3]>0],original[:,:,:3][original[:,:,3]>0])
    image.pixels.foreach_set(data.ravel());image.update();image.file_format='PNG'
    image.save(filepath=str(out/'LeafCluster_ALBEDO.png'),save_copy=True)
    # The unchanged normal map is copied exactly, not re-encoded.
    shutil.copyfile(source/'LeafCluster_NORMAL.png',out/'LeafCluster_NORMAL.png')
    for img in bpy.data.images:
      if img.source=='FILE' and img.filepath:
        path=Path(bpy.path.abspath(img.filepath)).resolve()
        if img.name in ('LeafCluster_ALBEDO.png','LeafCluster_NORMAL.png'):path=out/img.name
        img.filepath=str(path);assert path.is_file()
    blend=out/'DriftwoodCove_PaddedBough.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(blend),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty
    assert before=={o.name:(len(o.data.vertices),len(o.data.polygons),[list(v) for v in o.matrix_world]) for o in bpy.data.objects}
    maps=[dict(file=name,sha256=sha(out/name)) for name in ('LeafCluster_ALBEDO.png','LeafCluster_NORMAL.png')]
    result=dict(result='BOUGH_ATLAS_PADDING_SOURCE_SAVED',source_blend_sha256=manifest['blend_sha256'],blend_sha256=sha(blend),
      author_sha256=sha(__file__),changed_transparent_rgb_pixels=changed,alpha_unchanged_in_memory=True,nonzero_alpha_rgb_unchanged_in_memory=True,
      grid=16,padding_pixels=16,maps=maps,geometry_unchanged=True,scope='Transparent RGB edge padding only; native mip/visual qualification pending.')
    write(out/'atlas-manifest.json',result);(out/'authoring-script.py').write_bytes(Path(__file__).read_bytes())
    return result
