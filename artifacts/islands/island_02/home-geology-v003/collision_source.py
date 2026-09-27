"""Blender MCP: replace only the inspected above-water faces in both colliders."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
H=Path(__file__).parent

def inspect():
    assert not bpy.data.is_dirty
    result=dict(file=bpy.data.filepath,dirty=bpy.data.is_dirty,objects=[o.name for o in bpy.data.objects])
    (H/'blender-integration-inspection.json').write_text(json.dumps(result,indent=2));return result

def main():
    assert not bpy.data.is_dirty
    source=H/'HomeEastGeology.blend';proof=json.loads((H/'export.json').read_text());assert hashlib.sha256(source.read_bytes()).hexdigest()==proof['source_sha256']
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    render=bpy.data.objects['SM_HomeEastGeology01'];v=np.array([v.co[:] for v in render.data.vertices]);f=np.array([p.vertices[:] for p in render.data.polygons],int);assert len(f)==787088
    rows=[];made=[]
    for kind in ['COLQ','COLV']:
        vv=[v];ff=[f];offset=len(v);preserved=[];ids=[]
        for name in ['OuterCliff_R','OuterCliff_Rear_R']:
            d=np.load(H/(kind+'_'+name+'-source.npz'));keep=np.ones(len(d['triangles']),bool);keep[d['replace_faces']]=False
            vv.append(d['vertices']);ff.append(d['triangles'][keep]+offset);offset+=len(d['vertices']);ids.extend(d['original_above_face_ids'].tolist())
            preserved.append(dict(name=name,triangles=int(keep.sum()),source_sha256=hashlib.sha256((H/(kind+'_'+name+'-source.npz')).read_bytes()).hexdigest()))
        assert len(ids)==17542 and len(set(ids))==17542
        vertices=np.vstack(vv);faces=np.vstack(ff);used=np.unique(faces);remap=np.full(len(vertices),-1,int);remap[used]=np.arange(len(used));vertices=vertices[used];faces=remap[faces]
        name=kind+'_HomeEastGeology03';mesh=bpy.data.meshes.new(name);mesh.from_pydata(vertices.tolist(),[],faces.tolist());mesh.update();ob=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(ob);made.append(ob)
        actual=np.array([p.co[:] for p in mesh.vertices]);delta=float(np.max(np.linalg.norm(actual-vertices,axis=1)));assert delta<.00005
        # The render surface is copied verbatim; remaining old source triangles
        # are preserved apart from the normal Blender float-coordinate roundoff.
        assert np.array_equal(actual[faces[:len(f)]],v[f])
        rows.append(dict(name=name,triangles=len(faces),render_triangles=len(f),preserved=preserved,maximum_coordinate_roundoff_m=delta,render_surface_exact=True))
        ob.hide_render=True
    bpy.data.objects.remove(bpy.data.objects['Previous_HomeEast'],do_unlink=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(H/'HomeEastCollision.blend'),compress=True)
    collision_hash=hashlib.sha256((H/'HomeEastCollision.blend').read_bytes()).hexdigest()
    for other in bpy.context.selected_objects:other.select_set(False)
    for ob,row in zip(made,rows):
        ob.select_set(True);bpy.context.view_layer.objects.active=ob;coords=np.array([v.co[:] for v in ob.data.vertices]);ob.data.vertices.foreach_set('co',(coords*100).ravel());ob.data.update()
        bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
        file=H/(ob.name+'.fbx')
        assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(file),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=False,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        from io_scene_fbx import parse_fbx
        tree,_=parse_fbx.parse(str(file));objects=next(e for e in tree.elems if e.id==b'Objects');g=next(e for e in objects.elems if e.id==b'Geometry');fv=np.array(next(e for e in g.elems if e.id==b'Vertices').props[0]).reshape(-1,3);indices=np.array(next(e for e in g.elems if e.id==b'PolygonVertexIndex').props[0]);assert int((indices<0).sum())==row['triangles'];assert np.abs(fv-np.array([p.co[:] for p in ob.data.vertices])).max()<.01
        row.update(file=str(file),sha256=hashlib.sha256(file.read_bytes()).hexdigest(),bounds_cm=[fv.min(0).tolist(),fv.max(0).tolist()]);ob.select_set(False)
    bpy.ops.wm.open_mainfile(filepath=str(H/'HomeEastCollision.blend'),load_ui=False,use_scripts=False)
    result=dict(result='MATCHING_COLLISION_SOURCE_AND_FBX_VERIFIED',source_sha256=collision_hash,rows=rows,native_import_pending=True)
    (H/'collision-export.json').write_text(json.dumps(result,indent=2));return result
