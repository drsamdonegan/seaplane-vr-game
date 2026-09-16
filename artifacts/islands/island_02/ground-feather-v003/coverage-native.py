"""Bounded slope/boundary soil coverage trial, preserving steep bare limestone."""
from pathlib import Path
import json,os,traceback
HERE=Path(__file__).parent
STATE='_island02_ground_shape_v3'
DEST='/Game/SeaplaneVR/Islands/Island02/GroundCoverage_V1'

def main(N,mode,run_id):
    U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene')
    assert mode in ('PREPARE','APPLY')
    s=getattr(U,STATE,None);assert s and s['pid']==os.getpid() and s['bound'] and s['checked']
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)))
    def observe():return N.module('assign_production_cockpit').observe(U,V)
    try:
        N.clean_world(False);assert N.packages()==s['packages'];V.C.equal(observe(),s['after'],'Exact checked current-shape boundary preview')
        if mode=='PREPARE':
            old=U.load_asset(s['candidate']);origin=old.get_editor_property('parent');sig,graph=W.graph_proof(N,origin);assert sig==s['candidate_signature']
            paths=[DEST+'/'+n for n in ('M_RockyRidge','MI_RockyRidge')];assert not any(U.EditorAssetLibrary.does_asset_exist(p) for p in paths)
            parent=U.EditorAssetLibrary.duplicate_asset(origin.get_path_name(),paths[0]);nodes=[n for n in E.get_material_expressions(parent) if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Ground coverage, tint and tile breakup'];assert len(nodes)==1;node=nodes[0]
            code=str(node.get_editor_property('code'));oldtext='smoothstep(.86,.97,N.z)*smoothstep(2,7,Edge*16)';newtext='smoothstep(.62,.90,N.z)*smoothstep(.65,3.0,Edge*16)';assert code.count(oldtext)==1
            code=code.replace(oldtext,newtext);node.set_editor_property('code',code)
            expected=json.loads(json.dumps(graph).replace(origin.get_path_name(),parent.get_path_name()));target=next(n for n in expected['nodes'] if n['node']==node.get_path_name());target['properties']['code']=code
            candidate_sig,candidate=W.graph_proof(N,parent);V.C.equal(candidate,expected,'Only slope and boundary fade constants change; same noise/textures/lighting')
            errors=E.recompile_material(parent);assert errors is not None and not list(errors);assert U.EditorAssetLibrary.save_loaded_asset(parent,False)
            mi=U.EditorAssetLibrary.duplicate_asset(old.get_path_name(),paths[1]);E.set_material_instance_parent(mi,parent);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
            beforestats=E.get_statistics(origin);afterstats=E.get_statistics(parent);stats={}
            for k in ('num_pixel_shader_instructions','num_vertex_shader_instructions','num_samplers'):
                stats[k]=dict(before=int(beforestats.get_editor_property(k)),after=int(afterstats.get_editor_property(k)))
            assert stats['num_samplers']['before']==stats['num_samplers']['after']
            assert W.graph_proof(N,origin)[0]==sig;V.C.equal(observe(),s['after'],'Unbound material preparation preserves preview')
            after=N.packages();assert all(after.get(k)==v for k,v in s['packages'].items());added=sorted(set(after)-set(s['packages']));assert len(added)==2 and all(k.startswith(DEST.removeprefix('/Game/')+'/') for k in added)
            s.update(coverage_candidate=mi.get_path_name(),coverage_signature=candidate_sig,packages=after)
            N.write(out/'source-graph.json',graph);N.write(out/'candidate-graph.json',candidate)
            r.update(result='GROUND_COVERAGE_PREPARED_UNBOUND',candidate=mi.get_path_name(),signature=candidate_sig,compile_errors=list(errors),statistics=stats,packages={k:after[k] for k in added},intent='Soil fully available below25.8degree slope, fades to zero at51.7degrees. Physical ground edge fades0.65to3m. Vertical limestone and all rock-material faces remain unchanged.')
        else:
            assert s.get('coverage_candidate') and not s.get('coverage_bound');previous=s['candidate'];mi=U.load_asset(s['coverage_candidate'])
            with U.ScopedEditorTransaction('Preview soil on wooded slopes and narrower exposed rock edge'):
                for row in s['actors']:
                    c=U.load_object(None,row['component']);assert c.get_material(2).get_path_name()==previous;c.modify();c.set_material(2,mi)
            s.update(texture_candidate=previous,candidate=s['coverage_candidate'],candidate_signature=s['coverage_signature'],after=observe(),coverage_bound=True,checked=False)
            normalized=json.loads(json.dumps(s['after']).replace(s['candidate'],s['actors'][0]['material']));V.C.equal(normalized,s['before'],'Only17 ground bindings; all822trees and world geometry exact')
            r.update(result='GROUND_COVERAGE_PREVIEW_UNSAVED',ground_slots=17,restore_required=True)
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:r.update(error=traceback.format_exc(),restore_required=True);N.write(out/'result.json',r);raise
