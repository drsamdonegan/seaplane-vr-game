"""Removable manifold risers, flexible joints and head intake elbows.

The rear chamber's impeller and carburetor feed remain explicitly unfinished.
All source mutations apply to a new candidate imported from a pinned checkpoint.
"""
import hashlib
import json
import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Matrix,Vector
from . import geometry as g
from . import engine_integration

BASE=Path('D:/SeaplaneVR-Assets/aircraft/warbird-v001')
def config():return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
def machine(obj):
    for mod in list(obj.modifiers):obj.modifiers.remove(mod)
def clean_wires(obj):
    bm=bmesh.new();bm.from_mesh(obj.data)
    bmesh.ops.delete(bm,geom=[e for e in bm.edges if e.is_wire],context='EDGES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_edges],context='VERTS')
    bm.to_mesh(obj.data);bm.free();obj.data.update()
def requires(obj,ids):obj['remove_after']=json.dumps(json.loads(obj['remove_after'])+list(ids))

def tube(points,tangents,outer,inner,matrix,sides):
    """Closed wall with open flow bore and annular end faces."""
    verts=[];faces=[]
    for p,d in zip(points,tangents):
        basis=g.frame(p,d,(0,1,0))
        for radius in (outer,inner):
            verts.extend(tuple(basis@Vector((radius*math.cos(math.tau*j/sides),radius*math.sin(math.tau*j/sides),0))) for j in range(sides))
    for i in range(len(points)-1):
        for j in range(sides):
            k=(j+1)%sides;a=i*2*sides;b=(i+1)*2*sides
            faces.extend([(a+j,a+k,b+k,b+j),(a+sides+k,a+sides+j,b+sides+j,b+sides+k)])
    last=(len(points)-1)*2*sides
    for j in range(sides):
        k=(j+1)%sides
        faces.extend([(j,j+sides,k+sides,k),(last+k,last+k+sides,last+j+sides,last+j)])
    return g.raw_mesh('_hollow_intake_elbow',verts,faces,'black_enamel',matrix)

def build(output):
    c=config();out=Path(output);out.mkdir(parents=True,exist_ok=True)
    source=BASE/c['source']
    if hashlib.sha256(source.read_bytes()).hexdigest()!=c['source_sha256']:raise ValueError('Reviewed source changed')
    bpy.ops.wm.open_mainfile(filepath=str(source))
    studio=bpy.data.collections.get('Review studio')
    if studio:
        for obj in list(studio.objects):bpy.data.objects.remove(obj,do_unlink=True)
    engine_integration.restore_registry()
    g.make_materials({'intake_rubber':{'color':[.014,.017,.016],'metallic':0,'roughness':.68,'grain':520,'bump':.000018}})
    g.assembly('powerplant.induction','Induction outlet pipes','powerplant')
    x=c['manifold_x'];y=c['tangent_offset'];ro=c['pipe_outer_radius'];ri=c['pipe_inner_radius']
    face=c['head_face_x'];end=face-c['head_gasket_thickness']-c['head_flange_thickness'];hz=c['head_port_z']
    # Machine one head, then share that identical casting across all nine cylinders.
    head=g.PARTS['powerplant.cylinder.01.head'];head.data=head.data.copy();machine(head)
    head_root=head.matrix_world.copy();local_hz=hz-.270
    g.boolean(head,g.box('_intake_face_machining',(.080,.073,.073),matrix=head_root@g.frame((face-.040,y,local_hz))))
    g.boolean(head,g.cylinder('_integral_intake_boss',c['head_flange_radius']-.0005,.034,'cast_alloy',
                             head_root@g.frame((face+.017,y,local_hz),(-1,0,0)),segments=96),'UNION')
    g.boolean(head,g.cylinder('_intake_throat',ri,.042,matrix=head_root@g.frame((face+.019,y,local_hz),(1,0,0)),segments=96))
    for sign in (-1,1):g.drill(head,(face+.008,y+sign*c['head_bolt_circle'],local_hz),(1,0,0),c['head_bolt_radius']*.89,.016,head_root)
    clean_wires(head);g.finish(head,.00022)
    for number in range(2,10):g.PARTS[f'powerplant.cylinder.{number:02d}.head'].data=head.data
    housing=g.PARTS['powerplant.rear_joint.housing'];machine(housing)
    rows=[]
    for number in range(1,10):
        root=Matrix.Rotation(-(number-1)*math.tau/9,4,'X')
        aid=f'powerplant.induction.cylinder.{number:02d}'
        g.assembly(aid,f'Cylinder {number:02d} intake connection','powerplant.induction',root)
        def frame(p=(0,0,0),axis=(0,0,1)):return root@g.frame(p,axis)
        def ring(name,r,z0,z1,inner=0,material='machined_alloy'):
            return g.cylinder(name,r,z1-z0,material,frame((x,y,(z0+z1)/2)),inner=inner,segments=96)
        def part(obj,suffix,label,material,after=(),bevel=.00012,axis=(0,0,1)):
            g.register(obj,aid+'.'+suffix,aid,label,material,requires=after,remove=axis)
            if bevel:g.finish(obj,bevel)
            return obj
        g.boolean(housing,ring('_integral_manifold_outlet',c['manifold_boss_radius'],c['manifold_boss_bottom'],c['manifold_boss_top'],material='cast_alloy'),'UNION')
        g.boolean(housing,ring('_outlet_bore',ro+.00025,.210,.274))
        lower=part(ring('_manifold_riser',ro,c['lower_pipe_bottom'],c['lower_pipe_top'],ri),
                   'riser','Straight removable intake riser','machined_alloy',
                   (aid+'.gland_nut',aid+'.boot'))
        packing=part(ring('_outlet_packing',.026,.269,.273,ro+.0001,'intake_rubber'),
                     'packing','Manifold outlet rubber packing','intake_rubber',(aid+'.gland_nut',),bevel=.00006)
        follower=part(ring('_packing_follower',.026,.273,.274,ro+.0001),
                      'follower','Packing follower washer','machined_alloy',(aid+'.gland_nut',),bevel=.00004)
        nut=g.cylinder('_outlet_gland_nut',.0325,.019,'bronze',frame((x,y,.2665)),segments=6)
        for radius,z0,z1 in ((.02615,.2568,.274),(.02115,.2739,.2762)):
            g.boolean(nut,ring('_gland_bore',radius,z0,z1))
        part(nut,'gland_nut','Hexagonal manifold gland nut','bronze',(aid+'.elbow',),bevel=.0002)
        # Split tube joined by a removable flexible sleeve: no impossible rigid
        # elbow constrained by two differently oriented sockets.
        points=[Vector((x,y,c['upper_pipe_bottom']))];tangents=[Vector((0,0,1))]
        controls=[Vector((x,y,c['upper_bend_start'])),Vector((x,y,.455)),
                  Vector((-.200,y,hz)),Vector((end+.0001,y,hz))]
        for i in range(c['curve_samples']+1):
            t=i/c['curve_samples'];u=1-t;p0,p1,p2,p3=controls
            points.append(u**3*p0+3*u*u*t*p1+3*u*t*t*p2+t**3*p3)
            tangents.append(3*u*u*(p1-p0)+6*u*t*(p2-p1)+3*t*t*(p3-p2))
        elbow=tube(points,tangents,ro,ri,root,c['tube_sides'])
        flange=g.cylinder('_welded_head_flange',c['head_flange_radius'],c['head_flange_thickness'],'black_enamel',
                          frame(((end+face-c['head_gasket_thickness'])/2,y,hz),(1,0,0)),inner=ri,segments=96)
        g.boolean(elbow,flange,'UNION')
        gasket=g.cylinder('_head_intake_gasket',c['head_flange_radius']-.0002,c['head_gasket_thickness'],'gasket',
                          frame((face-c['head_gasket_thickness']/2,y,hz),(1,0,0)),inner=ri,segments=96)
        bolts=[]
        for i,sign in enumerate((-1,1),1):
            by=y+sign*c['head_bolt_circle'];bid=aid+f'.head_bolt.{i}';bolts.append(bid)
            for obj in (elbow,gasket):g.drill(obj,((end+face)/2,by,hz),(1,0,0),.00324,.012,root)
            g.fastener(bid,aid,frame((end-.00084,by,hz),(-1,0,0)),radius=.003,length=c['head_bolt_length'])
            g.fastener(aid+f'.head_washer.{i}',aid,frame((end-.00042,by,hz),(-1,0,0)),radius=.003,kind='washer',requires=(bid,))
        clean_wires(elbow)
        part(elbow,'elbow','Bent intake tube with welded head flange','black_enamel',[*bolts,aid+'.boot'],axis=(-1,0,0))
        # Manufacture the identical elbow once; rotated Boolean evaluation of
        # the tiny welded overlap otherwise introduces numerical open seams.
        if number>1:elbow.data=g.PARTS['powerplant.induction.cylinder.01.elbow'].data
        part(gasket,'head_gasket','Cylinder intake flange gasket','gasket',(aid+'.elbow',),bevel=0,axis=(-1,0,0))
        requires(g.PARTS[f'powerplant.cylinder.{number:02d}.head'],[aid+'.elbow'])
        boot=g.lathe('_flexible_intake_joint',[(c['boot_bottom'],.025),(c['boot_top'],.025),
                                            (c['boot_top'],.02112),(c['boot_bottom'],.02112)],
                     'intake_rubber',frame((x,y,0)),96)
        part(boot,'boot','Flexible intake connecting sleeve','intake_rubber',
             (aid+'.clamp.lower',aid+'.clamp.upper'),bevel=.00035)
        g.PARTS[aid+'.boot']['service_motion']='Flexible sleeve can be peeled clear after both clamps are released; deformation is not modeled or accepted.'
        for tag,z in (('lower',.300),('upper',.340)):
            band=g.lathe('_split_intake_clamp',[(-.004,.0263),(.004,.0263),(.004,.0251),(-.004,.0251)],
                         'polished_steel',frame((x,y,z)),96,angle=math.tau-.18,phase=.09)
            for sign in (-1,1):
                g.boolean(band,g.box('_clamp_ear',(.009,.0025,.008),'polished_steel',frame((x+.0285,y+sign*.004,z))),'UNION')
                g.drill(band,(x+.030,y+sign*.004,z),(0,1,0),.00162 if sign==1 else .001335,.003,root)
            g.boolean(band,ring('_clamp_ear_inner_relief',.0251,z-.006,z+.006))
            bid=aid+'.clamp_screw.'+tag
            part(band,'clamp.'+tag,tag.title()+' split intake sleeve clamp','polished_steel',(bid,),bevel=.00008,axis=(1,0,0))
            g.fastener(bid,aid,frame((x+.030,y+.00567,z),(0,1,0)),radius=.0015,length=.0105)
            g.fastener(aid+'.clamp_washer.'+tag,aid,frame((x+.030,y+.00546,z),(0,1,0)),radius=.0015,kind='washer',requires=(bid,))
        lower['connectors']=json.dumps([{'id':aid+'.riser.lower','kind':'sliding_packed_intake','mate':'powerplant.rear_joint.housing.outlet.'+str(number)}])
        rows.append({'cylinder':number,'assembly':aid,'bore_diameter_m':ri*2,'tube_end_gap_m':.010,
                     'head_face':list(root@Vector((face,y,hz))),'manifold_centre':list(root@Vector((x,y,.269))),
                     'parts':sum(pid.startswith(aid+'.') for pid in g.PARTS)})
    clean_wires(housing);g.finish(housing,.0005)
    requires(housing,[f'powerplant.induction.cylinder.{n:02d}.riser' for n in range(1,10)])
    g.ASSEMBLIES['powerplant.rear_joint']['unfinished_induction']='Nine outlet bores and intake pipes installed; distribution impeller/drive and carburetor inlet remain unfinished.'
    g.ASSEMBLIES['powerplant']['known_unresolved_head_contacts']='Whole-head surface checks flag inherited valve and spark-plug contacts on all nine cylinders; dedicated correction remains required.'
    summary=g.export_manifest(out/'induction-manifest.json',{
        'source_files':[{'path':str(source),'sha256':c['source_sha256']}],'outlets':rows,
        'known_incomplete':['Inherited whole-head valve/spark-plug contacts require a dedicated correction; new intake-region checks do not accept the whole head.',
                            'Distribution impeller, drive, casing changes and carburetor feed remain unfinished.',
                            'Flexible sleeve deformation and complete tool/hand service paths are not accepted.',
                            'Ignition, starter, complete fuel/oil/electrical/cooling connections, engine mounts and full aircraft remain unfinished.',
                            'Source construction only; no new Unreal gameplay, runtime LODs, UVs or final finish.']})
    path=out/'Warbird-engine-intake-pipes.blend';bpy.ops.wm.save_as_mainfile(filepath=str(path))
    return {**summary,'source':str(path)}
