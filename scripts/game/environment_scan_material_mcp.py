"""Official serial MCP tools: scanned limestone PBR material, no scene mutation."""
import json
P=PARAMETERS
ROOT='C:/Users/User/Desktop/seaplane-vr-game/'
DEST=P['destination'];MAT=DEST+'/M_ScannedLimestone'

def ref(path):return {'refPath':path if '.' in path else path+'.'+path.rsplit('/',1)[-1]}
def call(group,op,**args):return execute_tool('editor_toolset.toolsets.'+group+'.'+op,json.dumps(args))
def props(obj,values):assert call('object.ObjectTools','set_properties',instance=obj,values=json.dumps(values))['returnValue']
def node(cls,values):
    n=call('material.MaterialTools','add_expression',material_or_function=ref(MAT),expression_class=ref('/Script/Engine.MaterialExpression'+cls))['returnValue']
    if values:props(n,values)
    return n
def link(src,dst,pin,output=''):call('material.MaterialTools','connect_expressions',from_expression=src,from_output_name=output,to_expression=dst,to_input_name=pin)
def out(n,pin,output=''):call('material.MaterialTools','connect_to_output',expression=n,output_name=output,material_property=pin)

def run():
    assert not call('asset.AssetTools','exists',path=MAT)['returnValue']
    textures={}
    for name,file,settings in [
        ('T_Scan_Base','mountainside_diff_4k.jpg',{'SRGB':True,'CompressionSettings':'TC_Default'}),
        ('T_Scan_Normal','mountainside_nor_dx_4k.png',{'SRGB':False,'CompressionSettings':'TC_Normalmap','bFlipGreenChannel':False}),
        ('T_Scan_Rough','mountainside_rough_4k.png',{'SRGB':False,'CompressionSettings':'TC_Grayscale'})]:
        assert not call('asset.AssetTools','exists',path=DEST+'/'+name)['returnValue']
        assets=call('texture.TextureTools','import_file',folder_path=DEST,asset_name=name,source_file=ROOT+'artifacts/environment/polyhaven-source/mountainside/textures/'+file)['returnValue']
        assert len(assets)==1;textures[name]=assets[0];props(assets[0],settings)
    material=call('material.MaterialTools','create_material',folder_path=DEST,asset_name='M_ScannedLimestone')['returnValue']
    base=node('TextureSampleParameter2D',{'ParameterName':'ScanBase','Texture':textures['T_Scan_Base'],'SamplerType':'SAMPLERTYPE_Color'})
    gray=node('Desaturation',{});amount=node('ScalarParameter',{'ParameterName':'Desaturation','DefaultValue':P['limestone_desaturation']})
    link(base,gray,'','RGB');link(amount,gray,'Fraction')
    tint=node('VectorParameter',{'ParameterName':'LimestoneTint','DefaultValue':dict(zip(['R','G','B','A'],P['limestone_tint']))})
    color=node('Multiply',{});link(gray,color,'A');link(tint,color,'B');out(color,'MP_BaseColor')
    normal=node('TextureSampleParameter2D',{'ParameterName':'ScanNormal','Texture':textures['T_Scan_Normal'],'SamplerType':'SAMPLERTYPE_Normal'});out(normal,'MP_Normal','RGB')
    rough=node('TextureSampleParameter2D',{'ParameterName':'ScanRough','Texture':textures['T_Scan_Rough'],'SamplerType':'SAMPLERTYPE_LinearGrayscale'});out(rough,'MP_Roughness','R')
    spec=node('Constant',{'R':0.25});out(spec,'MP_Specular')
    call('material.MaterialTools','recompile',material_or_function=material)
    assert call('asset.AssetTools','save_assets',asset_paths=[MAT]+[DEST+'/'+name for name in textures])['returnValue']
    return {'result':'SCANNED_LIMESTONE_MATERIAL_SAVED','material':material,'textures':textures,'parameters':P}
