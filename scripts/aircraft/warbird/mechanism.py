"""Crank, master rod and articulated rods with assembled kinematic placement."""
import math
from mathutils import Vector
from . import geometry as g


def positions(c):
    t=math.radians(c['crank_angle_degrees']);r=c['stroke']/2;length=c['master_rod_length']
    crank=Vector((0,r*math.sin(t),r*math.cos(t)))
    master_pin=Vector((0,0,crank.z+math.sqrt(length*length-crank.y*crank.y)))
    u=(master_pin-crank).normalized();v=Vector((0,u.z,-u.y))
    records=[]
    for i in range(c['cylinders']):
        a=math.tau*i/c['cylinders'];rad=Vector((0,math.sin(a),math.cos(a)))
        if i==0:
            root=crank;pin=master_pin;rod_length=length
        else:
            root=crank+c['knuckle_pitch_radius']*(v*math.sin(a)+u*math.cos(a))
            rod_length=length-c['knuckle_pitch_radius']
            along=root.dot(rad);normal_sq=root.length_squared-along*along
            pin=rad*(along+math.sqrt(rod_length*rod_length-normal_sq))
        records.append({'number':i+1,'root':root,'pin':pin,'length':rod_length})
    return crank,u,v,records


def beam(name,p0,p1,w0,w1,thickness,material):
    d=Vector(p1)-Vector(p0);m=g.frame(p0,d,(1,0,0));l=d.length
    # Forged I section, with generous web-to-eye transitions at both ends.
    outline=[(-thickness/2,-w0/2),(thickness/2,-w0/2),(thickness/2,-w0*.28),
             (thickness*.20,-w0*.28),(thickness*.20,w0*.28),
             (thickness/2,w0*.28),(thickness/2,w0/2),(-thickness/2,w0/2),
             (-thickness/2,w0*.28),(-thickness*.20,w0*.28),
             (-thickness*.20,-w0*.28),(-thickness/2,-w0*.28)]
    verts=[(x,y*s,z) for z,s in [(0,1),(.08*l,.82),(.85*l,w1/w0),(l,w1/w0)] for x,y in outline]
    n=len(outline);faces=[tuple(reversed(range(n))),tuple(range(3*n,4*n))]
    for row in range(3):
        faces += [(row*n+j,row*n+(j+1)%n,(row+1)*n+(j+1)%n,(row+1)*n+j) for j in range(n)]
    return g.raw_mesh(name,verts,faces,material,m)


def build(c):
    aid='powerplant.rotating';g.assembly(aid,'Crankshaft and rod train','powerplant')
    crank,u,v,records=positions(c)
    x=(1,0,0)
    big_frame=g.frame(crank,x,(0,1,0))
    profile=[(-.027,.094),(-.018,.094),(-.018,.055),(.018,.055),
             (.018,.094),(.027,.094),(.027,.034),(-.027,.034)]
    master=g.lathe('_master_big_end',profile,'forged_steel',big_frame,96)
    g.boolean(master,beam('_master_shank',crank+u*.052,records[0]['pin'],.038,.027,.031,'forged_steel'),'UNION')
    eye=g.cylinder('_master_eye',.023,.035,matrix=g.frame(records[0]['pin'],x),inner=.0162)
    g.boolean(master,eye,'UNION')
    g.drill(master,records[0]['pin'],x,.0162,.06)
    small_bush=g.cylinder('_master_small_bush',.0161,.034,'bronze',g.frame(records[0]['pin'],x),inner=.0141)
    g.register(small_bush,aid+'.master_small_bushing',aid,'Master rod piston pin bushing','bronze',remove=(1,0,0),requires=(aid+'.master_rod',),process='pressed bronze')
    knuckles=[]
    for rec in records[1:]:
        i=rec['number'];root=rec['root'];pin=rec['pin'];d=(pin-root).normalized()
        g.drill(master,root,x,.0091,.07)
        rod=g.cylinder('_articulated_eye',.017,.032,'forged_steel',g.frame(root,x),inner=.0113)
        g.boolean(rod,beam('_articulated_beam',root+d*.008,pin,.021,.020,.024,'forged_steel'),'UNION')
        g.boolean(rod,g.cylinder('_small_eye',.022,.027,matrix=g.frame(pin,x),inner=.0162),'UNION')
        g.drill(rod,root,x,.0113,.05);g.drill(rod,pin,x,.0162,.05)
        rod_id=f'{aid}.articulated_rod.{i:02d}'
        pin_id=f'{aid}.knuckle_pin.{i:02d}';knuckles.append(pin_id)
        g.register(rod,rod_id,aid,f'Articulated rod {i:02d}','forged_steel',remove=(1,0,0),
                   requires=(pin_id,f'powerplant.cylinder.{i:02d}.piston_pin'),process='forged and bored')
        g.finish(rod,.0008)
        kp=g.cylinder('_knuckle_pin',.009,.058,'polished_steel',g.frame(root,x),inner=.002)
        g.register(kp,pin_id,aid,f'Knuckle pin {i:02d}','polished_steel',remove=(1,0,0),
                   requires=(aid+'.pin_lockplate.front',aid+'.pin_lockplate.rear'),process='ground hollow steel')
        for tag,p,radius,length,inner in [('big',root,.0112,.030,.0091),('small',pin,.0161,.027,.0141)]:
            bush=g.cylinder('_rod_bush',radius,length,'bronze',g.frame(p,x),inner=inner)
            g.register(bush,rod_id+'.bushing.'+tag,aid,f'Rod {i:02d} {tag} end bushing','bronze',remove=(1,0,0),requires=(rod_id,),process='pressed bronze')
    for sign,tag in [(1,'front'),(-1,'rear')]:
        plate=g.cylinder('_knuckle_lockplate',.094,.0018,'forged_steel',g.frame(crank+Vector((sign*.028,0,0)),x),inner=.059)
        screws=[]
        for k in range(4):
            a=math.radians(60+80*k);q=crank+.088*(u*math.cos(a)+v*math.sin(a))
            if sign==1:g.drill(master,q,x,.0022,.070)
            g.drill(plate,q,x,.0026,.070)
            pid=aid+f'.lockplate_screw.{tag}.{k+1}';screws.append(pid)
            g.fastener(pid,aid,g.frame(q+Vector((sign*.029,0,0)),(sign,0,0)),radius=.0025,length=.009)
        g.register(plate,aid+'.pin_lockplate.'+tag,aid,tag.title()+' knuckle pin lock plate','forged_steel',
                   remove=(sign,0,0),requires=screws,process='stamped and ground')
        g.finish(plate,.0001)
    g.register(master,aid+'.master_rod',aid,'One-piece master rod with forked knuckle flange','forged_steel',remove=(1,0,0),
               requires=knuckles+['powerplant.cylinder.01.piston_pin',aid+'.crank.front'],process='forged and bored')
    g.finish(master,.0008)
    bearing=g.cylinder('_master_bearing',.0339,.051,'bronze',big_frame,inner=.0301)
    g.register(bearing,aid+'.master_bearing',aid,'Master rod crankpin bearing','bronze',remove=(1,0,0),requires=(aid+'.master_rod',),process='pressed bearing')
    crankpin=g.cylinder('_crankpin',.030,.155,'polished_steel',big_frame,inner=.009)
    g.register(crankpin,aid+'.crankpin',aid,'Hollow crankpin','polished_steel',remove=(1,0,0),requires=(aid+'.crank.front',),process='ground steel')
    g.finish(crankpin,.0004)
    for sign,tag in [(1,'front'),(-1,'rear')]:
        # Built-up split crankshaft; its two forge halves can be separated for rod service.
        x0=sign*.062
        half=g.cylinder('_cheek_centre',.072,.023,'forged_steel',g.frame((x0,0,0),x))
        g.boolean(half,g.cylinder('_cheek_pin',.043,.023,matrix=g.frame(crank+Vector((x0,0,0)),x)),'UNION')
        g.boolean(half,g.box('_cheek_web',(.023,.078,c['stroke']/2),matrix=g.frame((x0,crank.y*.5,crank.z*.5),(0,0,1))),'UNION')
        shaft_start=.071 if sign>0 else -.200
        shaft_end=.368 if sign>0 else -.071
        shaft=g.cylinder('_journal',.0348,shaft_end-shaft_start,matrix=g.frame(((shaft_start+shaft_end)/2,0,0),x))
        g.boolean(half,shaft,'UNION');g.drill(half,crank+Vector((x0,0,0)),x,.030,.05)
        balance=(crank*-1).normalized();tangent=Vector((0,balance.z,-balance.y))
        weight_frame=g.frame((sign*.0405,0,0),x,tuple(balance))
        weight=g.lathe('_counterweight',[(-.010,.155),(.010,.155),(.010,.074),(-.010,.074)],
                       'forged_steel',weight_frame,64,angle=math.radians(118),phase=math.radians(-59))
        weight_bolts=[]
        for k,ang in enumerate((-28,28)):
            a=math.radians(ang);q=.120*(balance*math.cos(a)+tangent*math.sin(a))
            g.drill(weight,q,x,.0045,.17)
            # A cheek mounting lug extends to the counterweight's real bolt seats.
            lug=g.cylinder('_counterweight_mount_lug',.013,.023,matrix=g.frame(q+Vector((x0,0,0)),x))
            g.boolean(half,lug,'UNION')
            web=beam('_counterweight_web',Vector((x0,0,0)),q+Vector((x0,0,0)),.055,.024,.022,'forged_steel')
            g.boolean(half,web,'UNION');g.drill(half,q,x,.0052,.17)
            pid=aid+f'.counterweight_bolt.{tag}.{k+1}';weight_bolts.append(pid)
            g.fastener(pid,aid,g.frame(q+Vector((sign*.074,0,0)),(sign,0,0)),radius=.005,length=.043)
        g.register(weight,aid+'.counterweight.'+tag,aid,tag.title()+' removable crank counterweight','forged_steel',
                   remove=(sign,0,0),requires=weight_bolts,process='machined forging')
        g.finish(weight,.0008)
        lock=g.cylinder('_crankpin_locknut',.038,.008,'polished_steel',g.frame(crank+Vector((sign*.078,0,0)),x),inner=.0301,segments=12)
        g.register(lock,aid+'.crankpin_lock.'+tag,aid,tag.title()+' crankpin retaining collar','polished_steel',
                   remove=(sign,0,0),requires=('powerplant.crankcase.'+tag,),process='machined threaded collar')
        g.finish(lock,.0003)
        g.register(half,aid+'.crank.'+tag,aid,tag.title()+' crankshaft forging and main journal','forged_steel',remove=(sign,0,0),
                   requires=('powerplant.crankcase.'+tag,aid+'.crankpin_lock.'+tag,aid+'.counterweight.'+tag),process='forged and ground')
        g.finish(half,.0010)
    return records
