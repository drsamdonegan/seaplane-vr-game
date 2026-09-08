"""Blender MCP: whole-leaf outlines and separate wood LODs for a coastal crown."""
from pathlib import Path
import hashlib,importlib.util,json,math,os
import bpy,bmesh
import numpy as np
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def module(name,file):
    spec=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
    p=json.loads((ROOT/'scripts/game/broadleaf_forest.json').read_text());assert p['stage']=='SOURCE_DERIVATIVE_DEFINED' and p['source_cycles_used']==0
    assert Path(bpy.data.filepath)==ROOT/'artifacts/environment/forest-source-review/ForestSourceReview.blend'
    out=ROOT/p['source_directory'];assert not out.exists();out.mkdir(parents=True)
    source=bpy.data.objects['island_tree_02_LOD1'];mesh=source.data
    assert len(mesh.loop_triangles)==322050 and len(mesh.materials)==3 and len(mesh.uv_layers)==1
    fit=json.loads((ROOT/'gates/forest-source/island_tree_02-leaf-fit.json').read_text());assert not fit['preserved_faces']
    C=module('_broadleaf_outline','pine_foliage_cards.py');P=module('_broadleaf_export','prepare_pine_material_source.py')
    normals=np.asarray([tuple(n.vector) for n in mesh.corner_normals],dtype=np.float32)
    leaves=[];fallbacks=0
    for card in fit['cards']:
        try:
            outline=C.preserve_uv_outline(mesh,card)
            # Keep the actual original boundary vertices and normals, not the planar fit.
            points={}
            for face_index in card['source_faces']:
                face=mesh.polygons[face_index]
                for i in face.loop_indices:
                    uv=tuple(mesh.uv_layers.active.data[i].uv);key=tuple(round(x,7) for x in uv)
                    points[key]=(tuple(mesh.vertices[mesh.loops[i].vertex_index].co),normals[i].tolist())
            xyz=[];ns=[]
            for uv in outline['uvs']:
                co,n=points[tuple(round(x,7) for x in uv)];xyz.append(co);ns.append(n)
            leaves.append([(xyz,outline['uvs'],ns)])
        except AssertionError:
            fallbacks+=1;parts=[]
            for face_index in card['source_faces']:
                face=mesh.polygons[face_index];parts.append(([tuple(mesh.vertices[i].co) for i in face.vertices],[tuple(mesh.uv_layers.active.data[i].uv) for i in face.loop_indices],[normals[i].tolist() for i in face.loop_indices]))
            leaves.append(parts)
    mats=list(mesh.materials);mat=mats[1].copy();mat.name='Broadleaf_Leaves_Runtime';nodes,links=mat.node_tree.nodes,mat.node_tree.links;nodes.clear()
    output=nodes.new('ShaderNodeOutputMaterial');bsdf=nodes.new('ShaderNodeBsdfPrincipled');links.new(bsdf.outputs['BSDF'],output.inputs['Surface'])
    images={suffix:next(img for img in bpy.data.images if img.name=='island_tree_02_leaves_'+suffix+'.png') for suffix in ['diff','rough','nor_gl','alpha']}
    tex={}
    for suffix,img in images.items():n=nodes.new('ShaderNodeTexImage');n.image=img;tex[suffix]=n
    gain=nodes.new('ShaderNodeMixRGB');gain.blend_type='MULTIPLY';gain.inputs[0].default_value=1;gain.inputs[2].default_value=p['leaf_tint'];links.new(tex['diff'].outputs['Color'],gain.inputs[1]);links.new(gain.outputs[0],bsdf.inputs['Base Color'])
    links.new(tex['rough'].outputs['Color'],bsdf.inputs['Roughness']);links.new(tex['alpha'].outputs['Color'],bsdf.inputs['Alpha'])
    normal=nodes.new('ShaderNodeNormalMap');links.new(tex['nor_gl'].outputs['Color'],normal.inputs['Color']);links.new(normal.outputs['Normal'],bsdf.inputs['Normal']);bsdf.inputs['IOR'].default_value=1.45;bsdf.inputs['Specular IOR Level'].default_value=.3
    mats[1]=mat;made=[];rows=[]
    for lod in range(4):
        verts=[];faces=[];uvs=[];ns=[];roles=[]
        for role,key in [(0,'trunk_reduction'),(2,'branch_reduction')]:
            obj=source.copy();obj.data=mesh.copy();bpy.context.scene.collection.objects.link(obj)
            bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index!=role],context='FACES');bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(obj.data);bm.free()
            bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
            mod=obj.modifiers.new('Independent wood role reduction','DECIMATE');mod.ratio=p[key][lod];mod.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=mod.name)
            wood=obj.data;base=len(verts);verts.extend(tuple(v.co) for v in wood.vertices);wood_normals=[tuple(n.vector) for n in wood.corner_normals]
            for face in wood.polygons:
                faces.append(tuple(base+i for i in face.vertices));uvs.append([tuple(wood.uv_layers.active.data[i].uv) for i in face.loop_indices]);ns.append([wood_normals[i] for i in face.loop_indices]);roles.append(role)
            bpy.data.objects.remove(obj,do_unlink=True);bpy.data.meshes.remove(wood)
        wood_triangles=sum(len(f)-2 for f in faces);leaf_count=0
        for i,parts in enumerate(leaves):
            if ((i*2654435761)&0xffffffff)%p['leaf_stride'][lod]:continue
            all_xyz=np.concatenate([np.asarray(xyz) for xyz,uv,n in parts]);center=all_xyz.mean(0);leaf_count+=1
            for xyz,uv,n in parts:
                xyz=(np.asarray(xyz)-center)*p['leaf_size'][lod]+center;base=len(verts);verts.extend(xyz.tolist());faces.append(tuple(range(base,base+len(xyz))));uvs.append(uv);ns.append(n);roles.append(1)
        name='SM_CoastalCrown_02'+('_LOD'+str(lod) if lod else '');final=bpy.data.meshes.new(name);final.from_pydata(verts,[],faces)
        for material in mats:final.materials.append(material)
        layer=final.uv_layers.new(name='UVMap')
        for face,role,uv in zip(final.polygons,roles,uvs):
            face.material_index=role;face.use_smooth=True
            for loop,value in zip(face.loop_indices,uv):layer.data[loop].uv=value
        final.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',np.concatenate([np.asarray(n,dtype=np.float32) for n in ns]).ravel());final.update()
        obj=bpy.data.objects.new(name,final);bpy.context.scene.collection.objects.link(obj);obj.hide_render=lod!=0;made.append(obj)
        data=P.snapshot(final);np.savez_compressed(out/(name+'.npz'),**data);cm=data['xyz']*[100,-100,100]
        rows.append(dict(name=name,lod=lod,triangles=len(data['faces']),leaf_components=leaf_count,wood_triangles=wood_triangles,bounds_unreal_cm=[cm.min(0).tolist(),cm.max(0).tolist()],materials=[m.name for m in mats]))
    for original in ['island_tree_02_LOD1','tree_small_02_LOD1']:bpy.data.objects[original].hide_render=True
    scene=bpy.context.scene;camera=scene.camera;views=[]
    for lod in [0,2,3]:
        for j,obj in enumerate(made):obj.hide_render=j!=lod
        for view in p['review']['views']:
            camera.location=view['eye'];camera.rotation_euler=(Vector(view['target'])-camera.location).to_track_quat('-Z','Y').to_euler();name='lod'+str(lod)+'-'+view['name'];scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True);views.append(name)
    for j,obj in enumerate(made):obj.hide_render=j!=0
    for obj,row in zip(made,rows):P.export(obj,out/(row['name']+'.fbx'))
    scene.unit_settings.scale_length=1;bpy.ops.wm.save_as_mainfile(filepath=str(out/'CoastalCrown.blend'))
    result=dict(result='BROADLEAF_SOURCE_DERIVATIVE_SAVED',pid=os.getpid(),dirty_after_save=bpy.data.is_dirty,source='island_tree_02',leaf_components=len(leaves),outline_fallback_components=fallbacks,leaf_boundaries_original_positions_before_density_scaling=True,lods=rows,views=views,material_adaptation='Camera-independent leaf albedo tint; source textures/alpha/normal/roughness. Opaque wood source material graphs retained. Native two-sided foliage transmission still to be reviewed.',files={f.name:sha(f) for f in out.iterdir() if f.is_file()})
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n');return result
