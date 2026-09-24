"""Unreal MCP: continuous bedding phase variation on the inspected V9 graph."""
import unreal as U

E=U.MaterialEditingLibrary


def main(p,S,F):
    dest=p['destination'];source='/Game/SeaplaneVR/Environment/CliffMaterialFinish_V9/M_CliffFront'
    S.require(p['input_material'].startswith('/Game/SeaplaneVR/Environment/CliffMaterialFinish_V9/'),'Inspected V9 source')
    S.require(not U.EditorAssetLibrary.list_assets(dest,True,False),'Fresh material destination')
    mat=U.EditorAssetLibrary.duplicate_asset(source,dest+'/M_CliffFront');S.require(mat,'Duplicate inspected parent')
    nodes={n.get_editor_property('description'):n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionCustom)}
    changes=[]
    for axis,original in [('X','return float2(P.y*sign(N.x),-P.z)/400;'),('Y','return float2(-P.x*sign(N.y),-P.z)/400;')]:
        node=nodes['Four metre vertical '+axis];S.require(node.get_editor_property('code')==original,'Frozen vertical chart')
        code=original.replace('return ','float2 q=').rstrip(';')+';\n'
        code+='float u=q.x+.70*sin(q.y*.31)+.21*sin(q.x*.29+q.y*.41)+.08*sin(q.x*.93-q.y*.17);\n'
        code+='float v=q.y+.035*sin(q.x*.51)+.012*sin(q.x*1.27+q.y*.19);return float2(u,v);'
        node.set_editor_property('code',code);changes.append(dict(axis=axis,old=original,new=code))
    g=F.module('_varied_limestone_graph','build_forest_floor_materials.py').Graph(mat)
    colour=E.get_material_property_input_node(mat,U.MaterialProperty.MP_BASE_COLOR)
    pos=g.node('WorldPosition')
    code='''float weather=0;
for(int octave=0;octave<2;octave++){
 float3 q=P/(octave==0?1400.0:430.0)+float3(19.3,7.1,4.7);
 float3 cell=floor(q),f=frac(q);f=f*f*(3-2*f);float noise=0;
 for(int i=0;i<8;i++){
  float3 corner=float3(i&1,(i>>1)&1,(i>>2)&1);
  float3 w=lerp(1-f,f,corner);
  float h=frac(sin(dot(cell+corner,float3(127.1,311.7,74.7)))*43758.5453);
  noise+=h*w.x*w.y*w.z;
 }
 weather+=(noise-.5)*(octave==0?.20:.08);
}
return C.rgb*(1+weather);'''
    varied=g.custom('Restrained broad limestone weathering',code,dict(C=colour,P=pos),3);g.out(varied,'BASE_COLOR')
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile varied limestone: '+str(errors))
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save varied parent')
    mi=U.AssetToolsHelpers.get_asset_tools().create_asset('MI_CliffFront',dest,U.MaterialInstanceConstant,U.MaterialInstanceConstantFactoryNew())
    S.require(mi,'Create varied instance');E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
    S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save varied instance')
    stats=E.get_statistics(mat)
    return dict(material=mi.get_path_name(),compile_errors=list(errors),charts=changes,weathering='Continuous value noise at14m/4.3m, bounded +/-14%; shared albedo only',same_texture_samples=True,lighting_unchanged=True,geometry_unchanged=True,statistics={k:int(stats.get_editor_property(k)) for k in ['num_vertex_shader_instructions','num_pixel_shader_instructions','num_samplers']})
