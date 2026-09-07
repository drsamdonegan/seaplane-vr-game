"""Blender MCP: timber construction beneath the inspected fixed pier deck."""
from pathlib import Path
import hashlib, json, math, os
import bpy, bmesh
import numpy as np
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def arrays(mesh):
    mesh.calc_loop_triangles()
    return dict(xyz=np.asarray([tuple(v.co) for v in mesh.vertices],dtype=np.float32),
        faces=np.asarray([tuple(f.vertices) for f in mesh.polygons],dtype=np.int32),
        roles=np.asarray([f.material_index for f in mesh.polygons],dtype=np.int32),
        uv=np.asarray([tuple(v.uv) for v in mesh.uv_layers[0].data],dtype=np.float32),
        col=np.asarray([tuple(v.color) for v in mesh.color_attributes['Color'].data],dtype=np.float32),
        normals=np.asarray([tuple(v.vector) for v in mesh.corner_normals],dtype=np.float32))

def main():
    p=json.loads((ROOT/'scripts/game/pier_structure.json').read_text());source=ROOT/p['source_blend'];out=ROOT/p['source_directory']
    assert p['stage']=='SOURCE_INSPECTED' and sha(source)==p['source_sha256']
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    assert not out.exists();out.mkdir(parents=True)
    context={o.name:arrays(o.data) for o in bpy.data.objects if o.type=='MESH'}
    assert len(context)==6
    wood=bpy.data.materials['PierWood'];iron=bpy.data.materials['PierIron'];rows=[]
    sources={}
    for i,y in enumerate(p['support_stations_m']):
        for side in ['L','R']:
            f=ROOT/p['navigation_source']/f'SM_NAV_Support_{i}_{side}.npz';a=np.load(f)['verts']
            sources[(i,side)]=dict(foot=float(a[:,2].min()),sha256=sha(f),file=f.relative_to(ROOT).as_posix())
    for lod in range(3):
        verts=[];faces=[];uvs=[];roles=[];colors=[];parts=[]
        def face(indices,uv,role,value):
            faces.append(indices);uvs.append(uv);roles.append(role)
            colors.append([(value*(.58 if verts[i][2]<.12 else .82 if verts[i][2]<.30 else 1),)*3+(1,) for i in indices])
        def beam(a,b,width,depth,tag,post=False):
            a=Vector(a);b=Vector(b);d=(b-a).normalized();length=(b-a).length
            ref=Vector((0,0,1)) if abs(d.z)<.9 else Vector((0,1,0))
            u=d.cross(ref).normalized();v=d.cross(u).normalized();w=width/2;h=depth/2
            bevel=min(p['bevel_m'],width/8,depth/8) if lod<2 else 0
            cross=[(-w+bevel,-h),(w-bevel,-h),(w,-h+bevel),(w,h-bevel),(w-bevel,h),(-w+bevel,h),(-w,h-bevel),(-w,-h+bevel)] if bevel else [(-w,-h),(w,-h),(w,h),(-w,h)]
            rings=[0,length]
            if post and lod==0:
                rings=sorted(set([0,length]+[z-a.z for z in [.12,.30] if a.z<z<b.z]))
            n=len(cross);start=len(verts);seed=int(hashlib.sha256(tag.encode()).hexdigest()[:8],16)
            value=.87+(seed%251)/1000;strip=seed%5
            for t in rings:
                for x,y in cross:verts.append(tuple(a+d*t+u*x+v*y))
            for k in range(len(rings)-1):
                for j in range(n):
                    J=(j+1)%n;ids=[start+k*n+j,start+k*n+J,start+(k+1)*n+J,start+(k+1)*n+j]
                    edge=(Vector(cross[J])-Vector(cross[j])).length
                    U0=(strip+.10)/5;U1=(strip+.90)/5;offset=(seed%997)/997
                    face(ids,[(U0,rings[k]/1.5+offset),(U1,rings[k]/1.5+offset),(U1,rings[k+1]/1.5+offset),(U0,rings[k+1]/1.5+offset)],0,value)
            for k,reverse in [(0,True),(len(rings)-1,False)]:
                js=list(range(n));js=js[::-1] if reverse else js
                ids=[start+k*n+j for j in js]
                face(ids,[((strip+.5+.35*cross[j][0]/w)/5,.5+.35*cross[j][1]/h) for j in js],0,value)
            parts.append(dict(kind='post' if post else 'timber',tag=tag,a=list(a),b=list(b),width_m=width,depth_m=depth))
        def metal_cylinder(center,axis,radius,thickness,sides,tag):
            a=Vector(center);d=Vector(axis);ref=Vector((0,0,1));u=d.cross(ref).normalized();v=d.cross(u)
            start=len(verts)
            for t in [0,thickness]:
                for j in range(sides):
                    angle=2*math.pi*j/sides;verts.append(tuple(a+d*t+radius*(math.cos(angle)*u+math.sin(angle)*v)))
            for j in range(sides):
                J=(j+1)%sides;face([start+j,start+J,start+sides+J,start+sides+j],[(0,0),(1,0),(1,1),(0,1)],1,1)
            for k,reverse in [(0,True),(1,False)]:
                js=list(range(sides));js=js[::-1] if reverse else js
                face([start+k*sides+j for j in js],[(.5+.5*math.cos(j*2*math.pi/sides),.5+.5*math.sin(j*2*math.pi/sides)) for j in js],1,1)
            parts.append(dict(kind='metal',tag=tag))
        for i,y in enumerate(p['support_stations_m']):
            for j,(side,x) in enumerate(zip(['L','R'],p['post_centers_x_m'])):
                foot=sources[(i,side)]['foot'];beam((x,y,foot),(x,y,p['post_top_m']),p['post_width_m'],p['post_width_m'],f'post-{i}-{side}',True)
                lower=max(p['brace_lower_z_m'],foot+.15)
                for direction in [-1,1]:
                    beam((x,y,lower),(x,y+direction*p['brace_longitudinal_reach_m'],p['brace_upper_z_m']),p['knee_width_m'],p['knee_depth_m'],f'long-knee-{i}-{side}-{direction}')
                inward=.50 if side=='L' else -.50
                beam((x,y,lower),(x+inward,y,p['brace_upper_z_m']),p['knee_width_m'],p['knee_depth_m'],f'cross-knee-{i}-{side}')
                if lod==0:
                    direction=-1 if side=='L' else 1
                    for z in p['bolt_stations_z_m']:
                        center=(x+direction*(p['post_width_m']/2+.0005),y,z)
                        metal_cylinder(center,(direction,0,0),.019,.0025,12,f'washer-{i}-{side}-{z}')
                        metal_cylinder((center[0]+direction*.0025,y,z),(direction,0,0),.012,.008,6,f'bolt-{i}-{side}-{z}')
            beam((78.72,y,p['cap_beam_center_z_m']),(80.58,y,p['cap_beam_center_z_m']),p['cap_beam_width_m'],p['cap_beam_depth_m'],f'cap-{i}')
        for side,x in enumerate(p['longitudinal_beam_x_m']):
            for i,(a,b) in enumerate(zip(p['longitudinal_beam_joint_y_m'],p['longitudinal_beam_joint_y_m'][1:])):
                gap=p['joint_gap_m']/2
                beam((x,a+gap,p['longitudinal_beam_center_z_m']),(x,b-gap,p['longitudinal_beam_center_z_m']),p['longitudinal_beam_width_m'],p['longitudinal_beam_depth_m'],f'stringer-{side}-{i}')
        name=p['mesh']+('_LOD'+str(lod) if lod else '')
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update();mesh.materials.append(wood);mesh.materials.append(iron)
        uv=mesh.uv_layers.new(name='UVMap');color=mesh.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER')
        for poly,role,uvrow,colrow in zip(mesh.polygons,roles,uvs,colors):
            poly.material_index=role
            for loop,tex,col in zip(poly.loop_indices,uvrow,colrow):uv.data[loop].uv=tex;color.data[loop].color=col
        bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free();mesh.update()
        obj=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(obj)
        data=arrays(mesh);xyz=data['xyz'];tri=data['faces'];geo=np.cross(xyz[tri[:,1]]-xyz[tri[:,0]],xyz[tri[:,2]]-xyz[tri[:,0]])
        assert np.isfinite(xyz).all() and np.linalg.norm(geo,axis=1).min()>1e-8
        assert (geo*data['normals'].reshape(-1,3,3).mean(1)).sum(1).min()>0
        assert xyz[:,0].min()>=p['bounds_x_m'][0] and xyz[:,0].max()<=p['bounds_x_m'][1]
        assert xyz[:,1].min()>=p['bounds_y_m'][0] and xyz[:,1].max()<=p['bounds_y_m'][1]
        assert xyz[:,2].max()<p['maximum_z_m']<p['walking_plane_z_m']
        native=xyz*[100,-100,100]
        np.savez_compressed(out/(name+'.npz'),**data)
        rows.append(dict(name=name,lod=lod,triangles=len(tri),vertices=len(xyz),parts=parts,material_slots=['PierWood','PierIron'],bounds_unreal_cm=[native.min(0).tolist(),native.max(0).tolist()]))
    assert [r['triangles'] for r in rows]==sorted([r['triangles'] for r in rows],reverse=True)
    for name,a in context.items():assert all(np.array_equal(v,arrays(bpy.data.objects[name].data)[k]) for k,v in a.items())
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'PierStructure.blend'))
    for row in rows:
        obj=bpy.data.objects[row['name']];duplicate=obj.copy();duplicate.data=obj.data.copy();bpy.context.scene.collection.objects.link(duplicate)
        bpy.ops.object.select_all(action='DESELECT');duplicate.select_set(True);bpy.context.view_layer.objects.active=duplicate
        for vert in duplicate.data.vertices:vert.co*=100
        bpy.context.scene.unit_settings.scale_length=.01
        bpy.ops.export_scene.fbx(filepath=str(out/(row['name']+'.fbx')),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        copied=duplicate.data;bpy.data.objects.remove(duplicate,do_unlink=True);bpy.data.meshes.remove(copied)
    bpy.ops.wm.open_mainfile(filepath=str(out/'PierStructure.blend'),use_scripts=False,load_ui=False)
    for row in rows:
        expected=np.load(out/(row['name']+'.npz'));assert all(np.array_equal(v,expected[k]) for k,v in arrays(bpy.data.objects[row['name']].data).items())
    assert not bpy.data.is_dirty and sha(source)==p['source_sha256']
    report=dict(result='PIER_STRUCTURE_SOURCE_SAVED',pid=os.getpid(),source_sha256=sha(source),context_mesh_arrays_preserved=True,
        lods=rows,support_sources=list(sources.values()),physical_surfaces_changed=False,source_reopened_clean=True,
        files={f.name:sha(f) for f in out.iterdir() if f.is_file()},native_visual_acceptance=False)
    write(out/'manifest.json',report)
    return dict(result=report['result'],triangles=[r['triangles'] for r in rows],source_reopened_clean=True,context_mesh_arrays_preserved=True)
