"""Reviewed Blender source to explicit cm FBX and matching static surface samples."""
from pathlib import Path
import bpy,numpy as np,json,gzip,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;SOURCE=H/'HomeShoreFoot.blend'

def main():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==SOURCE.resolve();sh=hashlib.sha256(SOURCE.read_bytes()).hexdigest();o=bpy.data.objects['HomeShoreFoot01']
    d=np.load(H/'geometry.npz');v=d['vertices'];f=d['triangles'];ov=d['previous_vertices'];of=d['previous_triangles'];old=BVHTree.FromPolygons(ov.tolist(),of.tolist(),all_triangles=True);new=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
    def native(p):return [p[0]*100,-9025-p[1]*100,p[2]*100]
    world=json.loads(gzip.decompress((H.with_name('home-shore-planting-v001')/'world-after.json.gz').read_bytes()));changes=[];near=[]
    for ap,a in world['actors'].items():
        if not a['label'].startswith('HomeArt_Dressing_'):continue
        for cp,c in a['components'].items():
            if not c.get('instance_count'):continue
            assert c['world_transform']==[0.,0.,0.,0.,0.,0.,1.,1.,1.,1.]
            for i,t in enumerate(c['instance_local_transforms']):
                x,y,z=t[:3];p=Vector((x/100,-(y+9025)/100,z/100));start=p+Vector((0,0,1));po,_,_,_=old.ray_cast(start,Vector((0,0,-1)),2)
                if po is None or abs(po.z-p.z)>.6:continue
                pn,normal,_,_=new.ray_cast(start,Vector((0,0,-1)),2)
                if pn is None:raise RuntimeError(('Root loses support',a['label'],i))
                dz=pn.z-po.z
                if abs(dz)<.002:continue
                nt=list(t);nt[2]+=dz*100
                row=dict(actor=ap,component=cp,label=a['label'],index=i,before=t,after=nt,old_surface_cm=native(po),new_surface_cm=native(pn),offset_m=p.z-po.z)
                changes.append(row)
                if pn.z<0 and 'grass' in a['label']:near.append(row)
    (H/'root-adjustments.json').write_text(json.dumps(dict(changes=changes,grass_below_water=near),indent=2))
    # Bounded vertical samples cover the edited shelf; short reverse rays verify
    # the existing double-sided collision policy as well.
    rays=[]
    for x in np.arange(-64,-5,5):
        for y in np.arange(46,99,3):
            p,n,_,_=new.ray_cast(Vector((float(x),float(y),3)),Vector((0,0,-1)),6)
            if p is None:continue
            po,_,_,_=old.ray_cast(Vector((float(x),float(y),3)),Vector((0,0,-1)),6)
            if po is None or abs(po.z-p.z)<.003:continue
            for sign in [1,-1]:rays.append(dict(start_cm=native(p+n*.3*sign),end_cm=native(p-n*.3*sign),expected_cm=native(p)))
    for row in changes:
        p=row['new_surface_cm'];rays.append(dict(start_cm=[p[0],p[1],p[2]+40],end_cm=[p[0],p[1],p[2]-40],expected_cm=p))
    assert len(rays)>20;(H/'contact-rays.json').write_text(json.dumps(rays,indent=2))
    for other in list(bpy.data.objects):
        if other!=o:bpy.data.objects.remove(other,do_unlink=True)
    o.data.vertices.foreach_set('co',(np.array([p.co[:] for p in o.data.vertices])*100).ravel());o.data.update();o.hide_set(False);o.hide_viewport=False;o.hide_render=False;o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01;out=H/(o.name+'.fbx');assert not out.exists()
    assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(out),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
    from io_scene_fbx import parse_fbx
    tree,_=parse_fbx.parse(str(out));objects=next(e for e in tree.elems if e.id==b'Objects');g=next(e for e in objects.elems if e.id==b'Geometry');fv=np.array(next(e for e in g.elems if e.id==b'Vertices').props[0]).reshape(-1,3);idx=np.array(next(e for e in g.elems if e.id==b'PolygonVertexIndex').props[0]);assert (idx<0).sum()==len(f) and abs(fv-v*100).max()<.002
    report=dict(result='RAW_CENTIMETRE_FBX_VERIFIED',file=str(out),sha256=hashlib.sha256(out.read_bytes()).hexdigest(),source_sha256=sh,vertices=len(v),triangles=len(f),bounds_cm=[fv.min(0).tolist(),fv.max(0).tolist()],root_adjustments=len(changes),grass_below_water=len(near),max_root_delta_cm=max(abs(r['after'][2]-r['before'][2]) for r in changes),contact_rays=len(rays))
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty and hashlib.sha256(SOURCE.read_bytes()).hexdigest()==sh;(H/'export.json').write_text(json.dumps(report,indent=2));return report
