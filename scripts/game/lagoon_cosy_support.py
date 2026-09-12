"""Current journey coordinates and exact optical atlas mapping for lagoon scale two."""
import copy,math

def berth_survey(U,p,P,N):
    world=N.world(U);actors=list(U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors());plane=next(a for a in actors if isinstance(a,U.SeaplaneJourneyAircraft))
    beach=U.load_object(None,'/Game/SeaplaneVR/Maps/L_IslandJourney_V1.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_149')
    rows=[]
    for dx in [0,-200,-400,-600,-800]:
        x=p['pier_walk_x_cm']+p['gameplay_shift_x_cm']+dx
        ground=P.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(x,-18425,500),U.Vector(x,-18425,-300),U.Name('Pawn'),True,[a for a in actors if a!=beach],U.DrawDebugTrace.NONE,False))
        depths=[]
        for ox in [-220,220]:
            for oy in [-450,0,450]:
                h=P.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(x+700+ox,-15570+oy,0),U.Vector(x+700+ox,-15570+oy,-5000),U.Name('PhysicsActor'),False,[plane],U.DrawDebugTrace.NONE,False))
                depths.append(h)
        rows.append(dict(dx_cm=dx,walk_x_cm=x,beach_before_ramp=ground,float_bed=depths))
    return rows

def build_water(U,p,S):
    E=U.MaterialEditingLibrary;c=U.load_object(None,p['water_component'])
    S.require(c.get_material(0).get_path_name()==p['water_original'],'Inspected current lagoon water')
    source=U.load_asset(p['water_parent']);nodes=E.get_material_expressions(source)
    atlas=[n for n in nodes if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Native bed atlas world coordinates']
    S.require(len(atlas)==1 and atlas[0].get_editor_property('code')==p['atlas_original_code'],'Exact existing native atlas mapping')
    dest=p['water_destination'];S.require(not U.EditorAssetLibrary.list_assets(dest,True,False),'Fresh material destination')
    mat=U.EditorAssetLibrary.duplicate_asset(p['water_parent'],dest+'/M_ShallowWater')
    node=next(n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Native bed atlas world coordinates')
    scale=p['horizontal_scale'];anchor=p['anchor_cm'];lo,hi=p['atlas_bounds_cm']
    low=[anchor[i]+(lo[i]-anchor[i])*scale for i in range(2)];size=[(hi[i]-lo[i])*scale for i in range(2)]
    code='return (P.xy-float2(%s,%s))/float2(%s,%s);'%(*low,*size);node.set_editor_property('code',code)
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile transformed atlas')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save remapped depth parent')
    mi=U.EditorAssetLibrary.duplicate_asset(p['water_original'],dest+'/MI_ShallowWater');E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
    S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save remapped depth instance');p['water_candidate']=mi.get_path_name()
    return dict(source=p['water_original'],candidate=p['water_candidate'],previous_code=p['atlas_original_code'],code=code,compile_errors=list(errors),scope='Same bathymetry texture and depth values; uniform XY mapping follows all four bed surfaces. Existing waves, colours, opacity, foam and physical displacement preserved.')

def survey(U,p,P,N):
    world=N.world(U);actors=list(U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors());plane=next(a for a in actors if isinstance(a,U.SeaplaneJourneyAircraft))
    shift=p['gameplay_shift_x_cm'] if p['stage'] in ['PREVIEW','SAVED'] else 0
    def line(start,end,profile='PhysicsActor',complex=False):return P.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(*start),U.Vector(*end),U.Name(profile),complex,[plane],U.DrawDebugTrace.NONE,False))
    rows=[]
    for q in p['route_sweeps']:
        start=list(q['start']);end=list(q['end'])
        if q.get('start_follows_berth'):start[0]+=shift
        if q.get('end_follows_berth'):end[0]+=shift
        hit=P.hit_record(U,U.SystemLibrary.box_trace_single_by_profile(world,U.Vector(*start),U.Vector(*end),U.Vector(*q['half_size']),U.Rotator(),U.Name(q['profile']),False,[plane],U.DrawDebugTrace.NONE,False))
        rows.append(dict(name=q['name'],start=start,end=end,half_size=q['half_size'],profile=q['profile'],hit=hit))
    depth=[dict(x=x,y=y,hit=line([x,y,0],[x,y,-5000])) for x in [-1500,0,1500] for y in [-13274.336+i*2500 for i in range(37)]]
    x=p['pier_walk_x_cm']+shift
    walk=[dict(x=x,y=y,hit=line([x,y,500],[x,y,-300],'Pawn',True)) for y in range(-19000,-15219,25)]
    valid=all(q['hit']['blocking_hit'] and not q['hit']['initial_overlap'] and q['hit']['impact_normal'][2]>.7 for q in walk)
    steps=[abs(a['hit']['impact_point_cm'][2]-b['hit']['impact_point_cm'][2]) for a,b in zip(walk,walk[1:])] if valid else []
    widths=[]
    for y in [-18000,-16000,-13000,-8000,0,8000,16000]:
        hits=[line([0,y,500],[xx,y,500]) for xx in [-50000,50000]]
        widths.append(dict(y_cm=y,hits=hits,width_m=(hits[1]['impact_point_cm'][0]-hits[0]['impact_point_cm'][0])/100 if all(q['blocking_hit'] and not q['initial_overlap'] for q in hits) else None))
    return dict(sweeps=rows,depth=depth,pier_walk=walk,widths=widths,continuous_pier_ground=valid,max_pier_step_cm=max(steps) if steps else None,scope='Current full-scale berth, pier and flight corridor; native collision and depth, not a played journey.')
