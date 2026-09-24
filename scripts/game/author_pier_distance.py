"""Blender MCP: preserve near deck islands, simplify gaps per short distant section."""
from pathlib import Path
import hashlib,json,math,random
import bpy,numpy as np
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/pier-lightmap-uv-v4/PierLightmapUV.blend'
OUT=ROOT/'artifacts/environment/pier-distance-v1'

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def payload(mesh):
    mesh.calc_loop_triangles()
    return dict(vertices=np.array([tuple(v.co) for v in mesh.vertices],dtype=np.float32),
        loops=np.array([v.vertex_index for v in mesh.loops],dtype=np.int32),
        normals=np.array([tuple(v.vector) for v in mesh.corner_normals],dtype=np.float32),
        materials=np.array([v.material_index for v in mesh.polygons],dtype=np.int32),
        **{'uv'+str(i):np.array([tuple(v.uv) for v in uv.data],dtype=np.float32) for i,uv in enumerate(mesh.uv_layers)},
        color=np.array([tuple(v.color) for v in mesh.color_attributes['Color'].data],dtype=np.float32))

def subset(obj,faces,name):
    old=obj.data;polys=[old.polygons[i] for i in faces];ids=sorted({v for p in polys for v in p.vertices});remap={v:i for i,v in enumerate(ids)}
    m=bpy.data.meshes.new(name);m.from_pydata([tuple(old.vertices[i].co) for i in ids],[],[tuple(remap[v] for v in p.vertices) for p in polys]);m.update()
    for mat in old.materials:m.materials.append(mat)
    uv=[m.uv_layers.new(name=x.name) for x in old.uv_layers];color=m.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER');normals=[]
    for p,q in zip(polys,m.polygons):
        q.material_index=p.material_index;q.use_smooth=p.use_smooth
        for a,b in zip(p.loop_indices,q.loop_indices):
            for i in range(len(uv)):uv[i].data[b].uv=old.uv_layers[i].data[a].uv
            color.data[b].color=old.color_attributes['Color'].data[a].color
            normals.append(tuple(old.corner_normals[a].vector))
    m.normals_split_custom_set(normals)
    guard=m.uv_layers.new(name='UV2Guard')
    for a,b in zip(guard.data,m.uv_layers[1].data):a.uv=b.uv
    o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o)
    expected=payload(old);actual=payload(m);loops=np.array([i for p in polys for i in p.loop_indices])
    assert np.array_equal(actual['vertices'][actual['loops']],expected['vertices'][expected['loops'][loops]])
    for k in ['uv0','uv1','color']:assert np.array_equal(actual[k],expected[k][loops]),k
    assert np.max(np.abs(actual['normals']-expected['normals'][loops]))<1e-6
    return o

def far(name,indices,lo,hi,top,slope,count,pitch,wood):
    verts=[];faces=[];planks=[]
    for i in indices:
        n=len(verts);y=lo[1]+i*pitch;Y=y+pitch;x=lo[0];X=hi[0]
        verts.extend([(x,y,top-.06),(X,y,top-.06),(X,Y,top-.06),(x,Y,top-.06),(x,y,top),(X,y,top),(X,Y,top),(x,Y,top)])
        faces.extend([tuple(n+j for j in q) for q in [(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]]);planks.extend([i]*6)
    m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update();m.materials.append(wood)
    uv=m.uv_layers.new(name='UVMap');lm=m.uv_layers.new(name='UV1PierLightmap');guard=m.uv_layers.new(name='UV2Guard');color=m.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER')
    grid=math.ceil(math.sqrt(len(faces)));margin=4.5/256;cell=1/grid;assert cell>2*margin
    for f,i in zip(m.polygons,planks):
        strip=(i*3)%5;value=random.Random(1701+i).uniform(.86,1.12);axis=int(np.argmax(np.abs(tuple(f.normal))));axes=[a for a in range(3) if a!=axis]
        coords=np.array([tuple(m.vertices[j].co) for j in f.vertices]);low=coords.min(0);extent=coords.max(0)-low
        for j in f.loop_indices:
            v=m.vertices[m.loops[j].vertex_index].co
            if abs(f.normal.z)>.5:u=(strip+.07+.86*max(0,min(1,(v.y-lo[1]-i*pitch)/pitch)))/5;w=(v.x-lo[0])/1.5+(i*.372)%1
            else:u=(v.z-top)/1.5;w=(v.x+v.y)/1.5
            uv.data[j].uv=(u,w);color.data[j].color=(value,value,value,1)
            point=((f.index%grid)*cell+margin+(v[axes[0]]-low[axes[0]])/extent[axes[0]]*(cell-2*margin),(f.index//grid)*cell+margin+(v[axes[1]]-low[axes[1]])/extent[axes[1]]*(cell-2*margin))
            lm.data[j].uv=point;guard.data[j].uv=point
    for v in m.vertices:v.co.z+=slope*(v.co.y-lo[1])
    m.update()
    # Triangulate while preserving all corner attributes.
    import bmesh
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free();m.update()
    o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o);return o

def main():
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
    assert not OUT.exists();OUT.mkdir(parents=True)
    original_sha=sha(SOURCE);original={o.name:payload(o.data) for o in bpy.data.objects if o.type=='MESH'}
    profile=json.loads((ROOT/'scripts/game/environment_pier_finish.json').read_text());rows=[];objects=[];preserved=0
    for part in profile['parts']:
        name=part['name'];obj=bpy.data.objects[name];m=obj.data
        old=np.load(ROOT/profile['navigation_source']/('persisted/'+part['original_mesh']+'.npz'))['verts'];lo=old.min(0);hi=old.max(0)
        top=max(v[2] for v in old if abs(v[1]-lo[1])<1e-4);slope=(max(v[2] for v in old if abs(v[1]-hi[1])<1e-4)-top)/(hi[1]-lo[1])
        count=math.ceil((hi[1]-lo[1])/profile['plank_pitch_m']);pitch=(hi[1]-lo[1])/count
        parent=list(range(len(m.vertices)))
        def find(x):
            while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
            return x
        for e in m.edges:
            a,b=map(find,e.vertices);parent[a]=b
        islands={}
        for f in m.polygons:islands.setdefault(find(f.vertices[0]),[]).append(f.index)
        groups={};bearers=[]
        for faces in islands.values():
            ids={i for f in faces for i in m.polygons[f].vertices};ys=[m.vertices[i].co.y for i in ids]
            if max(ys)-min(ys)>pitch*1.5:bearers.extend(faces);continue
            i=max(0,min(count-1,int(((max(ys)+min(ys))*.5-lo[1])/pitch)))
            groups.setdefault(i//16,[]).extend(faces)
        all_faces=[]
        for group,faces in sorted(groups.items()):
            base=name+'_Section_'+str(group).zfill(2);near=subset(obj,sorted(faces),base)
            indices=list(range(group*16,min((group+1)*16,count)));distant=far(base+'_LOD1',indices,lo,hi,top,slope,count,pitch,m.materials[0])
            objects.extend([near,distant]);all_faces.extend(faces)
            rows.append(dict(name=base,part=name,lods=[len(near.data.polygons),len(distant.data.polygons)],planks=indices,screens=[1,.5],lightmap_resolution=512,near_faces=sorted(faces)))
        if bearers:
            base=name+'_Bearers';o=subset(obj,sorted(bearers),base);objects.append(o);all_faces.extend(bearers)
            rows.append(dict(name=base,part=name,lods=[len(o.data.polygons)],screens=[1],lightmap_resolution=512,near_faces=sorted(bearers)))
        assert sorted(all_faces)==list(range(len(m.polygons)))
        preserved+=len(all_faces)
    for name,p in original.items():
        current=payload(bpy.data.objects[name].data)
        assert all(np.array_equal(p[k],current[k]) for k in p),name
    for o in objects:np.savez_compressed(OUT/(o.name+'.npz'),**payload(o.data))
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'PierDistance.blend'))
    exports=OUT/'export';exports.mkdir()
    for o in objects:
        d=o.copy();d.data=o.data.copy();bpy.context.scene.collection.objects.link(d)
        bpy.ops.object.select_all(action='DESELECT');d.select_set(True);bpy.context.view_layer.objects.active=d
        for v in d.data.vertices:v.co*=100
        bpy.context.scene.unit_settings.scale_length=.01
        bpy.ops.export_scene.fbx(filepath=str(exports/(o.name+'.fbx')),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        data=d.data;bpy.data.objects.remove(d,do_unlink=True);bpy.data.meshes.remove(data)
    names=[o.name for o in objects]
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'PierDistance.blend'),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and sha(SOURCE)==original_sha
    for name in names:
        expected=np.load(OUT/(name+'.npz'));actual=payload(bpy.data.objects[name].data)
        assert all(np.array_equal(expected[k],actual[k]) for k in expected.files)
    report=dict(status='SOURCE_SAVED_REQUIRES_NATIVE_REVIEW',source=str(SOURCE.relative_to(ROOT)),source_sha256=original_sha,source_objects_preserved=len(original),near_triangles_preserved=preserved,assets=rows,existing_EF6_cycle=3,AAA_accepted=False,files={p.relative_to(OUT).as_posix():sha(p) for p in OUT.rglob('*') if p.is_file()})
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');return report


def export_corrected():
    """Retain first export; explicitly transport normals after centimetre conversion."""
    manifest=json.loads((OUT/'manifest.json').read_text())
    assert Path(bpy.data.filepath).resolve()==(OUT/'PierDistance.blend').resolve() and not bpy.data.is_dirty
    assert sha(OUT/'PierDistance.blend')==manifest['files']['PierDistance.blend']
    folder=OUT/'export-normal';assert not folder.exists();folder.mkdir()
    names=[row['name']+('_LOD1' if lod else '') for row in manifest['assets'] for lod in range(len(row['lods']))]
    for name in names:
        original=bpy.data.objects[name];d=original.copy();d.data=original.data.copy();bpy.context.scene.collection.objects.link(d)
        data=np.load(OUT/(name+'.npz'))
        for v in d.data.vertices:v.co*=100
        for f in d.data.polygons:f.use_smooth=True
        if d.data.attributes.get('custom_normal'):d.data.attributes.remove(d.data.attributes['custom_normal'])
        d.data.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',data['normals'].ravel());d.data.update()
        assert np.max(np.abs(np.array([tuple(n.vector) for n in d.data.corner_normals])-data['normals']))<1e-6
        bpy.ops.object.select_all(action='DESELECT');d.select_set(True);bpy.context.view_layer.objects.active=d;bpy.context.scene.unit_settings.scale_length=.01
        bpy.ops.export_scene.fbx(filepath=str(folder/(name+'.fbx')),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        mesh=d.data;bpy.data.objects.remove(d,do_unlink=True);bpy.data.meshes.remove(mesh)
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'PierDistance.blend'),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and sha(OUT/'PierDistance.blend')==manifest['files']['PierDistance.blend']
    return dict(status='CORRECTED_EXPORT_REQUIRES_VERIFICATION',source_unchanged=True,exports=len(names))
