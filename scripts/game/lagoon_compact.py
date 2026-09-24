"""MCP-only coherent cove footprint review, with fixed-scale gameplay and rollback."""
from pathlib import Path
import copy,gzip,importlib.util,json,os,re,traceback,math
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_compact_shared',ROOT/'scripts/game/cliff_structure_native.py')
B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
A,S,N,O,F=B.A,B.S,B.N,B.O,B.F
PROFILE=ROOT/'scripts/game/lagoon_compact.json'
P=B.module('_compact_probe','probe_journey_spawn.py')

def read_world(p):return json.loads(gzip.decompress((ROOT/p['baseline']/'world-after.json.gz').read_bytes()))
def write(path,value):path.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
def scales(p):return p.get('scale_xy',[p['horizontal_scale']]*2)
def row_scales(p,row):return p.get('terrain_scale_overrides',{}).get(row['actor'],scales(p))
def point(p,v):return [p['anchor_cm'][i]+(v[i]-p['anchor_cm'][i])*scales(p)[i] if i<2 else v[i] for i in range(3)]
def transform(v):
    t=U.Transform();t.translation=U.Vector(*v[:3]);t.rotation=U.Quat(*v[3:7]);t.scale3d=U.Vector(*v[7:10]);return t
def active(a,c):return not a['hidden'] and (c.get('observable_render_eligible') or 'NO_COLLISION' not in str(c.get('collision_enabled','NO_COLLISION')))
def role(a,c,p=None):
    if not c.get('mesh') or not active(a,c):return None
    name=c['mesh'].split('.')[-1]
    if p and p.get('revision',1)>1:
        if 'instance_local_transforms' in c:return 'instances'
        if 'Dock_' in name or 'Pier_' in name or re.fullmatch(r'NavRuntime_(?:COL[QV]_)?SM_NAV_Support_[0-3]_[LR]',a['label']):return 'gameplay'
        if a['label'].startswith(('EF4_Coastal_','EF11_')):return 'prop'
        if a['class'].endswith('StaticMeshActor') and a['label'].startswith(('NavRuntime_','LightingSector_','SM_Cliff','SM_ContinuousCliff')):return 'terrain'
        S.require(a['label'] in ['GEN_Sea','GEN_DeepOcean','SkyDome'],'Unclassified active surface '+a['label'])
        return None
    if any(x in name for x in ['Dock_','Pier_','Support_']):return 'gameplay'
    if a['label'].startswith(('NavRuntime_','LightingSector_')) and a['class'].endswith('StaticMeshActor') or name=='SM_CliffStructure_02A':return 'terrain'
    if 'instance_local_transforms' in c:return 'instances'
    if a['label'].startswith(('EF4_Coastal_','EF11_')):return 'prop'
    return None

def inspect(p,before):
    rows=[]
    for ap,a in before['actors'].items():
        if a['label'] in ['NavRuntime_JourneyAircraft','NavRuntime_Gangway','PlayerStart_Island','Recovery_Shore']:
            rows.append(dict(actor=ap,component=next(iter(a['components'])),kind='gameplay',label=a['label']));continue
        for cp,c in a['components'].items():
            kind=role(a,c,p)
            if not kind:continue
            obj=U.load_object(None,cp);origin,extent,_=U.SystemLibrary.get_component_bounds(obj)
            row=dict(actor=ap,component=cp,kind=kind,label=a['label'],mesh=c['mesh'],bounds_cm=[[v-e for v,e in zip(P.xyz(origin),P.xyz(extent))],[v+e for v,e in zip(P.xyz(origin),P.xyz(extent))]])
            if kind=='terrain':S.require(a['transform'][3:7]==[0,0,0,1] and c['attach_parent'] is None,'World-axis terrain required')
            if kind=='instances':
                S.require(c['world_transform']==[0,0,0,0,0,0,1,1,1,1],'World-space authored roots required');row['instances']=len(c['instance_local_transforms'])
            rows.append(row)
    S.require(len(rows)>150,'Complete terrain and contact coverage')
    return rows

def apply(p,baseline,restore=False):
    for row in p['targets']:
        old=baseline['actors'][row['actor']];a=U.load_object(None,row['actor']);c=U.load_object(None,row['component'])
        if row.get('mesh') in p.get('bed_assets',{}):
            c.modify();S.require(c.set_static_mesh(U.load_asset(row['mesh'] if restore else p['bed_assets'][row['mesh']])),'Restore or apply offshore bed binding')
        if row['kind']=='instances':
            oldts=old['components'][row['component']]['instance_local_transforms'];ts=[]
            S.require(c.get_instance_count()==len(oldts),'Instance count unchanged');c.modify()
            for v in oldts:
                v=list(v)
                if not restore:v[:3]=point(p,v)
                ts.append(transform(v))
            if ts:S.require(c.batch_update_instances_transforms(0,ts,False,True,True),'Root migration failed')
        else:
            v=list(old['transform'])
            if not restore:
                v[:3]=[v[0]+p['gameplay_shift_x_cm'],v[1],v[2]] if row['kind']=='gameplay' else point(p,v)
                if row['kind']=='terrain':v[7:9]=[s*f for s,f in zip(v[7:9],row_scales(p,row))]
            a.modify();a.set_actor_transform(transform(v),False,True)
    if p.get('water_candidate'):
        c=U.load_object(None,p['water_component']);c.modify();c.set_material(0,U.load_asset(p['water_original'] if restore else p['water_candidate']))

def verify(p,baseline,restore=False):
    after=O.observe(U,N);normal=copy.deepcopy(after)
    if p.get('revision',1)>1:
        supports=[r for r in p['targets'] if re.fullmatch(r'NavRuntime_(?:COL[QV]_)?SM_NAV_Support_[0-3]_[LR]',r['label'])]
        S.require(len(supports)==24 and all(r['kind']=='gameplay' for r in supports),'All eight pier posts and both collision sets travel with the full-sized deck')
    if p.get('water_candidate') and not restore:
        cp=p['water_component'];ap=cp.rsplit('.',1)[0];now=normal['actors'][ap]['components'][cp];old=baseline['actors'][ap]['components'][cp]
        S.require(now['materials']==[p['water_candidate']] and now['override_materials']==[p['water_candidate']],'Depth atlas follows the smaller lagoon')
        for key in ['materials','override_materials']:now[key]=copy.deepcopy(old[key])
    for row in p['targets']:
        ap,cp=row['actor'],row['component'];old=baseline['actors'][ap];now=normal['actors'][ap]
        if row.get('mesh') in p.get('bed_assets',{}) and not restore:
            wanted_mesh=p['bed_assets'][row['mesh']]
            S.require(now['components'][cp]['mesh']==wanted_mesh,'Extended offshore bed binding differs')
            now['components'][cp]['mesh']=old['components'][cp]['mesh']
        if row['kind']=='instances':
            expected=copy.deepcopy(old['components'][cp]['instance_local_transforms'])
            if not restore:
                for v in expected:v[:3]=point(p,v)
            actual=now['components'][cp]['instance_local_transforms']
            S.require(len(actual)==len(expected) and all(max(abs(x-y) for x,y in zip(a,b))<.015 for a,b in zip(actual,expected)),'Native roots differ')
            for k in ['instance_local_transforms','instance_transforms_sha256']:now['components'][cp][k]=old['components'][cp][k]
        else:
            wanted=list(old['transform'])
            if not restore:
                wanted[:3]=[wanted[0]+p['gameplay_shift_x_cm'],wanted[1],wanted[2]] if row['kind']=='gameplay' else point(p,wanted)
                if row['kind']=='terrain':wanted[7:9]=[s*f for s,f in zip(wanted[7:9],row_scales(p,row))]
            S.require(max(abs(x-y) for x,y in zip(now['transform'],wanted))<.001,'Native actor transform differs')
            now['transform']=old['transform']
            for cpath,c in now['components'].items():
                for k in ['relative_transform','world_transform']:
                    if k in c:c[k]=old['components'][cpath][k]
    S.compare_world(normal,baseline,N.C);return after

def survey(p):
    world=N.world(U);actors=list(U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors());plane=next(a for a in actors if isinstance(a,U.SeaplaneJourneyAircraft))
    shift=p.get('gameplay_shift_x_cm',0) if p['stage'] in ['PREVIEW','SAVED'] else 0
    def line(start,end,profile='PhysicsActor',complex=False,ignored=None):
        return P.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(*start),U.Vector(*end),U.Name(profile),complex,ignored if ignored is not None else [plane],U.DrawDebugTrace.NONE,False))
    if p.get('revision',1)>1:return B.module('_cosy_survey','lagoon_cosy_support.py').survey(U,p,P,N)
    rows=[]
    for name,start,end,size in [('departure_35m',[0,-13274.336,1000],[0,76725.665,1000],[1750,250,1000]),('beach_to_pier',[7965+shift,-19000,225],[8500+shift,-18000,225],[30,30,85]),('water_taxi_to_lane',[8665+shift,-13700,200],[0,-12500,200],[650,600,120])]:
        hit=P.hit_record(U,U.SystemLibrary.box_trace_single_by_profile(world,U.Vector(*start),U.Vector(*end),U.Vector(*size),U.Rotator(),U.Name('PhysicsActor'),False,[plane],U.DrawDebugTrace.NONE,False));rows.append(dict(name=name,start=start,end=end,half_size=size,hit=hit))
    depth=[dict(x=x,y=y,hit=line([x,y,0],[x,y,-5000])) for x in [-1500,0,1500] for y in [-13274.336+i*2500 for i in range(37)]]
    ground=[dict(x=x+shift,y=y,hit=line([x+shift,y,600],[x+shift,y,-200],'Pawn',True)) for x,y in [(7965,-19000),(8200,-18700),(8500,-18500),(8500,-18000),(8500,-17000),(8500,-16000)]]
    pier_walk=[dict(x=7965+shift,y=y,hit=line([7965+shift,y,500],[7965+shift,y,-300],'Pawn',True)) for y in range(-19000,-15219,25)]
    valid_walk=all(h['hit']['blocking_hit'] and not h['hit']['initial_overlap'] and h['hit']['impact_normal'][2]>.7 for h in pier_walk)
    steps=[abs(a['hit']['impact_point_cm'][2]-b['hit']['impact_point_cm'][2]) for a,b in zip(pier_walk,pier_walk[1:])] if valid_walk else []
    widths=[]
    for y in [-13000,-8000,0,8000,16000,24000,30000]:
        hits=[line([7965,y,500],[x,y,500]) for x in [-50000,50000]]
        widths.append(dict(y_cm=y,hits=hits,width_m=(hits[1]['impact_point_cm'][0]-hits[0]['impact_point_cm'][0])/100 if all(h['blocking_hit'] and not h['initial_overlap'] for h in hits) else None))
    return dict(sweeps=rows,depth=depth,ground=ground,widths=widths,pier_walk=pier_walk,continuous_pier_ground=valid_walk,max_pier_step_cm=max(steps) if steps else None)

def main(mode,run_id,profile_path=None):
    global PROFILE
    PROFILE=profile_path or PROFILE
    if mode=='API':
        result={}
        for cls in [U.StaticMeshDescription,U.StaticMesh,U.GeometryScript_MeshEdits]+[getattr(U,n) for n in dir(U) if n.startswith('GeometryScript_') and any(s in n for s in ['Normal','Transform','Asset','Query'])]:
            result[cls.__name__]={n:str(getattr(cls,n).__doc__) for n in dir(cls) if any(s in n for s in ['vertex_position','vertex_instance_normal','vertex_instance_tangent','vertex_instance_binormal','vertex_count','static_mesh_description','mesh_vertex_positions','transform_mesh','normal','copy_mesh','tangent'])}
        out=ROOT/'gates/mcp'/run_id;out.mkdir(parents=True,exist_ok=False);write(out/'api.json',result);return json.dumps(dict(result='API_INSPECTED',path=str(out/'api.json')))
    S.require(mode in ['INSPECT','INSPECT_SURFACES','BUILD_WATER','BEFORE_VIEW','BERTH_SURVEY','PREVIEW','SURVEY','EXTEND_BED','BED_AUDIT','RESTORE','SAVE','AUDIT','CLOSE'] and re.fullmatch('[a-z0-9-]{1,80}',run_id),'Fixed compact operation')
    p=S.read(PROFILE);out=Path(p.get('native_evidence_storage_root',ROOT/'gates/mcp'))/run_id;out.mkdir(parents=True,exist_ok=False);r=dict(result='FAIL',pid=os.getpid(),mode=mode,AAA_accepted=False)
    try:
        p=S.read(PROFILE);baseline=read_world(p);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production editor required')
        owned_preview=p['stage']=='PREVIEW' or (p['stage']=='INSPECTED' and p.get('reverted_preview_pid')==os.getpid())
        S.require(set(O.dirty_package_names(U))<=({S.MAP} if owned_preview else set()),'No unrelated dirt')
        before=O.observe(U,N);F.world_file(out/'world-before.json.gz',before)
        if mode=='INSPECT':
            if p.get('targets'):verify(p,baseline,True)
            else:S.compare_world(before,baseline,N.C)
            p['targets']=inspect(p,before);p['stage']='INSPECTED';r['survey']=survey(p);r['targets']=p['targets']
        elif mode=='BUILD_WATER':
            S.require(p['stage']=='INSPECTED' and not p.get('water_candidate'),'Inspect first and retain existing material')
            r['water']=B.module('_cosy_water','lagoon_cosy_support.py').build_water(U,p,S)
        elif mode=='BEFORE_VIEW':
            S.require(p['stage']=='PREVIEW','Existing reversible candidate');apply(p,baseline,True);p['stage']='INSPECTED';p['reverted_preview_pid']=os.getpid();level.editor_set_game_view(True)
        elif mode=='BERTH_SURVEY':
            S.require(p['stage']=='PREVIEW','Survey current smaller shore');r['berth']=B.module('_cosy_berth','lagoon_cosy_support.py').berth_survey(U,p,P,N)
        elif mode=='INSPECT_SURFACES':
            reader=B.module('_cosy_surface_reader','probe_production_water.py');reader.NODE_PROPERTIES['MaterialExpressionCustom']=('description','code');reader.OUTPUTS+=('MP_EMISSIVE_COLOR','MP_REFRACTION')
            errors=[];graphs={};textures={};tracked=set();materials={}
            for cp in [p['water_component'],S.MAP+'.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_216.StaticMeshComponent0']:
                c=U.load_object(None,cp);materials[cp]=[reader.material(U,c.get_material(i),errors,tracked,graphs,textures) for i in range(c.get_num_materials())]
            S.require(not errors,'Complete current beach and water graphs');r['surfaces']=dict(materials=materials,graphs=graphs,textures=textures)
            U.log('LAGOON_COSY_BUILD_VALIDITY_BEGIN '+run_id);U.SystemLibrary.execute_console_command(N.world(U),'DumpUnbuiltLightInteractions');U.log('LAGOON_COSY_BUILD_VALIDITY_END '+run_id)
        elif mode=='PREVIEW':
            S.require(p['stage']=='INSPECTED','Inspect first');verify(p,baseline,True);apply(p,baseline);p['stage']='PREVIEW';level.editor_set_game_view(True)
        elif mode=='RESTORE':
            apply(p,baseline,True);verify(p,baseline,True);S.require(level.save_current_level(),'Rollback save');p['stage']='RESTORED'
        elif mode=='SAVE':
            S.require(p['stage']=='PREVIEW' and p.get('visual_review_pass') and p.get('route_review_pass'),'Reviewed pixels and affected routes required')
            checks=survey(p);r['survey']=checks
            S.require(not any(q['hit']['blocking_hit'] for q in checks['sweeps']),'Clear departure and approach corridors')
            S.require(all(q['hit']['blocking_hit'] and -q['hit']['impact_point_cm'][2]>=600 for q in checks['depth']),'Six metre depth across all 111 flight lane samples')
            S.require(checks['continuous_pier_ground'] and checks['max_pier_step_cm']<15,'Continuous comfortable pier approach')
            verify(p,baseline);S.require(level.save_current_level(),'Explicit map save');p['stage']='SAVED';p['save_pid']=os.getpid()
        elif mode=='SURVEY':r['survey']=survey(p)
        elif mode=='BED_AUDIT':
            r['assets']=[]
            for original,dest in p['bed_assets'].items():
                source=U.load_asset(original);mesh=U.load_asset(dest);before_facts=B.C.facts(source);after_facts=B.C.facts(mesh)
                before_facts.pop('path');after_facts.pop('path');S.require(before_facts==after_facts,'Preserve offshore LOD/UV/build contracts')
                max_error=0;changed=[]
                for lod in range(source.get_num_lods()):
                    a=source.get_static_mesh_description(lod);b=mesh.get_static_mesh_description(lod);S.require(a.get_vertex_count()==b.get_vertex_count(),'No offshore vertex inventory change');count=0
                    for i in range(a.get_vertex_count()):
                        v=U.VertexID(id_value=i);old=a.get_vertex_position(v);new=b.get_vertex_position(v);wanted=P.xyz(old)
                        if old.y>100000:
                            t=max(0,min(1,(old.y-100000)/16800));wanted[1]+=p.get('far_extension_cm',20000)*t*t*(3-2*t);count+=1
                        max_error=max(max_error,max(abs(x-y) for x,y in zip(P.xyz(new),wanted)))
                    changed.append(count)
                S.require(max_error<.02,'Only declared far offshore extension')
                r['assets'].append(dict(asset=dest,facts=after_facts,changed_vertices=changed,max_position_error_cm=max_error))
        elif mode=='EXTEND_BED':
            S.require(p['stage']=='PREVIEW' and not p.get('bed_assets'),'One inspected offshore extension');p['bed_assets']={};r['bed_extension']=[]
            for row in p['targets']:
                if row['kind']!='terrain' or 'DeepSeabed' not in row['mesh']:continue
                source=U.load_asset(row['mesh']);dest='/Game/SeaplaneVR/Environment/LagoonCompact_V'+str(p.get('revision',1))+'/'+source.get_name()
                S.require(not U.EditorAssetLibrary.does_asset_exist(dest),'Inspect existing extension before retry')
                mesh=U.EditorAssetLibrary.duplicate_asset(source.get_path_name(),dest);S.require(mesh is not None,'Offshore bed duplicate');descriptions=[];counts=[]
                for lod in range(mesh.get_num_lods()):
                    d=mesh.get_static_mesh_description(lod);S.require(d is not None,'Authored bed LOD');changed=0
                    for i in range(d.get_vertex_count()):
                        vid=U.VertexID(id_value=i);S.require(d.is_vertex_valid(vid),'Dense bed vertices');v=d.get_vertex_position(vid)
                        if v.y>100000:
                            t=max(0,min(1,(v.y-100000)/16800));v.y+=p.get('far_extension_cm',20000)*t*t*(3-2*t);d.set_vertex_position(vid,v);changed+=1
                    descriptions.append(d);counts.append(changed)
                never=mesh.get_editor_property('never_stream');mesh.build_from_static_mesh_descriptions(descriptions,False,False);mesh.set_editor_property('never_stream',never)
                S.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Save offshore extension')
                c=U.load_object(None,row['component']);c.modify();S.require(c.set_static_mesh(mesh),'Bind matching offshore extension');p['bed_assets'][row['mesh']]=mesh.get_path_name();r['bed_extension'].append(dict(source=row['mesh'],asset=mesh.get_path_name(),changed_vertices=counts))
        elif mode=='AUDIT':S.require(p['stage']=='SAVED' and p['save_pid']!=os.getpid(),'Fresh saved load required');level.editor_set_game_view(True)
        after=verify(p,baseline,p['stage'] in ['INSPECTED','RESTORED'])
        F.world_file(out/'world-after.json.gz',after);r.update(result='LAGOON_COMPACT_'+mode+'_PASS',actors=len(after['actors']),packages=A.packages(),dirty=O.dirty_package_names(U));write(PROFILE,p)
        if mode=='CLOSE':S.require(not r['dirty'],'Save or restore before close');U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    write(out/'result.json',r)
    return json.dumps(dict(result=r['result'],error=r.get('error'),receipt=str(out/'result.json')))
