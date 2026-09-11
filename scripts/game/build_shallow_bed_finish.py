"""Inspect and refine only the submerged response of the existing coastal ground."""
import unreal as U
E=U.MaterialEditingLibrary

def inspect(p,S,F):
    S.require({r['actor'].rsplit('_',1)[1] for r in p['targets']}=={'216','219','224','230','237'},'Five inspected coastal ground components')
    rows=[]
    for path in p['input_material_mapping']:
        mi=U.load_asset(path);mat=mi.get_editor_property('parent')
        rows.append(dict(material=path,parent=mat.get_path_name(),
            outputs={key:dict(node=E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+key)).get_name(),output=E.get_material_property_input_node_output_name(mat,getattr(U.MaterialProperty,'MP_'+key))) for key in ['BASE_COLOR','NORMAL','ROUGHNESS']},
            custom=[dict(name=n.get_name(),description=n.get_editor_property('description'),code=n.get_editor_property('code')) for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionCustom)]))
    return rows

def refine(p,S,F):
    rows=[];cfg=p['refinement']
    for name in p['input_material_mapping'].values():
        mat=U.load_asset(p['destination']+'/'+name.replace('MI_','M_'));nodes=list(E.get_material_expressions(mat))
        patch=[n for n in nodes if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Irregular submerged mineral beds']
        shade=[n for n in nodes if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Submerged mineral irradiance']
        S.require(len(patch)==len(shade)==1,'Exact existing bed expressions')
        before=patch[0].get_editor_property('code');old=f'float patch=field.n(P.xy/{p["bed"]["patch_cm"]})*.65+field.n(P.xy/{p["bed"]["patch_detail_cm"]})*.35;'
        S.require(old in before,'Original patch field')
        new=f'float2 q=float2(P.x*.83-P.y*.557,P.x*.557+P.y*.83);q+=float2(field.n(P.xy/780+float2(17,31)),field.n(P.xy/970+float2(73,11)))*490;float patch=field.n(q/{p["bed"]["patch_cm"]})*.58+field.n(q/{p["bed"]["patch_detail_cm"]})*.27+field.n(q/31)*.15;'
        after=before.replace(old,new).replace('smoothstep(.38,.66,patch)*wet',f'smoothstep(.15,.85,patch)*wet*{cfg["coverage_gain"]}')
        shade_before=shade[0].get_editor_property('code');shade_after=shade_before.replace(f'G*{p["bed"]["wet_brightness"]}*',f'G*{cfg["wet_brightness"]}*');S.require(shade_after!=shade_before,'Refine mineral brightness')
        patch[0].set_editor_property('code',after);shade[0].set_editor_property('code',shade_after)
        errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile refined mineral layer');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save refined mineral parent')
        rows.append(dict(material=mat.get_path_name(),before=before,after=after,shade_before=shade_before,shade_after=shade_after,compile_errors=list(errors)))
    return rows

def main(p,S,F):
    inspect(p,S,F)
    S.require(not U.EditorAssetLibrary.list_assets(p['destination'],True,False),'Fresh shallow-bed destination')
    G=F.module('_shallow_bed_graph','build_forest_floor_materials.py');rows=[]
    for path,name in p['input_material_mapping'].items():
        original=U.load_asset(path);source=original.get_editor_property('parent')
        mat=U.EditorAssetLibrary.duplicate_asset(source.get_path_name(),p['destination']+'/'+name.replace('MI_','M_'));S.require(mat,'Copy inspected coastal ground')
        old={k:(E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+k)),E.get_material_property_input_node_output_name(mat,getattr(U.MaterialProperty,'MP_'+k))) for k in ['BASE_COLOR','NORMAL','ROUGHNESS']}
        S.require(all(n and not pin for n,pin in old.values()),'Inspected full outputs')
        g=G.Graph(mat);pos=g.node('WorldPosition');normal=g.node('VertexNormalWS');cfg=p['bed']
        field_code='''struct Field {
float h(float2 p){return frac(sin(dot(p,float2(127.1,311.7)))*43758.5453);}
float n(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+1),f.x),f.y);}
};Field field;
float d=max(-P.z,0);
float patch=field.n(P.xy/LARGE)*.65+field.n(P.xy/SMALL)*.35;
float wet=smoothstep(8,65,d)*(1-smoothstep(650,1500,d));
return float2(smoothstep(.38,.66,patch)*wet,smoothstep(.2,.8,field.n(P.xy/530)));'''.replace('LARGE',str(cfg['patch_cm'])).replace('SMALL',str(cfg['patch_detail_cm']))
        field=g.custom('Irregular submerged mineral beds',field_code,dict(P=pos),2)
        mask=g.node('ComponentMask',r=True,g=False,b=False,a=False);g.link(field,mask,'')
        mix=g.node('ComponentMask',r=False,g=True,b=False,a=False);g.link(field,mix,'')
        uvs=[g.custom('Submerged gravel physical tile','return P.xy/'+str(cfg['tile_cm'])+';',dict(P=pos),2),g.custom('Rotated submerged gravel tile','return float2(-P.y,P.x)/'+str(cfg['tile_cm'])+'+float2(.37,.71);',dict(P=pos),2)]
        samples={}
        for key in ['Base','Normal']:
            texture=U.load_asset(p['gravel_textures'][key]);S.require(isinstance(texture,U.Texture2D),'Existing licensed gravel texture')
            samples[key]=[]
            for uv in uvs:
                n=g.node('TextureSample',texture=texture,sampler_type=U.MaterialSamplerType.SAMPLERTYPE_NORMAL if key=='Normal' else U.MaterialSamplerType.SAMPLERTYPE_COLOR);g.link(uv,n,'UVs');samples[key].append(n)
        gravel=g.lerp(*samples['Base'],mix,'RGB','RGB')
        attenuation=','.join(str(v) for v in cfg['attenuation_cm'])
        colour=g.custom('Submerged mineral irradiance',f'return G*{cfg["wet_brightness"]}*exp(-max(-P.z,0)/float3({attenuation}));',dict(G=gravel,P=pos),3)
        mapped=g.custom('Submerged gravel world normal','float3 t=normalize(lerp(A,float3(B.y,-B.x,B.z),Mix));float3 gn=normalize(N),tx=normalize(float3(gn.z,0,-gn.x)),ty=cross(gn,tx);return normalize(tx*t.x*.5+ty*t.y*.5+gn*max(t.z,.2));',dict(A=samples['Normal'][0],B=samples['Normal'][1],Mix=mix,N=normal),3)
        if mat.get_editor_property('tangent_space_normal'):
            transform=g.node('Transform',transform_source_type=U.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD,transform_type=U.MaterialVectorCoordTransform.TRANSFORM_TANGENT);g.link(mapped,transform,'');mapped=transform
        g.out(g.lerp(old['BASE_COLOR'][0],colour,mask),'BASE_COLOR');g.out(g.lerp(old['NORMAL'][0],mapped,mask),'NORMAL')
        S.require(E.get_material_property_input_node(mat,U.MaterialProperty.MP_ROUGHNESS)==old['ROUGHNESS'][0],'Existing roughness preserved')
        errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile submerged mineral layer');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save mineral parent')
        mi=U.EditorAssetLibrary.duplicate_asset(path,p['destination']+'/'+name);S.require(mi,'Copy coastal instance');E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save mineral instance')
        stats=E.get_statistics(mat);rows.append(dict(material=mi.get_path_name(),mask_code=field_code,compile_errors=list(errors),pixel_instructions=int(stats.get_editor_property('num_pixel_shader_instructions')),samplers=int(stats.get_editor_property('num_samplers')),dry_response='Mask exactly zero at and above sea level; original outputs retained',textures=p['gravel_textures']))
    if p.get('refinement'):rows.append(dict(refinement=refine(p,S,F)))
    return rows
