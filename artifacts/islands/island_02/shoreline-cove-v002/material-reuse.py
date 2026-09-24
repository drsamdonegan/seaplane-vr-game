"""Extend the existing submerged mineral blend to the newly lowered inner shoreline."""
from pathlib import Path
import copy,gzip,json,os,runpy,traceback
H=Path(__file__).parent.with_name('shoreline-cove-v001');STATE='_island02_shore_cove_material_v2';PARENT='_island02_shoreline_cove_v1'
DEST='/Game/SeaplaneVR/Islands/Island02/ShorelineCoveTransition_V2'
OLD=runpy.run_path(str(H.with_name('shore-transition-v001')/'native-pilot.py'))['MASK']
NEW=OLD.replace('float area=smoothstep(-7.5,-3,angle)*(1-smoothstep(25.5,29.5,angle))*(1-smoothstep(7000,8000,length(delta)));','float area=(1-smoothstep(9000,11000,length(delta)))*smoothstep(11000,12500,local.y);').replace('smoothstep(25+noise*30,105+noise*25,d)','smoothstep(5+noise*3,25+noise*10,d)').replace('smoothstep(260+noise*50,480+noise*80,d)','smoothstep(800+noise*50,1100+noise*80,d)')

FIT=json.loads((H/'shore-radius-fit-v2.json').read_text());assert FIT['degree']==5 and FIT['max_abs_error_m']<2
COEFF=FIT['coefficients_m']
RADIAL='float2 unitDelta=delta/max(length(delta),1);\nfloat cc=unitDelta.x,ss=unitDelta.y,ck=1,sk=0;\nfloat shoreRadius='+format(COEFF[0]*100,'.12g')+';\n'
for k in range(1,6):
    RADIAL+='float c'+str(k)+'=ck*cc-sk*ss;float s'+str(k)+'=sk*cc+ck*ss;ck=c'+str(k)+';sk=s'+str(k)+';\n'
    RADIAL+='shoreRadius+='+format(COEFF[2*k-1]*100,'.12g')+'*ck+'+format(COEFF[2*k]*100,'.12g')+'*sk;\n'
RADIAL+='area*=smoothstep(-2000,-600,length(delta)-shoreRadius);\n'
NEW=NEW.replace('return area*upper*lower;',RADIAL+'return area*upper*lower;')

def main(N,mode,run_id):
    assert mode in ('INSPECT','APPLY','CHECK','RESTORE')
    U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');R=N.module('probe_production_water')
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    def observe():return N.module('assign_production_cockpit').observe(U,V)
    def equal(a,b,label):V.C.equal(a,b,label)
    def params(mi):return {k:{str(n):R.encode(getattr(E,'get_material_instance_'+k+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+k+'_parameter_names')(mi)} for k in ('scalar','vector','texture')}
    def candidate(kind):return DEST+'/MI_'+kind+'.MI_'+kind
    def expected(world,rows):
        r=copy.deepcopy(world)
        for row in rows:
            c=r['actors'][row['actor']]['components'][row['component']]
            for key in ('materials','override_materials'):
                assert c[key][row['slot']]==row['old'];c[key][row['slot']]=candidate(row['kind'])
        return r
    def proof(kind):
        source=U.load_asset('/Game/SeaplaneVR/Islands/Island02/ShoreTransition_V1/MI_'+kind);oldmat=source.get_editor_property('parent');mi=U.load_asset(candidate(kind));mat=mi.get_editor_property('parent')
        bs,bg=W.graph_proof(N,oldmat);ns,ng=W.graph_proof(N,mat);count=0
        def substitute(v):
            nonlocal count
            if isinstance(v,dict):return {k:substitute(x) for k,x in v.items()}
            if isinstance(v,list):return [substitute(x) for x in v]
            if isinstance(v,str):
                if v==OLD:count+=1;return NEW
                return v.replace(oldmat.get_path_name(),mat.get_path_name())
            return v
        want=substitute(bg);assert count==1;equal(ng,want,'Only the submerged transition field changes')
        equal(params(source),params(mi),'All material instance parameters unchanged')
        return dict(old_graph=bs,new_graph=ns,changed_custom_nodes=count,all_other_graph_fields_exact=True),bg,ng
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)))
    try:
        N.clean_world(False);parent=getattr(U,PARENT,None);assert parent and parent['pid']==os.getpid() and parent.get('depth_preview_after') and not parent.get('water_hidden_after')
        assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')=='44979cc7a4d89646e0f89ff453a65d1c0e23273641f5a79d31f1cadd6477ce50'
        assert N.packages()==parent['packages']
        if mode=='INSPECT':
            assert not getattr(U,STATE,None);equal(observe(),parent['depth_preview_after'],'Owned matching-depth scene before material inspection')
            config=json.loads((N.ROOT/'scripts/game/new_island_shore_transition.json').read_text());facts={};rows=[]
            for kind,row in config['materials'].items():
                source=U.load_asset(row['material']);mat=source.get_editor_property('parent');sig,graph=W.graph_proof(N,mat)
                assert sig==row['graph']['after'];nodes=[n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('code')==OLD];assert len(nodes)==1
                facts[kind]=dict(instance=source.get_path_name(),parent=mat.get_path_name(),signature=sig,field_node=nodes[0].get_name(),parameters=params(source))
            for actor in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
                if not actor.get_actor_label().startswith('Island02_SM_Island02_') or not isinstance(actor,U.StaticMeshActor):continue
                c=actor.static_mesh_component
                for slot,mat in enumerate(c.static_mesh.get_editor_property('static_materials')):
                    role=str(mat.material_slot_name).removeprefix('Island02_')
                    if role not in ('rock','sand','seabed'):continue
                    kind='Limestone' if role=='rock' else 'Sediment';old=c.get_material(slot)
                    allowed=[facts[kind]['instance'],'/Game/SeaplaneVR/Islands/Island02/'+('Surface_V9/MI_Island02_Limestone.MI_Island02_Limestone' if kind=='Limestone' else 'ShoreDetail_V1/MI_ShoreSand.MI_ShoreSand')]
                    assert old.get_path_name() in allowed,(actor.get_actor_label(),slot,old.get_path_name());equal(params(old),facts[kind]['parameters'],'Existing dry instance parameters match the copied source')
                    rows.append(dict(actor=actor.get_path_name(),component=c.get_path_name(),slot=slot,role=role,kind=kind,old=old.get_path_name()))
            assert len(rows)==52
            retained=json.loads((H/'material-prepared-v2.json').read_text())
            prior=json.loads((H/'material-inspection-v2.json').read_text())
            equal(rows,prior['rows'],'Reuse exact previously qualified slots')
            equal(facts,prior['facts'],'Source graph and parameters unchanged')
            for path,digest in retained['packages'].items():assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/path)==digest
            for kind in facts:assert proof(kind)[0]['new_graph']==retained['proofs'][kind]['new_graph']
            s=dict(pid=os.getpid(),before=observe(),packages=N.packages(),rows=rows,facts=facts,proofs=retained['proofs']);setattr(U,STATE,s)
            N.write(out/'bindings.json',rows);N.write(out/'facts.json',facts);N.write(out/'reused-materials.json',dict(facts=facts,rows=rows,old_field=OLD,new_field=NEW,proofs=retained['proofs']))
            r.update(result='SHORE_COVE_MATERIAL_INSPECTED',bindings=len(rows),dry_parameters_exact=True)
        else:
            s=getattr(U,STATE,None);assert s and s['pid']==os.getpid()
            if mode=='PREPARE':
                equal(observe(),s['before'],'Unchanged inspected scene');assert N.packages()==s['packages'] and not U.EditorAssetLibrary.list_assets(DEST,True,False)
                proofs={}
                for kind,fact in s['facts'].items():
                    source=U.load_asset(fact['instance']);oldmat=U.load_asset(fact['parent']);assert W.graph_proof(N,oldmat)[0]==fact['signature']
                    mat=U.EditorAssetLibrary.duplicate_asset(oldmat.get_path_name(),DEST+'/M_'+kind)
                    node=next(n for n in E.get_material_expressions(mat) if n.get_name()==fact['field_node']);assert node.get_editor_property('code')==OLD;node.set_editor_property('code',NEW)
                    errors=E.recompile_material(mat);assert errors is not None and not list(errors);assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
                    mi=U.EditorAssetLibrary.duplicate_asset(source.get_path_name(),DEST+'/MI_'+kind);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
                    facts,before,after=proof(kind);N.write(out/(kind+'-before-graph.json'),before);N.write(out/(kind+'-after-graph.json'),after)
                    stats=E.get_statistics(mat);facts.update(compile_errors=list(errors),pixel_instructions=int(stats.get_editor_property('num_pixel_shader_instructions')),samplers=int(stats.get_editor_property('num_samplers')));proofs[kind]=facts
                after=N.packages();assert all(after.get(k)==v for k,v in s['packages'].items());added=sorted(set(after)-set(s['packages']));assert len(added)==4 and all(k.startswith(DEST.removeprefix('/Game/')+'/') for k in added)
                parent['packages']=after;s['packages']=after;s['proofs']=proofs
                N.write(H/'material-prepared-v2.json',dict(proofs=proofs,packages={k:after[k] for k in added},old_field=OLD,new_field=NEW,retained=False));equal(observe(),s['before'],'Unbound material copies preserve complete preview')
                r.update(result='SHORE_COVE_MATERIAL_PREPARED',new_packages=added,proofs=proofs)
            elif mode=='APPLY':
                equal(observe(),s['before'],'Inspected depth preview before material change');assert not s.get('after')
                for kind in s['facts']:assert proof(kind)[0]['new_graph']==s['proofs'][kind]['new_graph']
                try:
                    with U.ScopedEditorTransaction('Preview continuous submerged mineral shore'):
                        for row in s['rows']:
                            c=U.load_object(None,row['component']);c.modify();c.set_material(row['slot'],U.load_asset(candidate(row['kind'])))
                    equal(observe(),expected(s['before'],s['rows']),'Only52 declared material bindings change')
                    r.update(result='SHORE_COVE_MATERIAL_APPLIED_UNSAVED',bindings=52,restore_required=True)
                finally:s['after']=observe()
            elif mode=='CHECK':
                equal(observe(),s['after'],'Exact owned material preview');equal(observe(),expected(s['before'],s['rows']),'Only declared shore materials differ; geometry,822plants,jetty,water and home exact')
                for kind in s['facts']:assert proof(kind)[0]['new_graph']==s['proofs'][kind]['new_graph']
                r.update(result='SHORE_COVE_MATERIAL_CHECK_PASS',all_geometry_and822plants_exact=True,restore_required=True)
            elif mode in ('HIDE','SHOW'):
                cp=W.recipe()['component'];actor=cp.rsplit('.',1)[0];sea=U.load_object(None,cp)
                if mode=='HIDE':
                    equal(observe(),s['after'],'Owned material preview before hide');assert sea.get_editor_property('visible')
                    sea.set_visibility(False,False);want=copy.deepcopy(s['after']);row=want['actors'][actor]['components'][cp];row['visible']=False;row['observable_render_eligible']=False
                    s['hidden']=observe();equal(s['hidden'],want,'Only water visibility changes');r['result']='SHORE_COVE_MATERIAL_WATER_HIDDEN'
                else:
                    equal(observe(),s['hidden'],'Owned hidden-water preview');sea.set_visibility(True,False);equal(observe(),s['after'],'Water visibility restored');s.pop('hidden');r['result']='SHORE_COVE_MATERIAL_WATER_SHOWN'
            else:
                equal(observe(),s['after'],'Owned material preview before restoration')
                for row in s['rows']:U.load_object(None,row['component']).set_material(row['slot'],U.load_asset(row['old']))
                equal(observe(),s['before'],'Exact matching-depth preview restored');setattr(U,STATE,None);r['result']='SHORE_COVE_MATERIAL_RESTORED'
            assert N.packages()==s['packages']
        (out/'world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode()));N.write(out/'result.json',r);return json.dumps(r)
    except Exception:
        r.update(error=traceback.format_exc(),restore_required=True);N.write(out/'result.json',r);raise
