"""Versioned local caustic projection; original sunlight and home formula remain intact."""
from pathlib import Path
import json,gzip,math
H=Path(__file__).parent
DEST='/Game/SeaplaneVR/Islands/Island02/LagoonWater_V1Trial'
MAT=DEST+'/M_LagoonCaustics01'
STUDY=DEST+'/L_Island02LagoonWater01'

def light_state(U,path):
    c=U.find_object(None,path);assert c
    m=c.get_editor_property('light_function_material');scale=c.get_editor_property('light_function_scale');d=c.get_forward_vector()
    return dict(material=m.get_path_name() if m else None,scale=[scale.x,scale.y,scale.z],disabled_brightness=c.get_editor_property('disabled_brightness'),fade_distance=c.get_editor_property('light_function_fade_distance'),direction=[d.x,d.y,d.z])

def main(N,s,mode,out,oldstudy):
    U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');observe=lambda:O.observe(U,V);content=N.ROOT/'unreal/SeaplaneVR/Content';old=json.loads((H/'light-inspection.json').read_text())['lights'][0];source=U.load_asset(old['material']);component=s['sun_component'];baseline={k:old[k] for k in ('material','scale','disabled_brightness','fade_distance','direction')}
    def saved_assets():
        rows={p.relative_to(content).as_posix():N.sha(p) for p in (content/DEST[6:]).glob('*.uasset')};assert len(rows)==1;return rows
    def graph_check(parent,proof):
        sig,g=W.graph_proof(N,parent);expected=json.loads(json.dumps(proof['original']).replace(source.get_path_name(),parent.get_path_name()))
        node=next(n for n in expected['nodes'] if n['node'].endswith(':MaterialExpressionCustom_0'));node['properties']['code']=proof['code']
        V.C.equal(g,expected,'Only observed caustic code changed; nodes, outputs, settings exact')
        assert W.graph_proof(N,source)[0]==old['signature']
        assert parent.get_editor_property('material_domain')==source.get_editor_property('material_domain')==U.MaterialDomain.MD_LIGHT_FUNCTION
        return sig,g
    if mode=='PREPARE':
        assert not s.get('applied');assert not U.EditorAssetLibrary.list_assets(DEST,True,False),'Fresh candidate required';V.C.equal(light_state(U,component),baseline,'Inspected sunlight')
        sig,original=W.graph_proof(N,source);assert sig==old['signature']
        direction=old['direction'];assert direction[2]<-.1
        # Trace from each receiver to the water surface along the refracted sun ray.
        eta=1/1.333;xy=[direction[0]*eta,direction[1]*eta];z=math.sqrt(1-xy[0]**2-xy[1]**2);slope=[x/z for x in xy]
        oldcode=next(n['properties']['code'] for n in original['nodes'] if n['node'].endswith(':MaterialExpressionCustom_0'));line='float2 q=P.xy/240.0;';assert oldcode.count(line)==1
        replacement=f'''float islandMask=1-smoothstep(26000.0,33000.0,length(P.xy-float2(243669.6,324892.8)));
float2 surfaceEntry=P.xy-depth*float2({slope[0]:.12f},{slope[1]:.12f})*islandMask;
float2 q=surfaceEntry/240.0;'''
        code=oldcode.replace(line,replacement);parent=U.EditorAssetLibrary.duplicate_asset(source.get_path_name(),MAT);assert parent
        node=next(n for n in E.get_material_expressions(parent) if n.get_name()=='MaterialExpressionCustom_0');assert node.get_editor_property('code')==oldcode;node.set_editor_property('code',code)
        proof=dict(original=original,source_signature=sig,code=code,recipe=dict(water_ior=1.333,sun_direction=direction,refracted_slope=slope,centre_cm=[243669.6,324892.8],mask_radius_cm=[26000,33000],scope='Change P.xy sampling to the ray entry point only near island_02. No added texture reads. Source remains exact outside radius330m. Fixed sun direction must be resynchronized if that light rotates.'))
        newsig,g=graph_check(parent,proof);errors=E.recompile_material(parent);assert errors is not None and not list(errors),str(errors);assert U.EditorAssetLibrary.save_loaded_asset(parent,False)
        stats=E.get_statistics(parent);proof.update(signature=newsig,graph=g,compile_errors=list(errors),pixel_instructions=stats.get_editor_property('num_pixel_shader_instructions'),samplers=stats.get_editor_property('num_samplers'));N.write(H/'material-proof.json',proof);N.write(H/'native-packages.json',dict(packages=saved_assets(),assigned=False));V.C.equal(observe(),s['before'],'Preparation preserves world');V.C.equal(light_state(U,component),baseline,'Preparation preserves sun');return dict(result='LAGOON_WATER1_CAUSTICS_PREPARED',signature=newsig)
    proof=json.loads((H/'material-proof.json').read_text());parent=U.load_asset(MAT);assert graph_check(parent,proof)[0]==proof['signature'];expected=dict(baseline,material=parent.get_path_name())
    if mode=='APPLY':
        assert not s.get('applied');V.C.equal(light_state(U,component),baseline,'Original light before apply');c=U.find_object(None,component);assert c;c.modify();c.set_light_function_material(parent)
        V.C.equal(light_state(U,component),expected,'Only caustic binding changed');V.C.equal(observe(),s['before'],'All general observed world fields unchanged');s.update(applied=True,light_after=expected);return dict(result='LAGOON_WATER1_LOCAL_CAUSTICS_APPLIED',all_other_observed_fields_exact=True)
    if mode=='SAVE':
        assert s['applied'];review=json.loads((H/'visual-review.json').read_text());assert review['decision']=='retain_working_revision' and review['material_signature']==proof['signature'];V.C.equal(light_state(U,component),expected,'Reviewed caustic binding');V.C.equal(observe(),s['after'],'Reviewed whole world');assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages();assert not U.EditorAssetLibrary.does_asset_exist(STUDY)
        world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world();assert U.EditorLoadingAndSavingUtils.save_map(world,STUDY);assert U.EditorLoadingAndSavingUtils.load_map(STUDY)
        actual=observe();normalized=json.loads(json.dumps(actual).replace(STUDY,oldstudy['map']).replace('.L_Island02LagoonWater01:', '.L_Island02Limestone01:'));V.C.equal(normalized,s['after'],'Saved reopened map exact');newcomponent=component.replace(oldstudy['map'],STUDY).replace('.L_Island02Limestone01:', '.L_Island02LagoonWater01:');V.C.equal(light_state(U,newcomponent),expected,'Saved reopened caustic binding exact')
        packages=saved_assets();key=STUDY[6:]+'.umap';packages[key]=N.sha(content/key);(H/'study-world.json.gz').write_bytes(gzip.compress(json.dumps(actual).encode()));N.write(H/'native-packages.json',dict(packages=packages,assigned=True));record=dict(result='LAGOON_WATER1_WORKING_MAP_SAVED_REOPENED',map=STUDY,map_sha256=packages[key],source_sha256=oldstudy['source_sha256'],prior_map=oldstudy['map'],retained_packages=packages,material_signature=proof['signature'],all_saved_world_exact=True,production_promoted=False,whole_goal_accepted=False);N.write(H/'study-manifest.json',record)
        assert U.EditorLoadingAndSavingUtils.load_map(oldstudy['map']);V.C.equal(observe(),s['before'],'Prior saved map restored');V.C.equal(light_state(U,component),baseline,'Prior caustic binding restored');s.update(after=s['before'],applied=False,light_after=baseline);return record
    if mode=='REOPEN':
        assert not s.get('applied');record=json.loads((H/'study-manifest.json').read_text())
        for key,digest in record['retained_packages'].items():assert N.sha(content/key)==digest,key
        assert U.EditorLoadingAndSavingUtils.load_map(STUDY);actual=observe();V.C.equal(actual,json.loads(gzip.decompress((H/'study-world.json.gz').read_bytes())),'Saved exact world');s.update(active_map=STUDY,after=actual,applied=True,light_after=expected,sun_component=component.replace(oldstudy['map'],STUDY).replace('.L_Island02Limestone01:', '.L_Island02LagoonWater01:'),water_component=s['water_component'].replace(oldstudy['map'],STUDY).replace('.L_Island02Limestone01:', '.L_Island02LagoonWater01:'));V.C.equal(light_state(U,s['sun_component']),expected,'Reopened exact sun');return dict(result='LAGOON_WATER1_SAVED_REOPENED',map=STUDY)
    if mode=='RESTORE':
        assert U.EditorLoadingAndSavingUtils.load_map(oldstudy['map']);V.C.equal(observe(),s['before'],'Limestone01 restored');component=old['component'];V.C.equal(light_state(U,component),baseline,'Baseline sun restored');s.update(active_map=oldstudy['map'],after=s['before'],applied=False,light_after=baseline,sun_component=component,water_component=s['water_component'].replace(STUDY,oldstudy['map']).replace('.L_Island02LagoonWater01:', '.L_Island02Limestone01:'));return dict(result='LAGOON_WATER1_BASELINE_RESTORED')
    raise ValueError(mode)
