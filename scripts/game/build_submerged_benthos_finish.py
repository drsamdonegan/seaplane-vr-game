"""Give the existing submerged marine detail a consistent wet depth response."""
import unreal as U
E=U.MaterialEditingLibrary
def node(mat,S):
    found=[n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Submerged irradiance and authored vertex colour']
    S.require(len(found)==1,'Exact inspected submerged colour node');return found[0]
def inspect(p,S,F):
    rows=[]
    for src,name in p['input_material_mapping'].items():
        mat=U.load_asset(src);n=node(mat,S);code=str(n.get_editor_property('code'));S.require(code.endswith('float depth=max(-P.z,0);return c*exp(-depth/float3(350,1800,2600));'),'Known existing irradiance')
        rows.append(dict(source=src,candidate=name,code=code,node=n.get_name()))
    return rows
def main(p,S,F):
    S.require(not U.EditorAssetLibrary.list_assets(p['destination'],True,False),'New marine finish destination');rows=[]
    for row in inspect(p,S,F):
        mat=U.EditorAssetLibrary.duplicate_asset(row['source'],p['destination']+'/'+row['candidate']);S.require(mat,'Copy inspected marine material');n=node(mat,S);rock='Shore' in row['candidate'];wet=p['wet_rock'] if rock else p['wet_plant']
        code=row['code'].replace('float depth=max(-P.z,0);return c*exp(-depth/float3(350,1800,2600));',f'float depth=max(-P.z,0);float wet=lerp(1,{wet},smoothstep(0,55,depth));return c*wet*exp(-depth/float3(220,650,1100));')
        S.require(code!=row['code'],'Change only known depth response');n.set_editor_property('code',code);errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Marine shade compile');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Explicit marine material save');rows.append(dict(material=mat.get_path_name(),before=row['code'],after=code,compile_errors=list(errors)))
    return rows
