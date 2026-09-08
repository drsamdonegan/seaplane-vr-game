"""Native gravel pockets around inspected shore rocks; existing sand graph stays intact."""
from pathlib import Path
import hashlib,json
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
E=U.MaterialEditingLibrary

def main(p,F):
    G=F.module('_beach_graph','build_forest_floor_materials.py');require=G.require
    source=ROOT/'artifacts/environment/beach-detail-source'
    provenance=json.loads((source/'provenance.json').read_text());dest=p['destination']
    require(not U.EditorAssetLibrary.list_assets(dest,True,False),'Inspect partial beach detail preparation')
    textures={}
    for name,row in provenance['files'].items():
        path=source/name;require(hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256'],'Pinned gravel source differs')
        role={'Diffuse':'Base','nor_dx':'Normal','arm':'ARM'}[row['role']]
        task=U.AssetImportTask();task.filename=str(path);task.destination_path=dest;task.destination_name='T_Gravel_'+role
        task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory()
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);require(len(task.imported_object_paths)==1,'One texture expected')
        t=U.load_asset(task.imported_object_paths[0]);t.set_editor_property('srgb',role=='Base');t.set_editor_property('flip_green_channel',False)
        t.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_BC7 if role=='Base' else U.TextureCompressionSettings.TC_NORMALMAP if role=='Normal' else U.TextureCompressionSettings.TC_MASKS)
        t.set_virtual_texture_streaming(False);U.SystemLibrary.execute_console_command(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),'Editor.AsyncTextureCompilationFinishAll')
        require(U.EditorAssetLibrary.save_loaded_asset(t,False),'Texture save failed');textures[role]=t
    original=U.load_asset(p['material']);mat=U.EditorAssetLibrary.duplicate_asset(original.get_editor_property('parent').get_path_name(),dest+'/M_BeachGravel')
    require(mat and mat.get_editor_property('tangent_space_normal'),'Inspected sand parent required')
    old={k:(E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+k)),E.get_material_property_input_node_output_name(mat,getattr(U.MaterialProperty,'MP_'+k))) for k in ['BASE_COLOR','NORMAL','ROUGHNESS','AMBIENT_OCCLUSION']}
    require(all(v[0] for v in old.values()),'Four original surface outputs required')
    g=G.Graph(mat);pos=g.node('WorldPosition');geom=g.node('VertexNormalWS')
    rocks=json.loads((ROOT/p['rock_receipt']).read_text())['rocks'];pockets=[]
    for row in rocks:
        x,y,z=row['centre_cm'];ex,ey,ez=row['extent_cm']
        if z-ez<250 and z+ez>0:
            pockets.append([x,y,max(ex,70)+140,max(ey,70)+140])
    require(len(pockets)>=3,'Beach rocks required')
    code='''struct FNoise {float h(float2 p){return frac(sin(dot(p,float2(127.1,311.7)))*43758.5453);} float n(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+1),f.x),f.y);}}; FNoise n;
float v=n.n(P.xy/155)*.7+n.n(P.xy/52)*.3;float m=0;
'''
    for x,y,rx,ry in pockets:
        code+=f'm=max(m,1-smoothstep(.55,1.10,length((P.xy-float2({x:.8f},{y:.8f}))/float2({rx:.8f},{ry:.8f}))+(v-.5)*.33));\n'
    code+='return float4(m*smoothstep(20,75,P.z)*'+str(p['gravel_coverage'])+',smoothstep(.25,.75,n.n(P.xy/530)),.90+.16*v,0);'
    field=g.custom('Irregular gravel pockets at existing beach rocks',code,dict(P=pos),4)
    mask=g.node('ComponentMask',r=True,g=False,b=False,a=False);g.link(field,mask,'')
    blend=g.node('ComponentMask',r=False,g=True,b=False,a=False);g.link(field,blend,'')
    uv0=g.custom('Gravel at the measured 3m scale','return P.xy/300;',dict(P=pos),2)
    uv1=g.custom('Rotated second tile','return float2(-P.y,P.x)/300+float2(.37,.71);',dict(P=pos),2)
    samples={}
    for role,t in textures.items():
        samples[role]=[]
        for uv in [uv0,uv1]:
            n=g.node('TextureSample',texture=t,sampler_type=U.MaterialSamplerType.SAMPLERTYPE_COLOR if role=='Base' else U.MaterialSamplerType.SAMPLERTYPE_NORMAL if role=='Normal' else U.MaterialSamplerType.SAMPLERTYPE_MASKS)
            g.link(uv,n,'UVs');samples[role].append(n)
    colour=g.lerp(*samples['Base'],blend,'RGB','RGB')
    tint=g.node('Constant3Vector',constant=U.LinearColor(*p['gravel_tint'],1));tinted=g.node('Multiply');g.link(colour,tinted,'A');g.link(tint,tinted,'B')
    packed=g.lerp(*samples['ARM'],blend,'RGB','RGB')
    rough=g.node('ComponentMask',r=False,g=True,b=False,a=False);g.link(packed,rough,'')
    ao=g.node('ComponentMask',r=True,g=False,b=False,a=False);g.link(packed,ao,'')
    normal=g.custom('Gravel normal in a stable world basis','''float3 t=normalize(lerp(A,float3(B.y,-B.x,B.z),Mix));float3 gn=normalize(N),tx=normalize(float3(gn.z,0,-gn.x)),ty=cross(gn,tx);return normalize(tx*t.x*.65+ty*t.y*.65+gn*max(t.z,.2));''',dict(A=samples['Normal'][0],B=samples['Normal'][1],Mix=blend,N=geom),3)
    old_world=g.node('Transform',transform_source_type=U.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT,transform_type=U.MaterialVectorCoordTransform.TRANSFORM_WORLD)
    g.link(old['NORMAL'][0],old_world,'',old['NORMAL'][1])
    for k,n in [('BASE_COLOR',tinted),('NORMAL',normal),('ROUGHNESS',rough),('AMBIENT_OCCLUSION',ao)]:
        original_node,pin=(old_world,'') if k=='NORMAL' else old[k]
        g.out(g.lerp(original_node,n,mask,pin),k)
    mat.set_editor_property('tangent_space_normal',False)
    errors=E.recompile_material(mat);require(errors is not None and not list(errors),'Gravel shader compile failed: '+str(errors));require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Material save failed')
    mi=U.EditorAssetLibrary.duplicate_asset(original.get_path_name(),dest+'/MI_BeachGravel');require(mi,'Instance copy failed')
    E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Instance save failed')
    stats=E.get_statistics(mat)
    return dict(material=mi.get_path_name(),pockets=pockets,compile_errors=list(errors),added_nodes=len(g.nodes),statistics={k:int(stats.get_editor_property(k)) for k in ['num_vertex_shader_instructions','num_pixel_shader_instructions','num_samplers']})
