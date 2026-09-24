"""Read-only current limestone mapping/graph evidence."""
def run(N,mi):
    U=N.U;E=U.MaterialEditingLibrary;P=N.module('probe_production_water');W=N.module('new_island_water_native')
    expected='/Game/SeaplaneVR/Islands/Island02/ShorelineCoveTransition_V2/MI_Limestone.MI_Limestone';assert mi.get_path_name()==expected
    mat=mi.get_editor_property('parent');signature,graph=W.graph_proof(N,mat)
    params={k:{str(n):P.encode(getattr(E,'get_material_instance_'+k+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+k+'_parameter_names')(mi)} for k in ('scalar','vector','texture')}
    return dict(result='CURRENT_LIMESTONE_MAPPING_INSPECTED',instance=mi.get_path_name(),parent=mat.get_path_name(),graph_signature=signature,graph=graph,parameters=params,read_only=True)
