"""Machined crankcase castings with actual cylinder and through-bolt interfaces."""
import math
from mathutils import Vector
from . import geometry as g


def build(c):
    aid='powerplant.crankcase';g.assembly(aid,'Crankcase and front drive','powerplant')
    cc=c['case'];cy=c['cylinder'];outer=c['case_outer_radius'];inner=c['case_inner_radius']
    x_axis=g.frame((0,0,0),(1,0,0),(0,1,0))
    castings={}
    bolts=[]
    cylinders=[]
    for i in range(c['cylinders']):
        angle=math.tau*i/c['cylinders'];rad=Vector((0,math.sin(angle),math.cos(angle)))
        cylinders.append((rad,g.frame(rad*c['cylinder_base_radius'],rad,(1,0,0))))
    for sign,name in [(-1,'rear'),(1,'front')]:
        profile=[(cc['split_gap']/2,outer),(.112,outer),(.134,.252),(.146,.195),(.160,.108),
                 (.160,.065),(.137,.065),(.126,.178),(.111,inner),(cc['split_gap']/2,inner)]
        if sign<0:profile=[(-z,r) for z,r in reversed(profile)]
        body=g.lathe('_case',profile,'cast_alloy',x_axis,144)
        # The integral bosses are split with their parent casting after union.
        for rad,cm in cylinders:
            boss=g.cylinder('_cylinder_mount_boss',cc['boss_radius'],cc['boss_depth'],
                             matrix=g.frame(rad*(c['cylinder_base_radius']-cc['boss_depth']/2-.0006),rad,(1,0,0)))
            g.boolean(body,boss,'UNION')
        for i in range(c['cylinders']):
            a=math.tau*(i+.5)/c['cylinders'];p=Vector((sign*.114,.252*math.sin(a),.252*math.cos(a)))
            g.boolean(body,g.cylinder('_through_bolt_pad',.010,.034,matrix=g.frame(p,(1,0,0))),'UNION')
        # Trim all bosses exactly at the mating plane; no hidden double casting.
        clip=g.box('_split_halfspace',(.8,1.4,1.4),matrix=g.frame((-sign*(.4-cc['split_gap']/2),0,0)))
        g.boolean(body,clip)
        for rad,cm in cylinders:
            g.drill(body,rad*outer,rad,cy['barrel_wall_radius']+.0004,.145)
            for j in range(cy['flange_bolts']):
                a=math.tau*(j+.5)/cy['flange_bolts'];r=cy['flange_bolt_circle']
                local=Vector((r*math.cos(a),r*math.sin(a),-.012))
                if sign*local.x>0:
                    g.drill(body,cm@local,rad,cy['flange_bolt_radius']*.89,.030)
        for i in range(c['cylinders']):
            a=math.tau*(i+.5)/c['cylinders'];p=Vector((0,cc['tie_bolt_circle']*math.sin(a),cc['tie_bolt_circle']*math.cos(a)))
            g.drill(body,p,(1,0,0),cc['tie_bolt_radius']*1.06,.32)
        castings[name]=body

    for i in range(c['cylinders']):
        a=math.tau*(i+.5)/c['cylinders'];r=cc['tie_bolt_circle'];rad=Vector((0,math.sin(a),math.cos(a)))
        p=rad*r;bid=aid+f'.tie_bolt.{i+1:02d}';nid=aid+f'.tie_nut.{i+1:02d}';bolts.extend([bid,nid])
        g.fastener(bid,aid,g.frame(p+Vector((.133,0,0)),(1,0,0)),radius=cc['tie_bolt_radius'],length=.274,requires=(nid,))
        g.fastener(nid,aid,g.frame(p+Vector((-.138,0,0)),(-1,0,0)),radius=cc['tie_bolt_radius'],kind='nut')
        for sign,tag in [(1,'front'),(-1,'rear')]:
            g.fastener(aid+f'.tie_washer.{i+1:02d}.'+tag,aid,g.frame(p+Vector((sign*.132,0,0)),(1,0,0)),
                       radius=cc['tie_bolt_radius'],kind='washer',requires=(bid,nid))

    nose=g.lathe('_nose',[(.152,.102),(.169,.108),(.182,.108),(.190,.101),(.238,.082),
                          (.301,.067),(.309,.061),(.309,.045),(.281,.045),
                          (.281,.052),(.232,.067),(.179,.090),(.152,.090)],'cast_alloy',x_axis,144)
    nose_bolts=[]
    for i in range(12):
        a=math.tau*i/12;p=Vector((.182,.098*math.cos(a),.098*math.sin(a)))
        g.drill(nose,(.165,p.y,p.z),(1,0,0),.0043,.070)
        # Machine a flat bolt seat through the tapered nose wall. Merely drilling
        # the shank leaves the head buried inside the sloping casting.
        g.drill(nose,(.212,p.y,p.z),(1,0,0),.0075,.060)
        g.drill(castings['front'],(.147,p.y,p.z),(1,0,0),.0036,.031)
        pid=aid+f'.nose_bolt.{i+1:02d}';nose_bolts.append(pid)
        g.fastener(pid,aid,g.frame(p,(1,0,0)),radius=.004,length=.044)
    g.drill(castings['front'],(.158,0,0),(1,0,0),.1025,.012)
    g.register(nose,aid+'.nose',aid,'Front drive nose housing','cast_alloy',remove=(1,0,0),requires=nose_bolts,process='cast alloy')
    g.finish(nose,.0006)
    for name,body in castings.items():
        req=bolts+[f'powerplant.cylinder.{i+1:02d}.barrel' for i in range(c['cylinders'])]
        if name=='front':req+=[aid+'.nose']
        g.register(body,aid+'.'+name,aid,name.title()+' crankcase casting','cast_alloy',
                   remove=(1 if name=='front' else -1,0,0),requires=req,process='cast and machined')
        g.finish(body,.0007)
    for tag,x,r in [('front',.291,.0449),('rear',-.144,.0649)]:
        b=g.cylinder('_bearing',r,.019,'bronze',g.frame((x,0,0),(1,0,0)),inner=.035)
        g.register(b,aid+'.bearing.'+tag,aid,tag.title()+' main bearing','bronze',remove=(1,0,0),requires=(aid+'.nose' if tag=='front' else aid+'.rear',))
    gasket=g.cylinder('_nose_gasket',.107,.0005,'gasket',g.frame((.1598,0,0),(1,0,0)),inner=.0895)
    for i in range(12):
        a=math.tau*i/12;g.drill(gasket,(.16,.098*math.cos(a),.098*math.sin(a)),(1,0,0),.0043,.006)
    g.register(gasket,aid+'.nose_gasket',aid,'Front housing gasket','gasket',remove=(1,0,0),requires=(aid+'.nose',))
    return castings
