"""Serial Unreal MCP: inspect and review new-island shoreline material only."""
from pathlib import Path
import json,os,re,traceback,gzip
OUT=Path(__file__).parent
STATE='_island02_shore_detail_v1'

def main(N,mode,run_id):
    if mode in ('SAVE','AUDIT'):
        import runpy
        return runpy.run_path(str(OUT/'retention.py'))['main'](N,mode,run_id)
    if mode.startswith(('MOTION_','COST_')):
        import runpy
        return runpy.run_path(str(OUT/'review.py'))['main'](N,mode,run_id)
    if mode!='INSPECT':
        import runpy
        return runpy.run_path(str(OUT/'operations.py'))['run'](N,mode,run_id)
    assert mode in ('INSPECT',) and re.fullmatch('[a-z0-9-]{1,70}',run_id)
    U=N.U;E=U.MaterialEditingLibrary;q=json.loads((OUT/'config.json').read_text())
    target=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;target.mkdir(exist_ok=False)
    record=dict(mode=mode,pid=os.getpid(),result='FAIL')
    try:
        N.clean_world();p=json.loads((N.ROOT/'artifacts/islands/island_02/massing-v030/runtime-config.json').read_text())
        assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==q['expected_map_sha256']
        assert not getattr(U,STATE,None) and not U.EditorAssetLibrary.list_assets(q['destination'],True,False)
        source=U.load_asset(q['source_material']);assert isinstance(source,U.MaterialInstanceConstant)
        parent=source.get_editor_property('parent');nodes=list(E.get_material_expressions(parent));facts=[]
        for n in nodes:
            row=dict(name=n.get_name(),kind=n.get_class().get_name(),inputs=[x.get_name() if x else None for x in E.get_inputs_for_material_expression(parent,n)])
            for key in ('parameter_name','description','code','texture','r','g','b','a','const_a','const_b'):
                try:
                    value=n.get_editor_property(key);row[key]=value.get_path_name() if isinstance(value,U.Object) else str(value)
                except Exception:pass
            facts.append(row)
        textures={str(k):E.get_material_instance_texture_parameter_value(source,k).get_path_name() for k in E.get_texture_parameter_names(source) if E.get_material_instance_texture_parameter_value(source,k)}
        scalars={str(k):float(E.get_material_instance_scalar_parameter_value(source,k)) for k in E.get_scalar_parameter_names(source)}
        vectors={}
        for key in E.get_vector_parameter_names(source):
            value=E.get_material_instance_vector_parameter_value(source,key);vectors[str(key)]=[value.r,value.g,value.b,value.a]
        bindings=[]
        for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
            if 'island_02' not in [str(t) for t in a.tags]:continue
            for c in a.get_components_by_class(U.StaticMeshComponent):
                for i,material in enumerate(c.get_materials()):
                    if material==source:bindings.append(dict(actor=a.get_path_name(),component=c.get_path_name(),slot=i,material=material.get_path_name(),mesh=c.static_mesh.get_path_name()))
        assert len(bindings)==17
        preserved,world=N.preserve_home(p,True);packages=N.packages()
        observation=dict(parent=parent.get_path_name(),source=source.get_path_name(),textures=textures,scalars=scalars,vectors=vectors,nodes=facts,bindings=bindings)
        N.write(target/'shore-material.json',observation);N.write(target/'packages.json',packages)
        (target/'world.json.gz').write_bytes(gzip.compress(json.dumps(world,separators=(',',':')).encode()))
        setattr(U,STATE,dict(pid=os.getpid(),phase='INSPECTED',world=world,packages=packages,observation=observation,inspection=str(target)))
        record.update(result='SHORE_DETAIL_INSPECTED',preservation=preserved,bindings=len(bindings),source=source.get_path_name(),parent=parent.get_path_name(),textures=textures,scalars=scalars,vectors=vectors)
        N.write(target/'result.json',record);return json.dumps(record)
    except Exception:
        record['error']=traceback.format_exc();N.write(target/'result.json',record);raise
