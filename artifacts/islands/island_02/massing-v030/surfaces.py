"""Preserve the qualified two-material appearance under canonical SurfaceV8 instances."""
from pathlib import Path
import json
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
HERE=Path(__file__).parent
DEST='/Game/SeaplaneVR/Islands/Island02/Surface_V8'
OLD='/Game/SeaplaneVR/Islands/Island02/Surface_V7'
GROUND='/Game/SeaplaneVR/Islands/Island02/GroundFeather_V2/MI_RockyRidge.MI_RockyRidge'
INSPECT=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa03-v30-surface-inspect-1/existing-limestone.json')

def path(folder,name):return folder+'/'+name+'.'+name
def read(p):return json.loads(Path(p).read_text())
def parameters(N,mi):
    E=N.U.MaterialEditingLibrary;R=N.module('probe_production_water')
    return {kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')}

def normalize(data,qualified):
    replacements={path(DEST,'MI_Island02_Limestone'):path(OLD,'MI_Island02_Limestone'),path(DEST,'MI_Island02_RockyRidge'):GROUND if qualified else path(OLD,'MI_Island02_RockyRidge')}
    def visit(value):
        if isinstance(value,str):return replacements.get(value,value)
        if isinstance(value,list):return [visit(x) for x in value]
        if isinstance(value,dict):return {k:visit(v) for k,v in value.items()}
        return value
    return visit(data)

def inspect_sources(N):
    U=N.U;W=N.module('new_island_water_native');old=read(ROOT/'scripts/game/new_island_surfaces_v7.json')
    settings=json.loads(json.dumps(old));settings.update(revision=8,native_directory=DEST,inspection_receipt=str(INSPECT),intent='Qualified V24 outer shoulder ground footprints with GroundFeatherV2, unchanged V6 limestone. Canonical source/native V30; no shader or parameter edits.')
    g=settings['materials']['ground'];g.update(source=GROUND,source_parent_signature='880971b60a3e8a7eb63d1996b82ed10b13aa35a743219507ff7d6d89fb9d7838',source_packages={
        'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/GroundFeather_V2/MI_RockyRidge.uasset':'39aa49fcf34c9ff77cf0c076b82c7a3300cd116758fdd7b0bbc2ecdc67fcd670',
        'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/GroundFeather_V2/M_RockyRidge.uasset':'0cc96907cfe4b77d86a477917657229026fb15d1b31e3236c7d268ab5a1097b9',
        'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/GroundFeather_V2/T_GroundBoundaryDistance.uasset':'b3d29d35578d26665f08516aacb1a644747be13355a6c6e074a36294e90b1d07'})
    rows=[]
    for role,row in settings['materials'].items():
        for relative,digest in row['source_packages'].items():assert N.sha(ROOT/relative)==digest
        mi=U.load_asset(row['source']);assert isinstance(mi,U.MaterialInstanceConstant)
        parent=mi.get_editor_property('parent');signature,graph=W.graph_proof(N,parent);assert signature==row['source_parent_signature']
        rows.append(dict(role=role,instance=mi.get_path_name(),parent=parent.get_path_name(),source_parent_signature=signature,parameters=parameters(N,mi)))
    return settings,rows

def verify_ready(N):
    U=N.U;settings,rows=inspect_sources(N)
    assert settings==read(HERE/'surface-config.json') and rows==read(INSPECT)
    for row in rows:
        p=settings['materials'][row['role']];mi=U.load_asset(DEST+'/'+p['name'])
        assert mi and mi.get_editor_property('parent').get_path_name()==row['parent']
        assert U.EditorAssetLibrary.get_metadata_tag(mi,'SeaplaneVR.SourceMaterial')==row['instance']
        assert parameters(N,mi)==row['parameters']
    return settings

def bind(N):
    U=N.U;settings=verify_ready(N);count=0
    for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
        if not a.get_actor_label().startswith('Island02_SM_Island02_') or not isinstance(a,U.StaticMeshActor):continue
        c=a.static_mesh_component
        for i,slot in enumerate(c.static_mesh.get_editor_property('static_materials')):
            name=str(slot.get_editor_property('material_slot_name')).lower()
            for role,row in settings['materials'].items():
                if not name.endswith(role):continue
                assert c.get_material(i).get_path_name()==path(OLD,row['name'])
                c.set_material(i,U.load_asset(DEST+'/'+row['name']));assert c.get_material(i).get_path_name()==path(DEST,row['name']);count+=1
    assert count==34

def main(N,mode,out):
    U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit')
    N.clean_world();before=N.packages();world=O.observe(U,V);settings,rows=inspect_sources(N)
    if mode=='SURFACE_INSPECT':
        assert out/'existing-limestone.json'==INSPECT and not (HERE/'surface-config.json').exists()
        N.write(INSPECT,rows);N.write(HERE/'surface-config.json',settings)
    else:
        assert mode=='SURFACE_PREPARE' and settings==read(HERE/'surface-config.json') and rows==read(INSPECT)
        for row in rows:
            target=DEST+'/'+settings['materials'][row['role']]['name'];assert not U.EditorAssetLibrary.does_asset_exist(target)
            mi=U.EditorAssetLibrary.duplicate_asset(row['instance'],target);assert mi
            U.EditorAssetLibrary.set_metadata_tag(mi,'SeaplaneVR.IslandId','island_02');U.EditorAssetLibrary.set_metadata_tag(mi,'SeaplaneVR.SourceMaterial',row['instance'])
            U.MaterialEditingLibrary.update_material_instance(mi)
            assert mi.get_editor_property('parent').get_path_name()==row['parent'] and parameters(N,mi)==row['parameters']
            assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
        verify_ready(N)
    N.clean_world();after=N.packages();V.C.equal(O.observe(U,V),world,'Surface asset preparation leaves world unchanged')
    assert all(after.get(k)==v for k,v in before.items())
    added=sorted(set(after)-set(before));assert (not added if mode=='SURFACE_INSPECT' else len(added)==2 and all(k.startswith(DEST[6:]+'/') for k in added))
    return dict(result=mode+'_PASS',new_packages=added,unchanged_source_parameters=True,source_graphs_verified=True)
