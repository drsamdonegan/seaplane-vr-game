"""Blender MCP: stratified limestone volumes, authored as one cliff section."""
from pathlib import Path
import bpy,bmesh,numpy as np,math,json,hashlib,random
from mathutils import Vector,noise
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/cliff-structure-v8/CliffStructure.blend'
OUT=ROOT/'artifacts/environment/cliff-mass-v5'

def main(revision=5):
    global OUT
    assert revision in [5,6,7]
    OUT=ROOT/('artifacts/environment/cliff-mass-v'+str(revision))
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
    assert not OUT.exists()
    wall=bpy.data.objects['SM_NAV_InteriorCliff_01'];rng=random.Random(92751)
    angles=np.linspace(-56,-14,169);fits=[];tops=[];offsets=[]
    for a in angles:
        samples=[];direction=Vector((math.cos(math.radians(a)),math.sin(math.radians(a)),0))
        for z in np.arange(-2,42,.5):
            hit,p,n,f=wall.ray_cast(Vector((0,100,float(z))),direction,distance=350)
            if not hit:break
            samples.append((z,math.hypot(p.x,p.y-100)))
        assert len(samples)>45
        a0=np.array(samples);fit=np.polyfit(a0[:,0],a0[:,1],1)
        fits.append(fit);tops.append(a0[-1,0]-1)
        offsets.append(float(np.max(np.polyval(fit,a0[:,0])-a0[:,1])))
    fits=np.array(fits)
    # Smooth the broad inclination across local shelf/overhang discontinuities.
    for column in range(2):fits[:,column]=np.convolve(np.pad(fits[:,column],6,mode='edge'),np.ones(13)/13,mode='valid')
    offset=float(max(offsets))+1.0
    vertices=[];faces=[];blocks=0
    beds=[-2,-.2,1.1,2.5,3.4,5.3,6.1,7.5,9.6,10.7,12.1,14.4,15.2,16.7,18.5,20.8,21.8,23.5,25.8,26.7,28.1,30.4,31.5,33,35,37]
    lo,hi=math.radians(-56)*100,math.radians(-14)*100
    sectors=[(lo,hi,1.,0.,0.)] if revision<7 else [(lo,lo+18,1.1,0.,-2.6),(lo+18,lo+33,.82,.9,-.5),(lo+33,lo+55,1.18,-.6,-3.9),(lo+55,hi,.94,.3,-1.8)]
    runs=[(left,right,j,bottom*scale+shift,top*scale+shift,depth) for left,right,scale,shift,depth in sectors for j,(bottom,top) in enumerate(zip(beds,beds[1:]))]
    for section_left,section_right,j,bottom,top,section_depth in runs:
        cuts=[section_left];x=section_left
        while x<section_right:
            x=min(section_right,x+rng.uniform(1.3,4.5));cuts.append(x)
        for i,(left,right) in enumerate(zip(cuts,cuts[1:])):
            if right-left<.3:continue
            centre=(left+right)/2;angle=math.degrees(centre/100)
            crown=float(np.interp(angle,angles,tops));ztop=min(top,crown)
            if ztop-bottom<.25:continue
            lean=rng.uniform(-.23,.23);gap=.025;depth=rng.uniform(.1,.7)
            tilt=rng.uniform(-.12,.12);roll=rng.uniform(-.08,.08)
            chart=[(left+gap,bottom+.018),(right-gap,bottom+.018),(right-gap+lean,ztop-.018),(left+gap+lean,ztop-.018)]
            ring=[]
            for u,z in chart:
                a=math.degrees(u/100)
                z+=.1*math.sin(u*.11)+.028*(u-centre)
                fitted=float(np.interp(a,angles,fits[:,0])*z+np.interp(a,angles,fits[:,1]))
                hit,p,n,f=wall.ray_cast(Vector((0,100,float(z))),Vector((math.cos(u/100),math.sin(u/100),0)),distance=350)
                old=math.hypot(p.x,p.y-100) if hit else fitted
                edge=min(1,max(0,(u-lo)/4),max(0,(hi-u)/4),max(0,(crown-z)/3))
                front=min(old-.18,fitted-offset-depth+section_depth+tilt*(u-centre)+roll*(z-bottom))
                front=old+.15+(front-old-.15)*edge
                ring.append((u,z,front,old+1.2))
            base=len(vertices)
            for side in [2,3]:
                for row in ring:
                    u,z=row[:2];r=row[side];vertices.append((r*math.cos(u/100),100+r*math.sin(u/100),z))
            faces.extend([tuple(base+k for k in f) for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]])
            blocks+=1
    mesh=bpy.data.meshes.new('StratifiedCliff01');mesh.from_pydata(vertices,[],faces);mesh.update()
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.bevel(bm,geom=list(bm.edges),offset=.045 if revision==5 else .14,segments=1,affect='EDGES',clamp_overlap=True)
    if revision>=6:
        for iteration in range(3):
            edges=[e for e in bm.edges if e.calc_length()>.5]
            bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
        for v in bm.verts:
            x,y,z=v.co;u=math.atan2(y-100,x)*100;r=math.hypot(x,y-100)
            # Shared erosion field bends bedding continuously across blocks.
            vertical=.4*noise.noise(Vector((u*.12,z*.09,19)))+.065*noise.noise(Vector((u*1.7,z*1.3,41)))
            broad=1.5*noise.noise(Vector((u*.055,z*.045,23)))
            rough=.19*noise.noise(Vector((u*1.7,z*2.1,37)))+.07*noise.noise(Vector((u*4.3,z*4.1,43)))
            delta=broad+rough
            if revision>=7:delta+=.65*noise.noise(Vector((u*.28,z*.16,71)))
            v.co=(x+delta*x/r,y+delta*(y-100)/r,z+vertical)
    bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free();mesh.update()
    if revision>=6:
        for polygon in mesh.polygons:polygon.use_smooth=True
    mesh.set_sharp_from_angle(angle=math.radians(40))
    o=bpy.data.objects.new('SM_CliffMass_01',mesh);bpy.context.scene.collection.objects.link(o)
    OUT.mkdir(parents=True)
    for im in bpy.data.images:
        if im.filepath:im.filepath=bpy.path.abspath(im.filepath)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffMass.blend'))
    result=dict(result='SOURCE_CANDIDATE',blocks=blocks,vertices=len(mesh.vertices),triangles=len(mesh.polygons),bed_heights=beds,source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),native_changed=False)
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');return result
