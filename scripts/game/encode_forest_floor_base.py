"""Blender MCP: preserve the diffuse colour in explicit8-bit sRGB PNG encoding."""
from pathlib import Path
import hashlib,json,struct
import bpy,numpy as np
ROOT=Path(__file__).resolve().parents[2]
def main():
    assert not bpy.data.filepath and not bpy.data.is_dirty
    source=ROOT/'artifacts/environment/forest-floor-source/forest_leaves_03/forest_leaves_03_diff_4k.png'
    out=ROOT/'artifacts/environment/forest-floor-encoding-v1';assert not out.exists();out.mkdir(parents=True)
    image=bpy.data.images.load(str(source));image.colorspace_settings.name='sRGB'
    scene=bpy.context.scene;scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.exposure=0;scene.view_settings.gamma=1;scene.display_settings.display_device='sRGB'
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.render.image_settings.color_depth='8';scene.render.dither_intensity=0
    before=np.empty(len(image.pixels),dtype=np.float32);image.pixels.foreach_get(before)
    target=out/'ForestFloor_Base_sRGB8.png';image.save_render(filepath=str(target),scene=scene)
    restored=bpy.data.images.load(str(target));restored.colorspace_settings.name='sRGB';after=np.empty(len(restored.pixels),dtype=np.float32);restored.pixels.foreach_get(after)
    # Blender exposes the16-bit PNG as decoded linear floats, but8-bit PNG
    # pixels remain encoded sRGB bytes. Compare both in linear space.
    after_rgb=after.reshape(-1,4)[:,:3]
    decoded=np.where(after_rgb<=.04045,after_rgb/12.92,((after_rgb+.055)/1.055)**2.4)
    delta=np.abs(before.reshape(-1,4)[:,:3]-decoded);report=dict(result='ENCODED',source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),output_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),source_ihdr=list(struct.unpack('>IIBBBBB',source.read_bytes()[16:29])),output_ihdr=list(struct.unpack('>IIBBBBB',target.read_bytes()[16:29])),linear_pixel_max_error=float(delta.max()),linear_pixel_mean_error=float(delta.mean()),source_range=[float(before.min()),float(before.max())],output_range=[float(after.min()),float(after.max())],view_transform='Standard / None / exposure0 / gamma1 / sRGB / no dither')
    assert report['output_ihdr'][2]==8
    assert report['linear_pixel_max_error']<.009, 'Colour conversion changed source beyond8-bit linear precision'
    (out/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');return report
