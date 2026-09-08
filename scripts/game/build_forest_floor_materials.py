"""Prepare unassigned material copies for physical-scale ground and root blending."""
from pathlib import Path
import hashlib,json
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
E=U.MaterialEditingLibrary

def require(v,msg):
    if not v:raise RuntimeError(msg)

class Graph:
    def __init__(self,mat):self.mat=mat;self.nodes=[]
    def node(self,kind,**values):
        n=E.create_material_expression(self.mat,getattr(U,'MaterialExpression'+kind),-1200+(len(self.nodes)%6)*220,1300+(len(self.nodes)//6)*180);self.nodes.append(n)
        for key,value in values.items():n.set_editor_property(key,value)
        return n
    def link(self,a,b,pin,out=''):require(E.connect_material_expressions(a,out,b,pin),'Connect '+pin)
    def custom(self,name,code,inputs,width):
        n=self.node('Custom',description=name,code=code,output_type=getattr(U.CustomMaterialOutputType,'CMOT_FLOAT'+str(width)))
        entries=[]
        for key in inputs:
            entry=U.CustomInput();entry.set_editor_property('input_name',U.Name(key));entries.append(entry)
        n.set_editor_property('inputs',entries)
        for key,value in inputs.items():self.link(value,n,key)
        return n
    def out(self,node,prop,pin=''):require(E.connect_material_property(node,pin,getattr(U.MaterialProperty,'MP_'+prop)),'Output '+prop)
    def lerp(self,a,b,mask,ap='',bp=''):
        n=self.node('LinearInterpolate');self.link(a,n,'A',ap);self.link(b,n,'B',bp);self.link(mask,n,'Alpha');return n

NOISE='''
struct FNoise {
 float h(float2 p) { return frac(sin(dot(p,float2(127.1,311.7)))*43758.5453); }
 float n(float2 p) {float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+1),f.x),f.y);}
}; FNoise field;
float m=field.n(P.xy/1900)*.6+field.n(P.xy/530)*.4;
return float4(smoothstep(.18,.38,m)*smoothstep(.62,.86,N.z),.80+.30*m,smoothstep(.2,.8,field.n(P.xy/400)),0);
'''

def layers(g,p,textures):
    pos=g.node('WorldPosition');normal=g.node('VertexNormalWS')
    field=g.custom('Ground coverage, tint and tile breakup',NOISE,dict(P=pos,N=normal),4)
    uv0=g.custom('Physical 230cm XY mapping','return P.xy/'+str(p['tile_cm'])+';',dict(P=pos),2)
    uv1=g.custom('Rotated offset physical-scale variant','return float2(-P.y,P.x)/'+str(p['tile_cm'])+'*.93+float2(.37,.71);',dict(P=pos),2)
    blend=g.node('ComponentMask',r=False,g=False,b=True,a=False);g.link(field,blend,'')
    samples={}
    for key,texture in textures.items():
        pair=[]
        for uv in [uv0,uv1]:
            n=g.node('TextureSample',texture=texture,sampler_type=U.MaterialSamplerType.SAMPLERTYPE_NORMAL if key=='Normal' else U.MaterialSamplerType.SAMPLERTYPE_COLOR if key=='Base' else U.MaterialSamplerType.SAMPLERTYPE_MASKS)
            g.link(uv,n,'UVs');pair.append(n)
        samples[key]=pair
    tint=g.node('ComponentMask',r=False,g=True,b=False,a=False);g.link(field,tint,'')
    base=g.lerp(*samples['Base'],blend,'RGB','RGB');colour=g.node('Multiply');g.link(base,colour,'A');g.link(tint,colour,'B')
    packed=g.lerp(*samples['ARM'],blend,'RGB','RGB')
    rough=g.node('ComponentMask',r=False,g=True,b=False,a=False);g.link(packed,rough,'')
    ao=g.node('ComponentMask',r=True,g=False,b=False,a=False);g.link(packed,ao,'')
    # Reorient the rotated tangent normal into the original XY projection before
    # blending, then construct a basis from the terrain geometric normal.
    mapped=g.custom('World aligned litter normal','''
float3 t=normalize(lerp(A,float3(B.y,-B.x,B.z),Mix));
float3 gn=normalize(N),tx=normalize(float3(gn.z,0,-gn.x));float3 ty=cross(gn,tx);
return normalize(tx*t.x*.7+ty*t.y*.7+gn*max(t.z,.2));
''',dict(A=samples['Normal'][0],B=samples['Normal'][1],Mix=blend,N=normal),3)
    mask=g.node('ComponentMask',r=True,g=False,b=False,a=False);g.link(field,mask,'')
    return dict(colour=colour,normal=mapped,rough=rough,ao=ao,mask=mask)

def main(p):
    dest=p['destination'];folder=ROOT/'artifacts/environment/forest-floor-source/forest_leaves_03'
    provenance=json.loads((folder/'provenance.json').read_text());textures={};reports=[]
    for name,row in provenance['files'].items():
        path=folder/name;require(hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256'],'Pinned source changed')
        kind={'Diffuse':'Base','nor_gl':'Normal','arm':'ARM'}[row['role']];asset='T_ForestFloor_'+kind
        if kind=='Base' and p.get('colour_encoding')=='8bit sRGB':
            path=ROOT/'artifacts/environment/forest-floor-encoding-v1/ForestFloor_Base_sRGB8.png'
            proof=json.loads((path.parent/'manifest.json').read_text());require(hashlib.sha256(path.read_bytes()).hexdigest()==proof['output_sha256'],'Corrected colour source differs')
        if p.get('repair_prepared_textures'):
            t=U.load_asset(dest+'/'+asset);require(isinstance(t,U.Texture2D),'Inspected prepared texture missing')
            require(t.get_editor_property('srgb')==(kind=='Base') and t.get_editor_property('flip_green_channel')==(kind=='Normal'),'Prepared texture encoding differs')
            textures[kind]=t;reports.append(dict(reused_texture=t.get_path_name()));continue
        require(not U.EditorAssetLibrary.does_asset_exist(dest+'/'+asset),'Inspect partial import')
        task=U.AssetImportTask();task.filename=str(path);task.destination_path=dest;task.destination_name=asset;task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory()
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);require(len(task.imported_object_paths)==1,'One surface map expected');t=U.load_asset(task.imported_object_paths[0])
        t.set_editor_property('srgb',kind=='Base');t.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_BC7 if kind=='Base' else U.TextureCompressionSettings.TC_NORMALMAP if kind=='Normal' else U.TextureCompressionSettings.TC_MASKS);t.set_editor_property('flip_green_channel',kind=='Normal');t.set_virtual_texture_streaming(False)
        U.SystemLibrary.execute_console_command(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),'Editor.AsyncTextureCompilationFinishAll');require(U.EditorAssetLibrary.save_loaded_asset(t,False),'Texture save failed')
        textures[kind]=t;reports.append(dict(texture=t.get_path_name(),size=[t.blueprint_get_size_x(),t.blueprint_get_size_y()],srgb=t.get_editor_property('srgb'),green_flip=t.get_editor_property('flip_green_channel')))
    for name,original in [('M_ForestFloor','/Game/SeaplaneVR/Environment/Materials/M_Rock_Island'),('M_CrownContact','/Game/SeaplaneVR/Environment/CoastalCrown_V1/M_Crown_Trunk')]:
        if name=='M_ForestFloor' and p.get('repair_contact_only'):
            reports.append(dict(reused_material=U.load_asset(dest+'/'+name).get_path_name()));continue
        require(not U.EditorAssetLibrary.does_asset_exist(dest+'/'+name),'Inspect partial material')
        mat=U.EditorAssetLibrary.duplicate_asset(original,dest+'/'+name);require(mat,'Material copy failed')
        old={key:(E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+key)),E.get_material_property_input_node_output_name(mat,getattr(U.MaterialProperty,'MP_'+key))) for key in ['BASE_COLOR','NORMAL','ROUGHNESS','AMBIENT_OCCLUSION']}
        require(mat.get_editor_property('tangent_space_normal') and all(old[key][0] for key in ['BASE_COLOR','NORMAL','ROUGHNESS']),'Inspected tangent material inputs required')
        g=Graph(mat);layer=layers(g,p,textures);mask=layer['mask']
        if name=='M_CrownContact':
            local=g.node('PreSkinnedPosition');interpolated=g.node('VertexInterpolator');g.link(local,interpolated,'')
            mask=g.custom('Contact below original local12cm only','return saturate((12-P.z)/8);',dict(P=interpolated),1)
        old_world=g.node('Transform',transform_source_type=U.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT,transform_type=U.MaterialVectorCoordTransform.TRANSFORM_WORLD);g.link(old['NORMAL'][0],old_world,'',old['NORMAL'][1])
        for key,kind in [('BASE_COLOR','colour'),('NORMAL','normal'),('ROUGHNESS','rough'),('AMBIENT_OCCLUSION','ao')]:
            oldnode,oldpin=(old_world,'') if key=='NORMAL' else old[key]
            if oldnode is None:oldnode=g.node('Constant',r=1);oldpin=''
            g.out(g.lerp(oldnode,layer[kind],mask,oldpin),key)
        mat.set_editor_property('tangent_space_normal',False)
        errors=E.recompile_material(mat);require(errors is not None and not list(errors),'Material compile failed: '+str(errors));require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Material save failed')
        reports.append(dict(material=mat.get_path_name(),compile_errors=list(errors),added_nodes=len(g.nodes)))
    mi=U.EditorAssetLibrary.duplicate_asset('/Game/SeaplaneVR/Environment/Materials/MI_Rock_Island',dest+'/MI_ForestFloor');require(mi,'Material instance copy failed');E.set_material_instance_parent(mi,U.load_asset(dest+'/M_ForestFloor'));E.update_material_instance(mi);require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Material instance save failed')
    return reports
