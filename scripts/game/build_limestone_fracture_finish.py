"""Refine inspected limestone fracture scale while retaining depth and roof graphs."""
import unreal as U
E=U.MaterialEditingLibrary


def graph(mi):
    return mi.get_editor_property('parent')


def changes(mat,p,S):
    edits=[]
    for n in E.get_material_expressions(mat):
        if not isinstance(n,U.MaterialExpressionCustom):continue
        description=str(n.get_editor_property('description'));old=str(n.get_editor_property('code'));new=old
        if description.startswith('Shared bed height '):
            S.require(old.count('/400')==2,'Known four metre limestone chart')
            new=old.replace('/400','/'+str(p['tile_cm']))
        elif description=='Weathered stone and surviving stratified faces':
            S.require('return .18+.54*smoothstep(.22,.78,m);' in old,'Known weathered coverage')
            new=old.replace('return .18+.54*smoothstep(.22,.78,m);','return .52+.34*smoothstep(.22,.78,m);')
        elif description=='Restrained world-space limestone normal':
            S.require('normalize(n+d*.5)' in old,'Known bedding normal response')
            new=old.replace('normalize(n+d*.5)','normalize(n+d*.8)')
        elif description=='Pale stone and broad weathering':
            S.require('pow(y,.65)*.82' in old,'Known limestone tonal response')
            new=old.replace('pow(y,.65)*.82','pow(y,.78)*.90')
        if new!=old:edits.append(dict(node=n,description=description,before=old,after=new))
    S.require(len(edits)==5,'Exactly two charts, coverage, normal and albedo edits')
    return edits


def inspect(p,S,F):
    rows=[]
    for path,name in p['input_material_mapping'].items():
        mi=U.load_asset(path);S.require(isinstance(mi,U.MaterialInstanceConstant),'Current limestone instance')
        mat=graph(mi);S.require(not mat.get_editor_property('tangent_space_normal'),'World-space normal parent')
        edits=changes(mat,p,S)
        rows.append(dict(instance=mi.get_path_name(),parent=mat.get_path_name(),destination=name,
                         edits=[{k:v for k,v in row.items() if k!='node'} for row in edits]))
    return rows


def main(p,S,F):
    S.require(not U.EditorAssetLibrary.list_assets(p['destination'],True,False),'Fresh fracture material destination')
    rows=[]
    for path,name in p['input_material_mapping'].items():
        original=U.load_asset(path);mat=U.EditorAssetLibrary.duplicate_asset(graph(original).get_path_name(),p['destination']+'/M_'+name[3:])
        S.require(mat,'Copy inspected parent with underwater/roof/litter response')
        edits=changes(mat,p,S)
        for row in edits:row['node'].set_editor_property('code',row['after'])
        errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile refined fracture shader')
        S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save refined parent')
        mi=U.EditorAssetLibrary.duplicate_asset(path,p['destination']+'/'+name);S.require(mi,'Copy original instance overrides')
        E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
        S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save refined instance')
        stats=E.get_statistics(mat)
        rows.append(dict(instance=mi.get_path_name(),compile_errors=list(errors),edits=[{k:v for k,v in row.items() if k!='node'} for row in edits],
                         pixel_instructions=int(stats.get_editor_property('num_pixel_shader_instructions')),samplers=int(stats.get_editor_property('num_samplers'))))
    return rows
