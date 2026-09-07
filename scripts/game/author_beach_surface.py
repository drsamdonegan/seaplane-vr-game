"""Blender MCP: prepare colour-calibrated scanned coastal sand and its PBR maps."""
from pathlib import Path
import hashlib,json
import bpy,numpy as np
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pixels(image):
    v=np.empty(len(image.pixels),dtype=np.float32);image.pixels.foreach_get(v);return v.reshape(image.size[1],image.size[0],4)
def linear(v):return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
def main():
    p=json.loads((ROOT/'scripts/game/environment_beach_surface.json').read_text(encoding='utf-8'))
    assert not bpy.data.filepath and not bpy.data.is_dirty and set(bpy.data.objects.keys())=={'Camera','Cube','Light'}
    source=ROOT/p['source_maps'];out=ROOT/p['source_directory'];assert not out.exists();out.mkdir(parents=True)
    provenance=json.loads((source/'provenance.json').read_text(encoding='utf-8'));prepared={};facts={}
    for row in provenance['files']:
        f=source/row['file'];assert sha(f)==row['sha256']
        img=bpy.data.images.load(str(f),check_existing=False);img.colorspace_settings.name='Non-Color'
        values=pixels(img);assert img.size[:]==(p['resolution'],p['resolution'])
        if row['role']=='Diffuse':
            rgb=linear(values[:,:,:3])
            median=np.median(rgb[::8,::8,:].reshape(-1,3),axis=0)
            values[:,:,:3]=np.minimum(rgb*(np.asarray(p['sand_linear_median'])/median),p['sand_highlight_limit'])
            facts['source_linear_median']=median.tolist();facts['prepared_linear_median']=np.median(values[::8,::8,:3].reshape(-1,3),axis=0).tolist()
        name={'Diffuse':'T_CoastSand_Base','nor_dx':'T_CoastSand_Normal','arm':'T_CoastSand_ARM'}[row['role']]
        result=bpy.data.images.new(name,width=p['resolution'],height=p['resolution'],alpha=False,float_buffer=True)
        result.colorspace_settings.name='Non-Color'
        encoded=values.copy()
        if row['role']=='Diffuse':encoded[:,:,:3]=np.where(values[:,:,:3]<=.0031308,values[:,:,:3]*12.92,1.055*np.power(values[:,:,:3],1/2.4)-.055)
        result.pixels.foreach_set(encoded.ravel());result.update();result.file_format='PNG';result.filepath_raw=str(out/(name+'.png'));result.save()
        loaded=bpy.data.images.load(result.filepath_raw,check_existing=False);loaded.colorspace_settings.name=result.colorspace_settings.name
        actual=pixels(loaded)
        if row['role']=='Diffuse':actual[:,:,:3]=linear(actual[:,:,:3])
        error=float(np.max(np.abs(actual[:,:,:3]-values[:,:,:3])));assert error<.012,(name,error)
        facts[name]={'size':list(result.size),'roundtrip_max_error':error,'file_encoding':'sRGB' if row['role']=='Diffuse' else 'linear'};prepared[name]=result
        bpy.data.images.remove(loaded);bpy.data.images.remove(img)
        if row['role']=='Diffuse':
            result.source='FILE';result.filepath=str(out/(name+'.png'));result.colorspace_settings.name='sRGB';result.reload()
    # A source material on a measured plane is retained for Blender review/reuse.
    for obj in list(bpy.data.objects):bpy.data.objects.remove(obj,do_unlink=True)
    bpy.ops.mesh.primitive_plane_add(size=p['tile_cm']/100)
    plane=bpy.context.object;plane.name='CoastalSand_3m9_Review'
    mat=bpy.data.materials.new('CoastalSand_Prepared');mat.use_nodes=True;plane.data.materials.append(mat)
    bsdf=mat.node_tree.nodes.get('Principled BSDF');tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=prepared['T_CoastSand_Base']
    mat.node_tree.links.new(tex.outputs['Color'],bsdf.inputs['Base Color']);bsdf.inputs['Roughness'].default_value=p['dry_roughness']
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'BeachSurface.blend'))
    report={'result':'BLENDER_BEACH_SURFACE_SAVED','source_provenance_sha256':sha(source/'provenance.json'),'facts':facts,'files':{f.name:sha(f) for f in out.iterdir() if f.is_file()}}
    (out/'manifest.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');return report
