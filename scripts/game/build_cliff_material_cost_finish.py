"""Inspect and optimize the existing limestone graph through serial Unreal MCP."""
import unreal as U
E=U.MaterialEditingLibrary

def inspect(p,S,F):
    rows=[]
    for path,name in p['input_material_mapping'].items():
        mi=U.load_asset(path);S.require(isinstance(mi,U.MaterialInstanceConstant),'Current limestone instance')
        mat=mi.get_editor_property('parent');nodes=[]
        for n in E.get_material_expressions(mat):
            row=dict(name=n.get_name(),kind=n.get_class().get_name(),inputs=[v.get_name() if v else None for v in E.get_inputs_for_material_expression(mat,n)])
            if isinstance(n,U.MaterialExpressionCustom):row.update(description=str(n.get_editor_property('description')),code=str(n.get_editor_property('code')),pins=[str(v.get_editor_property('input_name')) for v in n.get_editor_property('inputs')])
            if isinstance(n,(U.MaterialExpressionTextureObject,U.MaterialExpressionTextureSample)):
                t=n.get_editor_property('texture');row['texture']=t.get_path_name() if t else None
            nodes.append(row)
        stats=E.get_statistics(mat)
        rows.append(dict(instance=path,parent=mat.get_path_name(),nodes=nodes,pixel_instructions=int(stats.get_editor_property('num_pixel_shader_instructions')),samplers=int(stats.get_editor_property('num_samplers'))))
    return rows

def main(p,S,F):
    S.require(not U.EditorAssetLibrary.list_assets(p['destination'],True,False),'Fresh optimization destination')
    reports=[]
    for path,name in p['input_material_mapping'].items():
        original=U.load_asset(path);source=original.get_editor_property('parent')
        mat=U.EditorAssetLibrary.duplicate_asset(source.get_path_name(),p['destination']+'/M_'+name[3:]);S.require(mat,'Copy inspected limestone')
        nodes=list(E.get_material_expressions(mat))
        selected=[n for n in nodes if isinstance(n,U.MaterialExpressionCustom) and str(n.get_editor_property('description')) in ['Nonperiodic Base','Nonperiodic Normal']]
        S.require(len(selected)==6,'Six inspected nonperiodic projections')
        projection=next(n for n in nodes if isinstance(n,U.MaterialExpressionCustom) and str(n.get_editor_property('description'))=='Projection weights')
        g=F.module('_cliff_cost_graph','build_forest_floor_materials.py').Graph(mat)
        counts={'Nonperiodic Base':0,'Nonperiodic Normal':0};edits=[]
        for n in selected:
            desc=str(n.get_editor_property('description'));axis=counts[desc];counts[desc]+=1
            S.require(str(n.get_editor_property('code'))=='return A.rgb*W.x+B.rgb*W.y+C.rgb*W.z;','Known stochastic blend')
            inputs=list(E.get_inputs_for_material_expression(mat,n));S.require(len(inputs)==4,'Three samples and triangle weights')
            samples=inputs[:3];weight=inputs[3];uv=[]
            S.require(all(isinstance(v,U.MaterialExpressionTextureSample) for v in samples),'Native sampled source maps')
            texture=samples[0].get_editor_property('texture')
            for sample in samples:
                S.require(sample.get_editor_property('texture')==texture,'Same projection texture')
                uv.append(list(E.get_inputs_for_material_expression(mat,sample))[0])
            normal=desc.endswith('Normal')
            tex=g.node('TextureObject',texture=texture,sampler_type=U.MaterialSamplerType.SAMPLERTYPE_NORMAL if normal else U.MaterialSamplerType.SAMPLERTYPE_COLOR)
            connections=dict(T=tex,U0=uv[0],U1=uv[1],U2=uv[2],W=weight,Projection=projection)
            entries=[]
            for key in connections:
                entry=U.CustomInput();entry.set_editor_property('input_name',U.Name(key));entries.append(entry)
            n.set_editor_property('inputs',entries)
            for key,value in connections.items():g.link(value,n,key)
            code='float2 dx0=ddx(U0),dy0=ddy(U0),dx1=ddx(U1),dy1=ddy(U1),dx2=ddx(U2),dy2=ddy(U2);\n'
            code+='[branch] if (Projection.'+'xyz'[axis]+' < '+str(p['projection_cutoff'])+') return float3(0,0,0);\n'
            for index in range(3):
                expression=f'Texture2DSampleGrad(T,TSampler,U{index},dx{index},dy{index})'
                if normal:expression='UnpackNormalMap('+expression+')'
                code+=f'float3 c{index}={expression}.rgb;\n'
            code+='return c0*W.x+c1*W.y+c2*W.z;'
            n.set_editor_property('code',code)
            edits.append(dict(node=n.get_name(),description=desc,axis='xyz'[axis],code=code))
        errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile conditional projection shader')
        S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save optimized parent')
        mi=U.EditorAssetLibrary.duplicate_asset(path,p['destination']+'/'+name);S.require(mi,'Copy existing instance')
        E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save optimized instance')
        stats=E.get_statistics(mat)
        reports.append(dict(instance=mi.get_path_name(),edits=edits,compile_errors=list(errors),pixel_instructions=int(stats.get_editor_property('num_pixel_shader_instructions')),samplers=int(stats.get_editor_property('num_samplers'))))
    return reports
