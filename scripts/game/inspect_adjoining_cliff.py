"""Read-only screen-ray identification against the saved cliff collision roles."""
import math
import unreal as U

def inspect(S,N,r,out):
    import importlib.util
    spec=importlib.util.spec_from_file_location('_cliff_pick_hit',S.ROOT/'scripts/game/probe_journey_spawn.py')
    Q=importlib.util.module_from_spec(spec);spec.loader.exec_module(Q)
    r['scope']='Read-only native rays identify collider surfaces in fixed review cameras; collider identity is not a rendered-surface equivalence claim.'
    r['picks']=[]
    for name,origin,pitch,yaw,pixels in [
        ('beach',[5575.5,-19000,295],-3,78,[(300,110),(500,110),(650,180),(1050,180),(1260,300),(1600,295),(1850,285)]),
        ('east-lower-outcrops',[7900,-13700,295],18,65,[(1200,250),(1450,350),(1650,450)]),
        ('eastern-end',[4900,-5150,295],12,54,[(350,300),(750,300),(1050,300),(1350,300),(1650,300)]),
        ('opposite-mid',[0,-9000,500],8,180,[(400,300),(1019,300),(1600,300)]),
        ('opposite-entrance',[0,1500,500],8,170,[(400,300),(1019,300),(1600,300)]),
        ('eastern-cave',[1000,1500,500],8,10,[(400,300),(1019,300),(1600,300)]),
        ('central-join',[6500,-12000,295],15,50,[(400,300),(1019,300),(1600,300)]),
        ('right-terminal-upper',[4550,20200,200],4.953995155051033,-67.71441235316725,[(600,80),(950,80),(1300,200),(1600,260),(1900,340)]),
        ('right-crown',[4550,20200,200],22,-67.71441235316725,[(970,160),(1315,190),(1250,285),(1330,335),(1540,375),(1600,340)]),
        ('left-crown',[-4550,23350,200],20,-104.0362435,[(200,240),(850,180),(300,220),(120,350)])]:
        p,y=math.radians(pitch),math.radians(yaw)
        forward=U.Vector(math.cos(p)*math.cos(y),math.cos(p)*math.sin(y),math.sin(p))
        right=U.Vector(-math.sin(y),math.cos(y),0)
        up=U.Vector(-math.sin(p)*math.cos(y),-math.sin(p)*math.sin(y),math.cos(p))
        for x,z in pixels:
            direction=forward+right*((x-1019)/1019)+up*((394-z)/1019)
            start=U.Vector(*origin);end=start+direction*100000
            hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(N.world(U),start,end,U.Name('Pawn'),True,[],U.DrawDebugTrace.NONE,False))
            row=dict(camera=name,pixel=[x,z],hit=hit)
            if hit['blocking_hit']:
                c=U.load_object(None,hit['component']);row.update(mesh=c.static_mesh.get_path_name() if isinstance(c,U.StaticMeshComponent) else None,actor_label=c.get_owner().get_actor_label())
            r['picks'].append(row)
    r['cliff_actors']=[]
    for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
        for c in a.get_components_by_class(U.StaticMeshComponent):
            m=c.static_mesh
            if m and any(token in m.get_path_name() for token in ['Cliff','Cave']):
                r['cliff_actors'].append(dict(actor=a.get_path_name(),label=a.get_actor_label(),mesh=m.get_path_name(),visible=c.is_visible(),hidden=c.get_editor_property('hidden_in_game'),collision=str(c.get_collision_profile_name()),bounds=str(a.get_actor_bounds(False))))
