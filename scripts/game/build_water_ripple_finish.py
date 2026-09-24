"""Change only the fine-ripple weight in a copy of the current water instance."""
import unreal as U
E=U.MaterialEditingLibrary
def values(mi):
    return {str(n):float(E.get_material_instance_scalar_parameter_value(mi,n)) for n in E.get_scalar_parameter_names(mi)}
def inspect(p,S,F):
    S.require(len(p['targets'])==1 and p['targets'][0]['component']==p['component'],'Exact single water component')
    mi=U.load_asset(p['source']);parent=mi.get_editor_property('parent');S.require(parent.get_path_name()==p['parent'],'Selected water3 parent')
    scalars=values(mi);S.require(abs(scalars['SparkleAmount']-1.9)<1e-5,'Inspected fine-ripple baseline')
    def ancestors(prop):
        seen=set();todo=[E.get_material_property_input_node(parent,prop)]
        while todo:
            n=todo.pop()
            if n is None or n.get_path_name() in seen:continue
            seen.add(n.get_path_name());todo.extend(E.get_inputs_for_material_expression(parent,n))
        return seen
    parameter=[n for n in E.get_material_expressions(parent) if isinstance(n,U.MaterialExpressionScalarParameter) and str(n.get_editor_property('parameter_name'))=='SparkleAmount'];S.require(len(parameter)==1,'One fine-ripple scalar');path=parameter[0].get_path_name()
    S.require(path in ancestors(U.MaterialProperty.MP_NORMAL) and path not in ancestors(U.MaterialProperty.MP_WORLD_POSITION_OFFSET),'Fine ripple influences normal, not displacement')
    return dict(source=mi.get_path_name(),parent=parent.get_path_name(),scalars=scalars,fine_ripple_parameter=path,displacement_unchanged=True)
def main(p,S,F):
    before=inspect(p,S,F);S.require(not U.EditorAssetLibrary.list_assets(p['destination'],True,False),'Fresh water instance destination');mi=U.EditorAssetLibrary.duplicate_asset(p['source'],p['destination']+'/MI_ShallowWater');S.require(mi,'Copy selected instance')
    E.set_material_instance_scalar_parameter_value(mi,'SparkleAmount',p['sparkle_amount']);E.update_material_instance(mi);after=values(mi);expected=dict(before['scalars']);expected['SparkleAmount']=p['sparkle_amount'];S.require(set(after)==set(expected) and all(abs(after[k]-v)<1e-5 for k,v in expected.items()),'Only fine-ripple weight changed');S.require(mi.get_editor_property('parent').get_path_name()==p['parent'],'Water graph unchanged');S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save candidate instance')
    return dict(material=mi.get_path_name(),before=before,after_scalars=after,scope='Scalar fine-normal weighting only; same compiled parent, optical colour/depth, foam, refraction and displacement.')
