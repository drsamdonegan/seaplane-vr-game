"""Four-lobe radial cam and compact compound reduction gear train.

32:64 external mesh followed by32:128 internal mesh gives -1/8 crank speed.
Pitch centre distance is120mm for both meshes at module2.5mm.
"""
import math
import json
from mathutils import Vector
from . import geometry as g


def gear(name,teeth,module,width,matrix,inner=None,outer=None,phase=0):
    internal=outer is not None;rp=teeth*module/2;rb=rp*math.cos(math.radians(20))
    pitch=math.tau/teeth;half=.985*math.pi/(2*teeth)
    def inv(r):
        a=math.acos(min(1,rb/r));return math.tan(a)-a
    ip=inv(rp);tip=rp-module if internal else rp+module
    root=rp+1.25*module if internal else rp-1.25*module
    points=[]
    for n in range(teeth):
        centre=n*pitch+phase; flank=[]
        for j in range(7):
            r=root+(tip-root)*j/6
            theta=(half-ip+inv(r)) if internal else (half+ip-inv(r))
            flank.append((r,theta))
        tooth=[(root,-pitch/2)]+[(r,-a) for r,a in flank]
        tooth += [(tip,-flank[-1][1]+2*flank[-1][1]*j/3) for j in range(1,4)]
        tooth += [(r,a) for r,a in reversed(flank[:-1])]
        points.extend((r,centre+a) for r,a in tooth)
    radii_outer=[outer if internal else r for r,a in points]
    radii_inner=[r if internal else inner for r,a in points]
    verts=[]
    for z,radii in [(-width/2,radii_outer),(width/2,radii_outer),(-width/2,radii_inner),(width/2,radii_inner)]:
        verts.extend((r*math.cos(a),r*math.sin(a),z) for r,(_,a) in zip(radii,points))
    n=len(points);faces=[]
    for j in range(n):
        k=(j+1)%n
        faces.extend([(j,k,n+k,n+j),(2*n+j,3*n+j,3*n+k,2*n+k),
                      (j,2*n+j,2*n+k,k),(n+j,n+k,3*n+k,3*n+j)])
    return g.clean_mesh(g.raw_mesh(name,verts,faces,'polished_steel',matrix))


def cam_radius(t,a,phase):
    return t['base_radius']+t['lobe_lift']*max(0,math.cos(t['lobes']*(a-phase)))**6


def roller_centre_radius(t,azimuth,phase):
    """Offset the actual polygonal cam profile by the follower's roller radius.

    A simple radial addition intersects the rising/falling flanks. Solve the
    follower-line position against distances to every segment of the cam track.
    """
    points=[]
    for i in range(512):
        a=math.tau*i/512;r=cam_radius(t,a,phase)
        points.append((r*math.cos(a-azimuth),r*math.sin(a-azimuth)))
    segments=[]
    for i,p in enumerate(points):
        q=points[(i+1)%len(points)];dx=q[0]-p[0];dy=q[1]-p[1]
        segments.append((p[0],p[1],dx,dy,dx*dx+dy*dy))
    def distance_squared(radius):
        nearest=float('inf')
        for x,y,dx,dy,length_sq in segments:
            fraction=max(0,min(1,((radius-x)*dx-y*dy)/length_sq))
            nearest=min(nearest,(radius-x-fraction*dx)**2+(y+fraction*dy)**2)
        return nearest
    low=cam_radius(t,azimuth,phase)
    high=t['base_radius']+t['lobe_lift']+2*t['roller_radius']
    target=(t['roller_radius']+.00002)**2
    for _ in range(40):
        middle=(low+high)/2
        if distance_squared(middle)<target:low=middle
        else:high=middle
    return high


def cam_track(t,x,phase):
    n=512;verts=[];faces=[]
    for z,outside in [(-.005,True),(.005,True),(-.005,False),(.005,False)]:
        for j in range(n):
            a=math.tau*j/n;r=cam_radius(t,-a,phase) if outside else .166
            verts.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(n):
        k=(j+1)%n;faces.extend([(j,k,n+k,n+j),(2*n+j,3*n+j,3*n+k,2*n+k),
                              (j,2*n+j,2*n+k,k),(n+j,n+k,3*n+k,3*n+j)])
    return g.raw_mesh('_cam_track',verts,faces,matrix=g.frame((x,0,0),(1,0,0),(0,0,1)))


def build(c):
    t=c['timing'];aid='powerplant.timing';g.assembly(aid,'Cam ring, reduction gears and tappets','powerplant')
    phase=math.radians(c['crank_angle_degrees'])*t['ratio']
    idler_phase=math.radians(c['crank_angle_degrees'])*.5-math.pi/t['idler_teeth']
    ring_gear_phase=(t['idler_pinion_teeth']/t['cam_teeth'])*idler_phase-math.pi/t['cam_teeth']
    drive=gear('_crank_timing_gear',t['crank_teeth'],t['module'],.010,
               g.frame((t['drive_x'],0,0),(1,0,0),(0,0,1)),inner=.0349,phase=-math.radians(c['crank_angle_degrees']))
    g.register(drive,aid+'.crank_pinion',aid,'Crankshaft timing drive pinion','polished_steel',remove=(1,0,0),
               requires=('powerplant.crankcase.front',),process='hobbed steel');g.finish(drive,.00012)
    idler_position=Vector((0,0,-t['idler_centre_radius']))
    idler=gear('_idler_large',t['idler_teeth'],t['module'],.010,
               g.frame(idler_position+Vector((t['drive_x'],0,0)),(1,0,0),(0,0,1)),inner=.0102,phase=idler_phase)
    small=gear('_idler_small',t['idler_pinion_teeth'],t['module'],.010,
               g.frame(idler_position+Vector((t['cam_gear_x'],0,0)),(1,0,0),(0,0,1)),inner=.0102,phase=idler_phase)
    hub=g.cylinder('_idler_hub',.019,.029,matrix=g.frame(idler_position+Vector((.0925,0,0)),(1,0,0)),inner=.0102)
    g.boolean(idler,hub,'UNION');g.boolean(idler,small,'UNION')
    g.register(idler,aid+'.compound_idler',aid,'Compound timing idler,64/32 teeth','polished_steel',remove=(-1,0,0),
               requires=(aid+'.idler_retainer','powerplant.rotating.crank.front'),process='hobbed compound gear');g.finish(idler,.00012)
    bushing=g.cylinder('_idler_bush',.0101,.028,'bronze',g.frame(idler_position+Vector((.0925,0,0)),(1,0,0)),inner=.0071)
    g.register(bushing,aid+'.idler_bushing',aid,'Timing idler bushing','bronze',remove=(1,0,0),requires=(aid+'.compound_idler',))
    shaft=g.cylinder('_idler_shaft',.007,.074,'polished_steel',g.frame(idler_position+Vector((.117,0,0)),(1,0,0)))
    g.drill(shaft,(.086,0,-t['idler_centre_radius']),(1,0,0),.0033,.020)
    g.register(shaft,aid+'.idler_shaft',aid,'Fixed timing idler spindle','polished_steel',remove=(1,0,0),
               requires=(aid+'.compound_idler','powerplant.crankcase.front'))
    ret=g.cylinder('_idler_retainer',.014,.003,'polished_steel',g.frame(idler_position+Vector((.0764,0,0)),(1,0,0)),inner=.004)
    g.register(ret,aid+'.idler_retainer',aid,'Timing idler thrust retainer','polished_steel',remove=(-1,0,0),requires=(aid+'.idler_screw',))
    g.fastener(aid+'.idler_screw',aid,g.frame(idler_position+Vector((.0745,0,0)),(-1,0,0)),radius=.0038,length=.018,
               requires=('powerplant.rotating.crank.front',))
    ring=gear('_cam_ring',t['cam_teeth'],t['module'],.012,
              g.frame((t['cam_gear_x'],0,0),(1,0,0),(0,0,1)),outer=.173,phase=ring_gear_phase)
    g.boolean(ring,cam_track(t,t['intake_track_x'],phase),'UNION')
    g.boolean(ring,cam_track(t,t['exhaust_track_x'],phase+math.radians(18)),'UNION')
    web=g.cylinder('_cam_web',.171,.008,matrix=g.frame((.112,0,0),(1,0,0)),inner=.145)
    g.boolean(ring,web,'UNION')
    g.register(ring,aid+'.cam_ring',aid,'Four-lobe double-track cam ring with128 internal teeth','polished_steel',remove=(1,0,0),
               requires=('powerplant.crankcase.front',aid+'.cam_carrier',aid+'.compound_idler'),process='ground hardened steel')
    ring['speed_ratio_to_crank']=t['ratio'];ring['lobes_per_track']=4
    g.finish(ring,.00013)
    bearing=g.cylinder('_cam_bearing',.1449,.009,'bronze',g.frame((.112,0,0),(1,0,0)),inner=.139)
    g.register(bearing,aid+'.cam_bearing',aid,'Cam ring bearing sleeve','bronze',remove=(1,0,0),requires=(aid+'.cam_ring',))
    carrier=g.lathe('_cam_carrier',[(.108,.1389),(.121,.1389),(.124,.153),(.128,.153),(.135,.073),(.137,.073),(.137,.065),(.130,.065),(.121,.127),(.108,.127)],
                    'cast_alloy',g.frame((0,0,0),(1,0,0)))
    # Spindle passes through the carrier and seats in a blind case socket.
    g.drill(carrier,(.130,0,-t['idler_centre_radius']),(1,0,0),.0072,.065)
    case=g.PARTS['powerplant.crankcase.front']
    for mod in list(case.modifiers):case.modifiers.remove(mod)
    g.drill(case,(.143,0,-t['idler_centre_radius']),(1,0,0),.00695,.024)
    carrier_bolts=[]
    for i in range(6):
        a=math.tau*(i+.5)/6;y=.069*math.sin(a);z=.069*math.cos(a)
        g.drill(carrier,(.134,y,z),(1,0,0),.0018,.014)
        g.drill(case,(.146,y,z),(1,0,0),.0022,.020)
        pid=aid+f'.carrier_bolt.{i+1:02d}';carrier_bolts.append(pid)
        g.fastener(pid,aid,g.frame((.152,y,z),(1,0,0)),radius=.002,length=.023,
                   requires=('powerplant.crankcase.nose',))
    case['remove_after']=json.dumps(json.loads(case['remove_after'])+carrier_bolts)
    g.register(carrier,aid+'.cam_carrier',aid,'Removable cam bearing carrier','cast_alloy',remove=(1,0,0),
               requires=['powerplant.crankcase.front']+carrier_bolts,process='cast and machined')
    g.finish(carrier,.0004)

    # Independent rollers, pins, tappets, guide bushings and retaining nuts.
    for i in range(c['cylinders']):
        a=math.tau*i/c['cylinders'];rad=Vector((0,math.sin(a),math.cos(a)))
        cf=g.frame(rad*c['cylinder_base_radius'],rad,(1,0,0))
        for vi,side in enumerate((-1,1)):
            tag='intake' if vi==0 else 'exhaust';prefix=aid+f'.tappet.{i+1:02d}.'+tag
            endpoint=cf@Vector((.130,side*.036,-.059))
            az=math.atan2(endpoint.y,endpoint.z)
            direction=Vector((0,math.sin(az),math.cos(az)))
            track_x=t['intake_track_x'] if vi==0 else t['exhaust_track_x']
            local_phase=phase if vi==0 else phase+math.radians(18)
            contact_r=roller_centre_radius(t,az,local_phase)
            roller_centre=direction*contact_r+Vector((track_x,0,0))
            roller=g.cylinder('_cam_roller',t['roller_radius'],.007,'polished_steel',g.frame(roller_centre,(1,0,0)),inner=.003)
            g.register(roller,prefix+'.roller',aid,tag.title()+f' cam roller {i+1:02d}','polished_steel',remove=(1,0,0),requires=(prefix+'.roller_pin',));g.finish(roller,.00015)
            pin=g.cylinder('_roller_pin',.003,.014,'polished_steel',g.frame(roller_centre,(1,0,0)))
            g.register(pin,prefix+'.roller_pin',aid,'Cam roller axle pin','polished_steel',remove=(1,0,0),requires=(prefix+'.body',))
            axis=(endpoint-roller_centre).normalized();length=(endpoint-roller_centre).length
            body=g.cylinder('_tappet_body',.0075,length+.009,'polished_steel',g.frame(roller_centre+axis*(length/2+.003),axis))
            g.drill(body,roller_centre,(1,0,0),.0031,.032)
            # Fork window gives the roller a real space between its bearing cheeks.
            g.boolean(body,g.box('_roller_window',(.0078,.022,.022),matrix=g.frame(roller_centre)))
            g.register(body,prefix+'.body',aid,tag.title()+f' tappet {i+1:02d}','polished_steel',requires=(prefix+'.guide_nut',),process='ground hollow tappet');g.finish(body,.00015)
            guide_position=endpoint+axis*.012
            guide=g.cylinder('_tappet_guide',.012,.042,'bronze',g.frame(guide_position,axis),inner=.0077)
            g.register(guide,prefix+'.guide',aid,'Tappet guide bushing','bronze',requires=(prefix+'.guide_nut',prefix+'.body'))
            nut=g.cylinder('_tappet_nut',.016,.007,'polished_steel',g.frame(guide_position+axis*.021,axis),inner=.0121,segments=6)
            g.register(nut,prefix+'.guide_nut',aid,'Tappet guide retaining nut','polished_steel',requires=(f'powerplant.cylinder.{i+1:02d}.{tag}.pushrod',))
            # The guide is seated through the front casting, not hidden inside solid metal.
            case=g.PARTS['powerplant.crankcase.front']
            for mod in list(case.modifiers):case.modifiers.remove(mod)
            g.drill(case,guide_position,axis,.0121,.105)
    g.finish(g.PARTS['powerplant.crankcase.front'],.0007)
    return {'ratio':t['ratio'],'crank_teeth':32,'idler_teeth':[64,32],'cam_teeth':128,'tappets':18}
