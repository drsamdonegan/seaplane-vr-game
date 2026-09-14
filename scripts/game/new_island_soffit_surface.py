"""Inspect the current island surface and version its downward-facing limestone treatment."""
from pathlib import Path
import json,os,re,traceback

def extend(N,parent,settings,row,out):
    U=N.U;E=U.MaterialEditingLibrary;q=settings['soffit_projection'];W=N.module('new_island_water_native')
    for path,digest in q['source_packages'].items():assert N.sha(N.ROOT/path)==digest
    original_signature,original=W.graph_proof(N,parent)
    base=E.get_material_property_input_node(parent,U.MaterialProperty.MP_BASE_COLOR)
    normal=E.get_material_property_input_node(parent,U.MaterialProperty.MP_NORMAL)
    nodes={n.get_name():n for n in E.get_material_expressions(parent)}
    pos=nodes['MaterialExpressionWorldPosition_1'];gn=nodes['MaterialExpressionVertexNormalWS_1']
    assert not parent.get_editor_property('tangent_space_normal')
    G=N.module('build_forest_floor_materials').Graph;g=G(parent)
    mask=g.custom('Island02 soffit downward-only mask',f"return smoothstep({q['downward_fade'][0]},{q['downward_fade'][1]},-N.z);",dict(N=gn),1)
    origin=q['origin_cm'];r=q['rotation_basis'];scale=q['tile_cm']
    uv=g.custom('Island02 soffit physical bed coordinates',f"float2 p=P.xy-float2({origin[0]},{origin[1]});return float2(dot(p,float2({r[0]},{r[1]})),dot(p,float2({r[2]},{r[3]})))/{scale};",dict(P=pos),2)
    width=q['patch_width_uv'];offset=q['crop_offsets']
    phases=[]
    for i in (0,1):
        phases.append(g.custom('Island02 soffit continuous crop '+str(i),f"float cell=floor(Q.x/{width})+{i};float shift=frac(sin(cell*127.1+19.7)*43758.5453);return Q+shift*float2({offset[0]},{offset[1]});",dict(Q=uv),2))
    blend=g.custom('Island02 soffit crop blend',f"float f=frac(Q.x/{width});return f*f*(3-2*f);",dict(Q=uv),1)
    sampled={}
    for role,path in q['textures'].items():
        tex=U.load_asset(path);assert isinstance(tex,U.Texture2D)
        texture=g.node('TextureObject',texture=tex,sampler_type=U.MaterialSamplerType.SAMPLERTYPE_NORMAL if role=='normal' else U.MaterialSamplerType.SAMPLERTYPE_COLOR)
        values=[]
        for i,phase in enumerate(phases):
            sample_inputs=dict(T=texture,UV=phase,Q=uv)
            if q.get('skip_unaffected_samples'):
                sample_inputs['M']=mask
                code='float2 dx=ddx(Q),dy=ddy(Q);[branch] if(M<=0) return float3(0,0,0);float3 c=Texture2DSampleGrad(T,TSampler,UV,dx,dy).rgb;'
            else:code='float3 c=Texture2DSampleGrad(T,TSampler,UV,ddx(Q),ddy(Q)).rgb;'
            code+=('float2 xy=c.rg*2-1;return float3(xy,sqrt(saturate(1-dot(xy,xy))));' if role=='normal' else 'return c;')
            values.append(g.custom('Island02 soffit '+role+' sample '+str(i),code,sample_inputs,3))
        sampled[role]=g.lerp(*values,blend)
    tint=','.join(str(v) for v in q['tint'])
    colour=g.custom('Island02 soffit pale bedded limestone',f"float y=max(dot(C,float3(.2126,.7152,.0722)),.008);return pow(y,{q['albedo_exponent']})*{q['albedo_scale']}*float3({tint});",dict(C=sampled['base']),3)
    detail=g.custom('Island02 soffit world-space bed relief',f"float3 n=normalize(N);float3 u=float3({r[0]},{r[1]},0),v=float3({r[2]},{r[3]},0);float3 d=-(u*T.x+v*T.y);d-=n*dot(d,n);return normalize(n+d*{q['normal_strength']});",dict(N=gn,T=sampled['normal']),3)
    normal_code=('if(M<=0) return A;' if q.get('preserve_unaffected_normal') else '')+'return normalize(lerp(A,B,M));'
    blended_normal=g.custom('Island02 soffit normalized normal blend',normal_code,dict(A=normal,B=detail,M=mask),3)
    g.out(g.lerp(base,colour,mask),'BASE_COLOR');g.out(blended_normal,'NORMAL')
    signature,graph=W.graph_proof(N,parent)
    proof=dict(signature=signature,original_signature=original_signature,original=original,graph=graph,recipe=q,added_nodes=[n.get_path_name() for n in g.nodes])
    N.write(out/(row['parent_name']+'-soffit-proof.json'),proof)

def verify_extension(N,parent,source,settings,row,out):
    q=settings['soffit_projection'];proof=json.loads((Path(q['proof_directory'])/(row['parent_name']+'-soffit-proof.json')).read_text())
    assert proof['recipe']==q
    W=N.module('new_island_water_native');sig,actual=W.graph_proof(N,parent);source_sig,original=W.graph_proof(N,source)
    assert sig==proof['signature'] and source_sig==proof['original_signature'],'Pinned soffit graph or source changed'
    original=json.loads(json.dumps(original).replace(source.get_path_name(),parent.get_path_name()))
    old={n['node']:n for n in original['nodes']};new={n['node']:n for n in actual['nodes']}
    assert all(new[k]==v for k,v in old.items()),'Inherited graph node changed'
    assert set(new)-set(old)==set(proof['added_nodes']),'Undeclared projection nodes'
    assert actual['settings']==original['settings']
    for key,value in original['outputs'].items():
        if key not in ('MP_BASE_COLOR','MP_NORMAL'):assert actual['outputs'][key]==value,'Unrelated material output changed'
    N.write(out/(row['parent_name']+'-projection-verification.json'),dict(result='SOFFIT_PROJECTION_GRAPH_PASS',signature=sig,source_signature=source_sig,added_nodes=len(proof['added_nodes']),scope='Inherited nodes and settings exact; only base colour/normal outputs extended by the declared downward-facing projection. Native pixels and cost are separate.'))

def inspect(N,out):
    U=N.U;E=U.MaterialEditingLibrary;N.clean_world()
    pipeline=json.loads((N.ROOT/'scripts/game/new_island_art_pipeline.json').read_text())
    p=json.loads((N.ROOT/'scripts/game'/pipeline['candidate_config']).read_text())
    N.verify_destination(p);preserved,before=N.preserve_home(p,True)
    settings=json.loads((N.ROOT/'scripts/game/new_island_surfaces.json').read_text())
    parents={};bindings=[];arch=[]
    for actor in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
        if p['actor_tag'] not in [str(t) for t in actor.tags]:continue
        c=actor.static_mesh_component;mesh=c.static_mesh
        for i,slot in enumerate(mesh.get_editor_property('static_materials')):
            role=str(slot.get_editor_property('material_slot_name')).lower()
            material=c.get_material(i)
            if not role.endswith(('rock','ground')):continue
            parent=material.get_editor_property('parent')
            bindings.append(dict(actor=actor.get_path_name(),mesh=mesh.get_path_name(),slot=i,role=role,material=material.get_path_name(),parent=parent.get_path_name()))
            if parent.get_path_name() not in parents:
                sig,graph=N.module('new_island_water_native').graph_proof(N,parent)
                nodes=[]
                for n in E.get_material_expressions(parent):
                    row=dict(name=n.get_name(),kind=n.get_class().get_name(),inputs=[x.get_name() if x else None for x in E.get_inputs_for_material_expression(parent,n)])
                    if isinstance(n,U.MaterialExpressionCustom):row.update(description=str(n.get_editor_property('description')),code=str(n.get_editor_property('code')),pins=[str(x.get_editor_property('input_name')) for x in n.get_editor_property('inputs')])
                    if isinstance(n,(U.MaterialExpressionTextureObject,U.MaterialExpressionTextureSample)):
                        t=n.get_editor_property('texture');row['texture']=t.get_path_name() if t else None
                    nodes.append(row)
                N.write(out/(parent.get_name()+'-graph.json'),graph)
                parents[parent.get_path_name()]=dict(signature=sig,nodes=nodes,base_output=E.get_material_property_input_node(parent,U.MaterialProperty.MP_BASE_COLOR).get_name(),normal_output=E.get_material_property_input_node(parent,U.MaterialProperty.MP_NORMAL).get_name(),tangent_space_normal=parent.get_editor_property('tangent_space_normal'))
            if mesh.get_name()=='SM_Island02_EntranceArch':
                sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
                for section in range(mesh.get_num_sections(0)):
                    if sub.get_lod_material_slot(mesh,0,section)!=i:continue
                    v,t,n,uv=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section)[:4]
                    down=sum(sum(n[t[j+k]].z for k in range(3))/3<-.55 for j in range(0,len(t),3))
                    arch.append(dict(role=role,material=material.get_path_name(),section=section,triangles=len(t)//3,downward_triangles=down))
    assert len(bindings)==34 and len(parents)==2
    N.write(out/'parents.json',parents);N.write(out/'bindings.json',bindings)
    after,world=N.preserve_home(p,True);N.module('make_navigation_scene').C.equal(world,before,'Read-only soffit inspection')
    assert after==preserved;N.clean_world()
    return dict(result='SOFFIT_INSPECT_PASS',preservation=after,arch=arch,parents={k:v['signature'] for k,v in parents.items()})

def rollback(N,out):
    U=N.U;N.clean_world(False)
    terrain=json.loads((N.ROOT/'scripts/game/new_island_massing_v24.json').read_text())
    N.verify_destination(terrain);N.preserve_home(terrain,True)
    saved=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    expected='81664f16dce715cbf4e2841678beaad31a3ae332da46d47e726e9c4368919d8d'
    assert N.sha(saved)==expected,'Only the known saved V24/SurfaceV3 map may be restored'
    dirty=list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())
    assert all(p.get_path_name()==N.MAP for p in dirty),'Unrelated dirty packages require preservation'
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP)
    N.clean_world();assert N.sha(saved)==expected;N.verify_destination(terrain)
    preserved,_=N.preserve_home(terrain,True)
    return dict(result='SOFFIT_CANDIDATE_ROLLED_BACK',preservation=preserved,map_sha256=expected)

def main(N,mode,run_id):
    if mode=='STATE':
        U=N.U;N.clean_world(False)
        dirty=list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())
        return json.dumps(dict(dirty_packages=[p.get_path_name() for p in dirty],map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')))
    assert mode in ('INSPECT','ROLLBACK') and re.fullmatch(r'[a-z0-9-]{1,70}',run_id)
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)))
    try:r.update((inspect if mode=='INSPECT' else rollback)(N,out));N.write(out/'result.json',r);return json.dumps(r)
    except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
