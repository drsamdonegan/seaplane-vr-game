"""Second structural trial: continuous radial field with a face-quality line search."""
from pathlib import Path
import bpy, json, math, hashlib
import numpy as np
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/cliff-structure-v2'

def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)

def prepare():
    source=ROOT/'artifacts/environment/cliff-projection-v1/CliffProjection.blend'
    assert not OUT.exists(),'Preserve existing trial'
    bpy.ops.wm.open_mainfile(filepath=str(source))
    o=bpy.data.objects['SM_NAV_InteriorCliff_02_A'];mesh=o.data
    assert np.allclose(o.matrix_world,np.eye(4))
    old=np.array([v.co[:] for v in mesh.vertices],dtype=np.float64)
    faces=np.array([p.vertices[:] for p in mesh.polygons],dtype=np.int32)
    assert faces.shape[1]==3
    edges={}
    for p in mesh.polygons:
        for e in p.edge_keys:edges[e]=edges.get(e,0)+1
    boundary=sorted({i for e,n in edges.items() if n==1 for i in e})
    # A smooth envelope sampled from lower and upper visible wall contours.
    angles=np.linspace(50,90,161);radii=[]
    for angle in angles:
        direction=Vector((math.cos(math.radians(angle)),math.sin(math.radians(angle)),0))
        row=[]
        for z in [5,34]:
            hit,loc,_,_=o.ray_cast(Vector((0,100,z)),direction,distance=500)
            row.append(math.hypot(loc.x,loc.y-100) if hit else float('nan'))
        radii.append(row)
    radii=np.array(radii)
    for j in range(2):
        valid=np.isfinite(radii[:,j]);assert valid.sum()>120
        radii[:,j]=np.interp(angles,angles[valid],radii[valid,j])
        radii[:,j]=np.convolve(np.pad(radii[:,j],(4,4),mode='edge'),np.ones(9)/9,mode='valid')
    x=old[:,0];y=old[:,1]-100;z=old[:,2];r=np.hypot(x,y);theta=np.degrees(np.arctan2(y,x))
    low=np.interp(theta,angles,radii[:,0]);high=np.interp(theta,angles,radii[:,1])
    envelope=low+(high-low)*np.clip((z-5)/29,0,1)
    weight=smooth(57,63,theta)*(1-smooth(78,84,theta))*smooth(5,10,z)*(1-smooth(28,34,z))
    # Unlike trial1, every nearby vertex receives a continuous distance-weighted field.
    weight*=1-smooth(3,8,np.abs(r-envelope))
    weight[boundary]=0
    relief=.32*np.sin(x*.22+np.sin(z*.13))+.13*np.sin(x*.61+z*.31)
    delta=np.clip(envelope+relief-r,-2.5,2.5)*weight
    movement=np.column_stack((x/np.maximum(r,1),y/np.maximum(r,1),np.zeros_like(r)))*delta[:,None]
    def cross(v):return np.cross(v[faces[:,1]]-v[faces[:,0]],v[faces[:,2]]-v[faces[:,0]])
    original_cross=cross(old);original_len=np.linalg.norm(original_cross,axis=1);valid=original_len>1e-9
    attempts=[]
    for alpha in [1,.75,.5,.25,.125,.0625]:
        new=old+movement*alpha;c=cross(new);length=np.linalg.norm(c,axis=1)
        cosine=np.sum(c*original_cross,axis=1)/np.maximum(length*original_len,1e-30)
        rotated=int(np.sum((cosine<.05)&valid));collapsed=int(np.sum((length<original_len*.1)&valid))
        attempts.append(dict(alpha=alpha,faces_rotated_over_87_degrees=rotated,faces_under_tenth_original_area=collapsed))
        if not rotated and not collapsed:break
    else:raise RuntimeError('No safe deformation step; do not save a candidate')
    assert np.array_equal(new[boundary],old[boundary])
    fixed=(z<=5)|(z>=34)|(theta<=57)|(theta>=84)
    assert np.array_equal(new[fixed],old[fixed])
    for v,co in zip(mesh.vertices,new):v.co=co
    mesh.update()
    mat=bpy.data.materials.new('StructureNeutralClay');mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.4,.4,.4,1);bs.inputs['Roughness'].default_value=.9
    bpy.context.scene.view_layers[0].material_override=mat
    OUT.mkdir(parents=True);bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffStructure.blend'))
    proof=dict(source_cycle=2,source_cap=3,native_cycles=0,changed_vertices=int(np.sum(np.linalg.norm(new-old,axis=1)>1e-6)),max_displacement_m=float(np.max(np.linalg.norm(new-old,axis=1))),line_search=attempts,accepted_step=alpha,boundary_vertices_preserved=len(boundary),shore_rim_and_sector_exterior_preserved=True,topology_unchanged=True,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),candidate_sha256=hashlib.sha256((OUT/'CliffStructure.blend').read_bytes()).hexdigest(),verdict='PENDING_VISUAL_REVIEW',runtime_collision_accepted=False)
    (OUT/'manifest.json').write_text(json.dumps(proof,indent=2)+'\n')
    return proof

def render():
    s=bpy.context.scene;s.camera.location=(0,100,3);s.camera.rotation_euler=(Vector((110,235,20))-s.camera.location).to_track_quat('-Z','Y').to_euler()
    s.cycles.device='CPU';s.cycles.samples=16;s.render.threads_mode='FIXED';s.render.threads=8
    s.render.filepath=str(ROOT/'gates/cliff-structure/trial2-clay.png');bpy.ops.render.render(write_still=True)
    return dict(render=s.render.filepath)
