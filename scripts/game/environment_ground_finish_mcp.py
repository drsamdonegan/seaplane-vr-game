"""Import Blender PBR textures and blend ground onto three plateau render meshes via MCP."""
import json

P = PARAMETERS
ROOT = 'C:/Users/User/Desktop/seaplane-vr-game/'
BASE = '/Game/SeaplaneVR/Environment/Materials/'
DEST = '/Game/SeaplaneVR/Environment/Finish_V1'
MAT = DEST + '/M_GroundLitter'
MIC = DEST + '/MI_GroundLitter'
WORLD = '/Game/SeaplaneVR/Maps/L_IslandJourney_V1.L_IslandJourney_V1:PersistentLevel.'

def ref(path):
    return {'refPath': path if '.' in path else path + '.' + path.rsplit('/', 1)[-1]}

def call(group, operation, **args):
    return execute_tool('editor_toolset.toolsets.' + group + '.' + operation, json.dumps(args))

def props(obj, values):
    assert call('object.ObjectTools', 'set_properties', instance=obj, values=json.dumps(values))['returnValue']

def node(cls, values):
    n = call('material.MaterialTools', 'add_expression', material_or_function=ref(MAT),
             expression_class={'refPath':'/Script/Engine.MaterialExpression'+cls})['returnValue']
    if values: props(n, values)
    return n

def connect(src, dst, pin, output=''):
    call('material.MaterialTools', 'connect_expressions', from_expression=src, from_output_name=output,
         to_expression=dst, to_input_name=pin)

def out(n, pin):
    call('material.MaterialTools', 'connect_to_output', expression=n, output_name='', material_property=pin)

def run():
    targets = [ref(WORLD+'StaticMeshActor_'+str(n)+'.StaticMeshComponent0') for n in [238,239,240]]
    before=[]
    for c in targets:
        state=json.loads(call('object.ObjectTools','get_properties',instance=c,
                              properties=['OverrideMaterials','StaticMesh'])['returnValue'])
        assert state['OverrideMaterials']==[ref(BASE+'MI_Rock_Island')]
        before.append(state)
    textures={}
    for name in ['T_GroundLitter_Base','T_GroundLitter_Normal']:
        imported=call('texture.TextureTools','import_file',folder_path=DEST,asset_name=name,
                      source_file=ROOT+P['source_directory']+'/'+name+'.png')['returnValue']
        assert len(imported)==1
        textures[name]=imported[0]
    props(textures['T_GroundLitter_Base'],{'SRGB':True,'CompressionSettings':'TC_Default'})
    props(textures['T_GroundLitter_Normal'],{'SRGB':False,'CompressionSettings':'TC_Normalmap','bFlipGreenChannel':False})
    for src,dst in [('M_Rock_Island',MAT),('MI_Rock_Island',MIC)]:
        assert call('asset.AssetTools','duplicate',path=BASE+src,new_path=dst)['returnValue']
    call('material_instance.MaterialInstanceTools','set_parent',instance=ref(MIC),parent=ref(MAT))
    position=node('WorldPosition',{})
    xy=node('ComponentMask',{'R':True,'G':True,'B':False,'A':False})
    connect(position,xy,'')
    uv=node('Multiply',{'ConstB':1/(P['tile_metres']*100)})
    connect(xy,uv,'A')
    colour=node('TextureSampleParameter2D',{'ParameterName':'GroundBase','Texture':textures['T_GroundLitter_Base'],'SamplerType':'SAMPLERTYPE_Color'})
    normal=node('TextureSampleParameter2D',{'ParameterName':'GroundNormal','Texture':textures['T_GroundLitter_Normal'],'SamplerType':'SAMPLERTYPE_Normal'})
    connect(uv,colour,'UVs');connect(uv,normal,'UVs')
    noise=node('Noise',{'Scale':P['macro_scale_per_cm'],'Quality':1,'Levels':2,'OutputMin':0,'OutputMax':1,
                       'NoiseFunction':'NOISEFUNCTION_GradientTex3D','bTurbulence':False})
    gain=node('Multiply',{'ConstB':P['cover_gain']});connect(noise,gain,'A')
    offset=node('Add',{'ConstB':P['cover_offset']});connect(gain,offset,'A')
    mask=node('Saturate',{});connect(offset,mask,'')
    vertex_normal=node('VertexNormalWS',{})
    nz=node('ComponentMask',{'R':False,'G':False,'B':True,'A':False});connect(vertex_normal,nz,'')
    slopeoffset=node('Add',{'ConstB':-.60});connect(nz,slopeoffset,'A')
    slopegain=node('Multiply',{'ConstB':4.0});connect(slopeoffset,slopegain,'A')
    slope=node('Saturate',{});connect(slopegain,slope,'')
    coverage=node('Multiply',{});connect(mask,coverage,'A');connect(slope,coverage,'B')
    for oldname,newnode,channel,output in [
        ('MaterialExpressionLinearInterpolate_4',colour,'MP_BaseColor','RGB'),
        ('MaterialExpressionMultiply_7',normal,'MP_Normal','RGB')]:
        blend=node('LinearInterpolate',{})
        connect(ref(MAT+'.M_GroundLitter:'+oldname),blend,'A')
        connect(newnode,blend,'B',output);connect(coverage,blend,'Alpha');out(blend,channel)
    rough=node('LinearInterpolate',{'ConstB':P['roughness']})
    connect(ref(MAT+'.M_GroundLitter:MaterialExpressionScalarParameter_13'),rough,'A')
    connect(coverage,rough,'Alpha');out(rough,'MP_Roughness')
    call('material.MaterialTools','recompile',material_or_function=ref(MAT))
    for c in targets: props(c,{'OverrideMaterials':[ref(MIC)]})
    return {'result':'UNSAVED_GROUND_CANDIDATE','before':before,'targets':targets,'textures':textures,
            'parameters':P,'scope':'Three plateau render material slots only; geometry, foliage and collision unchanged'}
