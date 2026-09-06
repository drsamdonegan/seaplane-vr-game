"""Fixed serial MCP leaf-role palette control; saved sources and complete scene guards."""
from pathlib import Path
import copy, importlib.util, json, os, re, traceback
import unreal as U

ROOT=Path(__file__).resolve().parents[2]
BEGIN='p3-canopy-palette-begin-2'
CREATED='p3-canopy-palette-create-2'
SAVED='p3-canopy-palette-save-1'

def read(path): return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def write(path,value): Path(path).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def receipt(name): return read(ROOT/'gates/mcp'/name/'result.json')

def main(mode,run_id):
    A=module('_palette_assets','scripts/game/instruments/unreal_assets.py')
    N=module('_palette_nav','scripts/game/make_navigation_scene.py')
    O=module('_palette_world','scripts/game/assign_production_cockpit.py')
    W=module('_palette_base','scripts/game/import_dock_wood.py')
    p=read(ROOT/'scripts/game/canopy_palette.json');MAP=p['map'];E=U.MaterialEditingLibrary
    A.require(mode in ('BEGIN','CREATE','APPLY','RESTORE','SAVE','AUDIT','FINISH'),'Unsupported fixed mode')
    A.require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}',run_id or ''),'Fresh safe run required')
    run=ROOT/'gates/mcp'/run_id;A.require(not run.exists(),'Retain prior evidence');run.mkdir(parents=True)
    r={'schema':'canopy-palette-v1','mode':mode,'run_id':run_id,'pid':os.getpid(),'result':'FAIL','mutation_started':False,'whole_game_acceptance':False}
    try:
        A.require(Path(U.Paths.convert_relative_path_to_full(U.Paths.project_dir())).resolve()==(ROOT/'unreal/SeaplaneVR').resolve(),'Wrong project')
        editor=U.get_editor_subsystem(U.LevelEditorSubsystem);A.require(not editor.is_in_play_in_editor(),'Stop PIE first')
        world=N.world(U);A.require(world.get_outermost().get_path_name()==MAP,'Production map required')
        dirty=lambda:sorted({x.get_path_name() for x in list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())})
        A.require(set(dirty())<={MAP},'Unrelated dirty packages')
        sources=[Path(__file__),ROOT/'scripts/game/canopy_palette.json',ROOT/'scripts/game/assign_production_cockpit.py',ROOT/'scripts/game/make_navigation_scene.py',ROOT/'scripts/game/navigation_scene_contract.py',ROOT/'scripts/game/instruments/unreal_assets.py',ROOT/'scripts/game/import_dock_wood.py',ROOT/'scripts/game/dock_wood_profile.py',ROOT/'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py',ROOT/'docs/audits/2026-09-05-navigation-foliage-native-plan/native-contract.json']
        r['sources']={f.relative_to(ROOT).as_posix():A.sha(f) for f in sources}
        before=O.observe(U,N);content=A.files();map_rel=str(Path(MAP[6:]+'.umap'))
        r.update(content_before=content,dirty_before=dirty(),game_view_before=bool(editor.editor_get_game_view()))
        source=U.load_asset(p['source']);A.require(isinstance(source,U.MaterialInstanceConstant),'Source material missing')
        def parameters(m):
            out={'parent':m.get_editor_property('parent').get_path_name(),'base':W.base_property_values(m.get_editor_property('base_property_overrides'))}
            for kind in ('scalar','vector','texture'):
                values={}
                for name in getattr(E,'get_'+kind+'_parameter_names')(m):
                    v=getattr(E,'get_material_instance_'+kind+'_parameter_value')(m,name)
                    values[str(name)]=([float(getattr(v,k)) for k in ('r','g','b','a')] if kind=='vector' else (v.get_path_name() if v else None) if kind=='texture' else float(v))
                out[kind]=values
            return out
        initial_material=parameters(source);r['source_material']=initial_material
        A.require(not any(initial_material['base'][k] for k in W.BASE_OVERRIDE_FLAGS),'Source base overrides enabled')
        components={};slots={}
        plan=read(ROOT/'docs/audits/2026-09-05-navigation-foliage-native-plan/native-contract.json')
        actors=U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors()
        for row in plan['prototypes']:
            owners=[a for a in actors if row['actor_tag_proposed'] in [str(t) for t in a.get_editor_property('tags')]]
            A.require(len(owners)==1,'Unique exact canopy actor required');actor=owners[0]
            cs=actor.get_components_by_class(U.HierarchicalInstancedStaticMeshComponent);A.require(len(cs)==1,'One HISM required');c=cs[0]
            A.require(c.static_mesh.get_path_name()==row['derivative_mesh_proposed'] and c.get_instance_count()==row['instance_count'],'Mesh/count differs')
            A.require(list(c.get_cull_distances())==[0,220000] and c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and not c.is_simulating_physics(),'Culling/collision changed')
            path=c.get_path_name();components[path]=c;rows=[]
            for i,s in enumerate(c.static_mesh.get_editor_property('static_materials')):
                role=str(s.get_editor_property('imported_material_slot_name'))
                A.require(role in row['material_mapping'],'Unknown source material role')
                rows.append({'index':i,'role':role,'original':row['material_mapping'][role],
                    'candidate':p['destination']+'/'+p['roles'][role]+'.'+p['roles'][role] if role in p['roles'] else row['material_mapping'][role],
                    'actual':c.get_material(i).get_path_name()})
            slots[path]={'actor':actor.get_path_name(),'slots':rows}
        A.require(len(components)==21 and sum(c.get_instance_count() for c in components.values())==18367,'Exact canopy scope required')
        r['slots_before']=slots
        base=None
        if mode=='BEGIN':
            A.require(run_id==BEGIN and not dirty() and content[map_rel]==p['baseline_map_sha256'],'Clean exact baseline required')
            N.C.equal(before,read(ROOT/'gates/mcp/p3-canopy-distance-audit-finish-1/after.json'),'Current complete world')
            A.require(all(x['actual']==x['original'] for v in slots.values() for x in v['slots']),'Expected original leaf roles')
            A.require(not U.EditorAssetLibrary.list_assets(p['destination'],True,False),'Candidate destination must be empty')
            write(run/'world.json',before);editor.editor_set_game_view(True)
        else:
            base=receipt(BEGIN);A.require(base['result']=='BEGIN_VERIFIED' and base['sources']==r['sources'],'Frozen successful baseline required')
            N.C.equal(initial_material,base['source_material'],'Source leaf material remains unchanged')
            if mode!='AUDIT':
                active=receipt('p3-canopy-palette-audit-1') if mode=='FINISH' and base['pid']!=os.getpid() else base
                A.require(active['pid']==os.getpid() and active['result'] in ('BEGIN_VERIFIED','AUDIT_VERIFIED'),'Same active control process required')
            if mode=='CREATE':
                A.require(run_id==CREATED and content==base['content_before'] and not dirty(),'Clean original asset baseline required')
                A.require(not U.EditorAssetLibrary.list_assets(p['destination'],True,False),'Retain existing candidates')
                r['mutation_started']=True
                for name,values in p['variants'].items():
                    m=U.EditorAssetLibrary.duplicate_asset(p['source'],p['destination']+'/'+name);A.require(m is not None,'Material duplication failed')
                    for parameter,value in values.items():
                        # UE5.8 MaterialEditingLibrary.cpp:1573 returns false unconditionally.
                        returned=E.set_material_instance_vector_parameter_value(m,parameter,U.LinearColor(*value))
                        actual=E.get_material_instance_vector_parameter_value(m,parameter)
                        N.C.equal([float(getattr(actual,k)) for k in ('r','g','b','a')],value,'Exact native vector setter readback')
                        r.setdefault('native_vector_writes',[]).append({'material':name,'parameter':parameter,'returned':returned,'readback':[float(getattr(actual,k)) for k in ('r','g','b','a')]})
                    E.update_material_instance(m)
                    expected=copy.deepcopy(initial_material);expected['vector'].update(values)
                    N.C.equal(parameters(m),expected,'Only authored leaf colours may change')
                    A.require(U.EditorAssetLibrary.save_loaded_asset(m,False),'Explicit leaf material save failed')
            if mode in ('APPLY','RESTORE'):
                expected_role='original' if mode=='APPLY' else 'candidate';target='candidate' if mode=='APPLY' else 'original'
                A.require(all(x['actual']==x[expected_role] for v in slots.values() for x in v['slots']),'Unexpected current role assignment')
                r['mutation_started']=True
                for path,row in slots.items():
                    for slot in row['slots']:
                        if slot['original']!=slot['candidate']: components[path].set_material(slot['index'],U.load_asset(slot[target]))
            if mode in ('APPLY','RESTORE','SAVE','AUDIT','FINISH'):
                created=receipt(CREATED);A.require(created['result']=='CREATE_VERIFIED','Saved palette assets required')
                r['candidate_materials']={}
                for name,values in p['variants'].items():
                    m=U.load_asset(p['destination']+'/'+name);A.require(m is not None,'Candidate missing')
                    expected=copy.deepcopy(initial_material);expected['vector'].update(values)
                    r['candidate_materials'][name]=parameters(m);N.C.equal(parameters(m),expected,'Candidate parameters/parent/base fields')
            if mode=='SAVE':
                A.require(run_id==SAVED and all(x['actual']==x['candidate'] for v in slots.values() for x in v['slots']),'Complete applied candidate required')
                r['mutation_started']=True;A.require(U.EditorLoadingAndSavingUtils.save_map(world,MAP),'Explicit map save failed')
            if mode=='AUDIT':
                saved=receipt(SAVED);A.require(saved['result']=='SAVE_VERIFIED' and saved['pid']!=os.getpid() and content==saved['content_after'] and not dirty(),'Fresh saved content required')
                A.require(all(x['actual']==x['candidate'] for v in slots.values() for x in v['slots']),'Fresh saved roles differ')
                editor.editor_set_game_view(True)
            if mode=='FINISH':editor.editor_set_game_view(active['game_view_before'])
        after=O.observe(U,N)
        baseline=before if mode=='BEGIN' else read(ROOT/'gates/mcp'/BEGIN/'world.json')
        normalized=copy.deepcopy(after)
        for path,row in slots.items():
            actual=after['actors'][row['actor']]['components'][path];old=baseline['actors'][row['actor']]['components'][path]
            for key in ('materials','override_materials'):
                A.require(key in old and key in actual,'Observed material fields required')
                normalized['actors'][row['actor']]['components'][path][key]=old[key]
        N.C.equal(normalized,baseline,'Entire world outside scoped material arrays')
        r['slots_after']={path:[c.get_material(i).get_path_name() for i in range(c.get_num_materials())] for path,c in components.items()}
        if mode in ('APPLY','SAVE','AUDIT'):
            A.require(all(r['slots_after'][path]==[x['candidate'] for x in row['slots']] for path,row in slots.items()),'Native candidate material readback differs')
        if mode in ('BEGIN','CREATE','RESTORE'):
            A.require(all(r['slots_after'][path]==[x['original'] for x in row['slots']] for path,row in slots.items()),'Original material readback differs')
        if mode=='SAVE':write(run/'world.json',after)
        if mode=='AUDIT':N.C.equal(after,read(ROOT/'gates/mcp'/SAVED/'world.json'),'Entire fresh saved world')
        changed=A.files();allowed={str(Path(p['destination'][6:]+'/'+name+'.uasset')) for name in p['variants']} if mode=='CREATE' else {map_rel} if mode=='SAVE' else set()
        A.require({f:h for f,h in content.items() if f not in allowed}=={f:h for f,h in changed.items() if f not in allowed},'Unrelated Content bytes changed')
        if mode=='CREATE':A.require(set(changed)-set(content)==allowed,'Exactly two new palette assets required')
        A.require(set(dirty())<={MAP} and (mode not in ('CREATE','SAVE','AUDIT') or not dirty()),'Unexpected dirty result')
        A.require(all(A.sha(ROOT/f)==h for f,h in r['sources'].items()),'Source changed during operation')
        A.require(all(list(c.get_cull_distances())==[0,220000] for c in components.values()),'Saved culling fix changed')
        if mode in ('BEGIN','APPLY','AUDIT'):A.require(editor.editor_get_game_view(),'Explicit Game View required')
        r.update(result=mode+'_VERIFIED',content_after=changed,dirty_after=dirty(),game_view_after=bool(editor.editor_get_game_view()))
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    write(run/'result.json',r);A.require(r['result']!='FAIL',r.get('error','Palette failed')+'; '+str(run/'result.json'))
    return json.dumps({k:v for k,v in r.items() if k not in ('sources','content_before','content_after','slots_before','slots_after','candidate_materials','source_material')})
