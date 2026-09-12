"""Refine dry beach grain and restore rock-pocket placement after lagoon compaction."""
import unreal as U
E=U.MaterialEditingLibrary


def inspect(p,S,F):
    data=F.module('_cosy_beach_graph','build_water_wavelets_finish.py').inspect(p,S,F)
    rocks=[];trees=[]
    for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
        label=a.get_actor_label()
        if a.is_hidden_ed() or not label.startswith(('EF11_','EF4_Coastal_')):continue
        c=a.get_component_by_class(U.StaticMeshComponent)
        if not c or not c.is_visible():continue
        pos=a.get_actor_location();origin,extent,_=U.SystemLibrary.get_component_bounds(c)
        if label.startswith('EF11_') and origin.z-extent.z<250 and origin.z+extent.z>0:
            rocks.append(dict(actor=a.get_path_name(),label=label,centre=[origin.x,origin.y,origin.z],extent=[extent.x,extent.y,extent.z]))
        if label.startswith('EF4_Coastal_'):trees.append(dict(actor=a.get_path_name(),position=[pos.x,pos.y,pos.z]))
    S.require(len(rocks)>=3,'Current native shore rock contacts');data.update(rocks=rocks,trees=trees)
    return data


def main(p,S,F):
    before=inspect(p,S,F);dest=p['destination'];cfg=p['settings']
    S.require(not U.EditorAssetLibrary.list_assets(dest,True,False),'Fresh beach finish destination')
    mat=U.EditorAssetLibrary.duplicate_asset(p['parent'],dest+'/M_BeachGravel');S.require(mat,'Duplicate current beach parent')
    custom={str(n.get_editor_property('description')):n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionCustom)}
    pocket=custom['Irregular gravel pockets at existing beach rocks'];old=pocket.get_editor_property('code')
    code='''struct Noise {
float h(float2 p){float3 q=frac(float3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return frac((q.x+q.y)*q.z);}
float n(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+1),f.x),f.y);}
};Noise n;
float v=n.n(P.xy/115)*.7+n.n(P.xy/37)*.3;float m=0;
'''
    for rock in before['rocks']:
        x,y,z=rock['centre'];ex,ey,ez=rock['extent'];rx=max(ex,40)+cfg['pocket_border_cm'];ry=max(ey,40)+cfg['pocket_border_cm']
        code+=f'm=max(m,1-smoothstep(.45,1.1,length((P.xy-float2({x},{y}))/float2({rx},{ry}))+(v-.5)*.6));\n'
    code+=f'return float4(m*smoothstep(20,75,P.z)*{cfg["gravel_coverage"]},smoothstep(.25,.75,n.n(P.xy/530)),.90+.16*v,0);'
    pocket.set_editor_property('code',code)
    for desc,oldcode,newcode in [('Gravel at the measured 3m scale','return P.xy/300;',f'return P.xy/{cfg["gravel_tile_cm"]};'),('Rotated second tile','return float2(-P.y,P.x)/300+float2(.37,.71);',f'return float2(-P.y,P.x)/{cfg["gravel_tile_cm"]}+float2(.37,.71);')]:
        n=custom[desc];S.require(n.get_editor_property('code')==oldcode,'Inspected dry gravel tile');n.set_editor_property('code',newcode)
    # These three litter centres preceded both lagoon reductions. Map them onto
    # current tree roots; source textures and submerged response remain intact.
    centres=[]
    for n in E.get_material_expressions(mat):
        if not isinstance(n,U.MaterialExpressionDistance):continue
        for v in E.get_inputs_for_material_expression(mat,n):
            if isinstance(v,U.MaterialExpressionConstant2Vector) and v not in centres:centres.append(v)
    S.require(len(centres)==3,'Three inspected coastal litter roots')
    root_changes=[]
    for n in centres:
        oldxy=[float(n.get_editor_property(k)) for k in ['r','g']]
        mapped=[oldxy[0]*cfg['cumulative_scale'],cfg['anchor_y_cm']+(oldxy[1]-cfg['anchor_y_cm'])*cfg['cumulative_scale']]
        tree=min(before['trees'],key=lambda t:sum((a-b)**2 for a,b in zip(t['position'],mapped)))
        S.require(sum((a-b)**2 for a,b in zip(tree['position'],mapped))<100,'Mapped litter centre agrees with an actual current tree root')
        for k,v in zip(['r','g'],mapped):n.set_editor_property(k,v)
        root_changes.append(dict(previous=oldxy,current=mapped,tree=tree['actor']))
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile beach finish')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save beach parent')
    mi=U.EditorAssetLibrary.duplicate_asset(p['input_material'],dest+'/MI_BeachGravel');E.set_material_instance_parent(mi,mat)
    for key,value in cfg['scalars'].items():
        E.set_material_instance_scalar_parameter_value(mi,key,value)
        S.require(abs(float(E.get_material_instance_scalar_parameter_value(mi,key))-value)<1e-5,'Read back beach parameter '+key)
    E.set_material_instance_vector_parameter_value(mi,'SandTint',U.LinearColor(*cfg['sand_tint'],1));E.update_material_instance(mi)
    S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save beach instance')
    return dict(previous_pockets=old,pockets=code,rocks=before['rocks'],root_changes=root_changes,settings=cfg,compile_errors=list(errors),scope='Dry beach material only. Existing submerged material functions, physical geometry, collision and water preserved.')


def recover(B,profile,run_id):
    """Finish the owned unbound instance after a void setter was misread as false."""
    from pathlib import Path
    import gzip,json,os
    p=B.S.read(profile);out=Path(p['native_evidence_storage_root'])/run_id
    B.S.require(run_id=='cosybeach1-recover-1' and not out.exists() and p['stage']=='INSPECTED','Known first build recovery')
    failed=B.S.read(Path(p['native_evidence_storage_root'])/'cosybeach1-build-1/result.json')
    B.S.require(failed['pid']==os.getpid() and failed['error']=='Set inspected beach parameter SandWorldScale','Exact interrupted instance setup')
    base=Path(p['baseline']);pins=B.S.read(base/'result.json')['packages'];world=json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()))
    B.verify(p,world);packages=B.A.packages();B.S.require(all(packages.get(k)==v for k,v in pins.items()),'Original packages unchanged')
    dest=p['destination'];B.S.require(set(U.EditorAssetLibrary.list_assets(dest,True,False))=={dest+'/M_BeachGravel.M_BeachGravel',dest+'/MI_BeachGravel.MI_BeachGravel'},'Exactly the two owned unbound assets')
    B.S.require(set(B.O.dirty_package_names(U))<={dest+'/MI_BeachGravel'},'Only unfinished instance dirt')
    mat=U.load_asset(dest+'/M_BeachGravel');mi=U.load_asset(dest+'/MI_BeachGravel');B.S.require(mi.get_editor_property('parent')==mat,'Existing new parent binding')
    for key,value in p['settings']['scalars'].items():
        E.set_material_instance_scalar_parameter_value(mi,key,value)
        B.S.require(abs(float(E.get_material_instance_scalar_parameter_value(mi,key))-value)<1e-5,'Read back recovered scalar')
    E.set_material_instance_vector_parameter_value(mi,'SandTint',U.LinearColor(*p['settings']['sand_tint'],1));E.update_material_instance(mi)
    B.S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save owned instance')
    B.S.require(not B.O.dirty_package_names(U),'Recovery leaves clean saved scene')
    p['stage']='BUILT';out.mkdir();B.F.world_file(out/'world-after.json.gz',B.verify(p,world));B.F.write(profile,p)
    r=dict(result='BEACH_INSTANCE_RECOVERY_PASS',pid=os.getpid(),packages=B.A.packages(),scope='Read back and saved the same owned unbound instance; no scene mutation.')
    B.F.write(out/'result.json',r);return json.dumps(dict(result=r['result'],receipt=str(out/'result.json')))
