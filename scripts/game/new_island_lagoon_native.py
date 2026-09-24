"""Island 02 lagoon inspection and bounded appearance work through serial Unreal MCP."""
from pathlib import Path
import json
import os
import re
import shutil
import traceback

ROOT=Path(__file__).resolve().parents[2]


def inspect(N,out):
    U=N.U;E=U.MaterialEditingLibrary;N.clean_world()
    config=json.loads((ROOT/'scripts/game/new_island_lagoon.json').read_text())
    p=json.loads((ROOT/'scripts/game'/config['terrain_config']).read_text())
    preserved,_=N.preserve_home(p,True)
    records=[];materials={}
    for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
        if 'island_02' not in [str(t) for t in a.tags] and a.get_name() not in ('StaticMeshActor_48','StaticMeshActor_146','StaticMeshActor_147','StaticMeshActor_230','StaticMeshActor_237'):
            continue
        for c in a.get_components_by_class(U.StaticMeshComponent):
            r=N.mesh_record(c)
            if not r:continue
            r.update(actor=a.get_path_name(),label=a.get_actor_label(),hidden=a.is_hidden_ed(),visible=c.get_editor_property('visible'))
            records.append(r)
            for material in c.get_materials():
                if not material:continue
                if material.get_path_name() in materials:continue
                mi=material;chain=[]
                while isinstance(material,U.MaterialInstance):
                    chain.append(material.get_path_name());material=material.get_editor_property('parent')
                nodes=[]
                for node in E.get_material_expressions(material):
                    row=dict(name=node.get_name(),kind=node.get_class().get_name())
                    if isinstance(node,U.MaterialExpressionCustom):row.update(description=str(node.get_editor_property('description')),code=str(node.get_editor_property('code')))
                    if isinstance(node,(U.MaterialExpressionTextureSample,U.MaterialExpressionTextureObject)):
                        tex=node.get_editor_property('texture');row['texture']=tex.get_path_name() if tex else None
                    nodes.append(row)
                outputs={}
                for prop in ('BASE_COLOR','NORMAL','OPACITY','EMISSIVE_COLOR','WORLD_POSITION_OFFSET'):
                    n=E.get_material_property_input_node(material,getattr(U.MaterialProperty,'MP_'+prop));outputs[prop]=n.get_name() if n else None
                materials[mi.get_path_name()]=dict(chain=chain,parent=material.get_path_name(),blend_mode=str(material.get_editor_property('blend_mode')),nodes=nodes,outputs=outputs,
                    scalars={str(n):float(E.get_material_instance_scalar_parameter_value(mi,n)) for n in E.get_scalar_parameter_names(mi)} if isinstance(mi,U.MaterialInstance) else {})
    N.write(out/'actors.json',records);N.write(out/'materials.json',materials)
    N.clean_world()
    return dict(result='LAGOON_INSPECT_PASS',preservation=preserved,components=len(records),materials=list(materials),scope='Read-only actual water and island surface graph inspection')


def surfaces(N,mode,out):
    U=N.U;E=U.MaterialEditingLibrary
    N.clean_world(mode!='SAVE')
    settings=json.loads((ROOT/'scripts/game/new_island_lagoon.json').read_text())
    p=json.loads((ROOT/'scripts/game'/settings['terrain_config']).read_text())
    N.verify_destination(p);N.preserve_home(p,True)
    source=U.load_asset(settings['source_material'])
    previous=json.loads((Path(settings['inspection'])/'materials.json').read_text())[settings['source_material']]
    if source.get_editor_property('parent').get_path_name()!=previous['parent']:raise RuntimeError('Inspected shore source required')
    if mode=='PREVIEW':shutil.copy2(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap',out/'L_IslandJourney_V1-before.umap')
    targets={}
    for role,row in settings['materials'].items():
        path=settings['native_directory']+'/'+row['name']
        mi=U.load_asset(path) if U.EditorAssetLibrary.does_asset_exist(path) else None
        if mi is None and mode=='PREVIEW':
            mi=U.EditorAssetLibrary.duplicate_asset(source.get_path_name(),path)
            if not mi:raise RuntimeError('Lagoon material copy failed')
            for key,value in row['scalars'].items():
                if not E.set_material_instance_scalar_parameter_value(mi,key,value):raise RuntimeError('Unknown shore scalar: '+key)
            U.EditorAssetLibrary.set_metadata_tag(mi,'SeaplaneVR.SourceMaterial',source.get_path_name())
            E.update_material_instance(mi)
            if not U.EditorAssetLibrary.save_loaded_asset(mi,False):raise RuntimeError('Lagoon material save failed')
        if not mi or U.EditorAssetLibrary.get_metadata_tag(mi,'SeaplaneVR.SourceMaterial')!=source.get_path_name() or mi.get_editor_property('parent')!=source.get_editor_property('parent'):
            raise RuntimeError('Lagoon material provenance differs')
        expected=dict(previous['scalars'],**row['scalars'])
        actual={str(k):float(E.get_material_instance_scalar_parameter_value(mi,k)) for k in E.get_scalar_parameter_names(mi)}
        if any(abs(actual.get(k,float('inf'))-v)>1e-5 for k,v in expected.items()) or set(actual)!=set(expected):raise RuntimeError('Lagoon material scalar differs')
        targets[role]=mi
    if settings.get('shore_detail'):
        import runpy
        # Keep the retained island finish when auditing or rebinding lagoon materials.
        # Explicit roles let adjoining substrates share continuous shading at their seam.
        relative=Path(settings['shore_detail'])
        if relative.is_absolute() or '..' in relative.parts or relative.parts[:3]!=('artifacts','islands','island_02'):
            raise RuntimeError('Shore detail must belong to island_02')
        # Versioned source directories can be workspace junctions to the authoring disk.
        detail=ROOT/relative
        roles=settings.get('shore_detail_roles',['sand'])
        if not isinstance(roles,list) or not roles or len(set(roles))!=len(roles) or any(role not in targets for role in roles):
            raise RuntimeError('Declared unique shore detail roles required')
        material=runpy.run_path(str(detail/'retention.py'))['verify_assets'](N)
        for role in roles:targets[role]=material
    local_targets=N.module('new_island_shore_transition_native').targets(N,p,settings)
    records=[]
    for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
        if p['actor_tag'] not in [str(t) for t in a.tags]:continue
        c=a.static_mesh_component
        for i,slot in enumerate(c.static_mesh.get_editor_property('static_materials')):
            name=str(slot.get_editor_property('material_slot_name')).lower()
            matches=[r for r in targets if name.endswith(r)]
            if not matches:continue
            if len(matches)!=1:raise RuntimeError('Ambiguous lagoon role')
            role=matches[0];before=c.get_material(i);target=local_targets.get((c.static_mesh.get_name(),role),targets[role])
            if mode=='PREVIEW':c.set_material(i,target)
            if c.get_material(i)!=target:raise RuntimeError('Lagoon binding missing')
            records.append(dict(actor=a.get_path_name(),slot=i,role=role,before=before.get_path_name(),after=target.get_path_name()))
    if len(records)!=2*(p['terrain']['sectors']+len(p.get('extra_meshes',[])))+1:raise RuntimeError('Exact declared shore/seabed bindings required')
    N.write(out/'shore-bindings.json',records)
    preserved,_=N.preserve_home(p,True)
    if mode in ('SAVE','AUDIT'):
        A=N.module('new_island_art_native');checks=A.surface(N,'SAVE' if mode=='SAVE' else 'AUDIT',out)
        N.clean_world()
        return dict(result='LAGOON_'+mode+'_PASS',preservation=preserved,bindings=len(records),checks=checks,map_sha256=N.sha(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'))
    return dict(result='LAGOON_PREVIEW_UNSAVED',preservation=preserved,bindings=len(records),scope='Actual sand/seabed appearance candidate; shared water and geometry unchanged')


def main(N,mode,run_id):
    if mode not in ('INSPECT','PREVIEW','SAVE','AUDIT') or not re.fullmatch(r'[a-z0-9-]{1,70}',run_id):raise ValueError('Declared lagoon operation required')
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(parents=True,exist_ok=False)
    record=dict(mode='LAGOON_'+mode,pid=os.getpid(),result='FAIL',script_sha256=N.sha(Path(__file__)))
    try:
        record.update(inspect(N,out) if mode=='INSPECT' else surfaces(N,mode,out));N.write(out/'result.json',record);return json.dumps(record)
    except Exception:
        record['error']=traceback.format_exc();N.write(out/'result.json',record);raise
