"""Versioned UV-fitted leaf card study; retained V2 wood and branches stay exact."""
from pathlib import Path
import importlib.util,json
import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('card_helpers',ROOT/'scripts/game/author_new_island_cluster_tree.py')
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C);A=C.A

def basis(uv):
    return np.column_stack([np.ones(len(uv)),uv[:,0],uv[:,1],uv[:,0]*uv[:,1]])

def main():
    config=ROOT/'scripts/game/new_island_crown_cards_v3.json';cfg=json.loads(config.read_text(encoding='utf-8-sig'))
    source=ROOT/cfg['source_blend'];out=ROOT/cfg['source_directory']
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    assert A.sha(source)==cfg['source_sha256'] and not out.exists()
    parent=json.loads(source.with_name('manifest.json').read_text())
    allowed=np.asarray(parent['lods'][0]['allowed_bounds_cm'])
    made=[];rows=[]
    for image in bpy.data.images:
        if image.source=='FILE':
            image.filepath=str(Path(bpy.path.abspath(image.filepath)).resolve());assert Path(image.filepath).is_file()
    for lod in range(4):
        name=cfg['variants'][0]['name']+(f'_LOD{lod}' if lod else '')
        original=bpy.data.objects[name];mesh=original.data;original.name='PARENT_ONLY_'+name
        protected={str(role):C.role_signature(mesh,role) for role in (0,2)}
        data=A.empty();fitted=0;fallback=0;errors=[];expansions=[]
        for face in mesh.polygons:
            xyz=np.asarray([tuple(mesh.vertices[i].co) for i in face.vertices])
            normals=np.asarray([tuple(mesh.corner_normals[i].vector) for i in face.loop_indices])
            uv=np.asarray([tuple(mesh.uv_layers.active.data[i].uv) for i in face.loop_indices])
            if face.material_index==1 and len(xyz)>4:
                low=uv.min(0);high=uv.max(0);span=high-low
                st=(uv-low)/span
                design=basis(st);fit=np.linalg.lstsq(design,xyz,rcond=None)[0]
                error=float(np.max(np.linalg.norm(design@fit-xyz,axis=1)))
                corners=np.array([[0,0],[1,0],[1,1],[0,1]],float)
                pos=basis(corners)@fit
                nor=basis(corners)@np.linalg.lstsq(design,normals,rcond=None)[0]
                lengths=np.linalg.norm(nor,axis=1)
                native=pos*[100,-100,100]
                if error<=cfg['card_fit_error_m'][lod] and lengths.min()>.1 and np.all(native.min(0)>=allowed[0]) and np.all(native.max(0)<=allowed[1]):
                    nor/=lengths[:,None]
                    tex=low+corners*span
                    reference=sum((np.cross(xyz[i]-xyz[0],xyz[i+1]-xyz[0]) for i in range(1,len(xyz)-1)),np.zeros(3))
                    if np.dot(np.cross(pos[1]-pos[0],pos[2]-pos[0]),reference)<0:pos=pos[::-1];nor=nor[::-1];tex=tex[::-1]
                    polygon_area=abs(np.dot(uv[:,0],np.roll(uv[:,1],1))-np.dot(uv[:,1],np.roll(uv[:,0],1)))*.5
                    expansions.append(float(np.prod(span)/polygon_area));errors.append(error)
                    xyz,normals,uv=pos,nor,tex;fitted+=1
                else:fallback+=1
            A.append_face(data,xyz,normals,uv,face.material_index)
        obj=A.make_mesh(name,data,list(mesh.materials));obj.hide_render=bool(lod)
        obj['island_feature']='island_02';obj['source_prototype']=cfg['variants'][0]['replaces'];obj['lod']=lod
        assert protected=={str(role):C.role_signature(obj.data,role) for role in (0,2)}
        new=obj.data;xyz=np.asarray([tuple(v.co) for v in new.vertices]);tri=np.asarray([tuple(t.vertices) for t in new.loop_triangles])
        area=np.linalg.norm(np.cross(xyz[tri[:,1]]-xyz[tri[:,0]],xyz[tri[:,2]]-xyz[tri[:,0]]),axis=1)
        assert area.min()>1e-12
        native=xyz*[100,-100,100];assert np.all(native.min(0)>=allowed[0]-.001) and np.all(native.max(0)<=allowed[1]+.001)
        rows.append(dict(name=name,replaces=cfg['variants'][0]['replaces'],lod=lod,triangles=len(tri),
            parent_triangles=parent['lods'][lod]['triangles'],fitted_cards=fitted,retained_complex_leaves=fallback,
            card_fit_error_m_max=max(errors),card_uv_area_expansion_median=float(np.median(expansions)),
            unchanged_roles=protected,bounds_unreal_cm=[native.min(0).tolist(),native.max(0).tolist()],
            allowed_bounds_cm=allowed.tolist(),materials=[m.name for m in new.materials],zero_normals=0,zero_area_triangles=0))
        made.append(obj)
    for obj in list(bpy.data.objects):
        if obj not in made:bpy.data.objects.remove(obj,do_unlink=True)
    out.mkdir(parents=True)
    for image in bpy.data.images:
        if image.source=='FILE':image.filepath=bpy.path.relpath(image.filepath,start=str(out))
    destination=out/cfg['blend_name'];bpy.ops.wm.save_as_mainfile(filepath=str(destination),relative_remap=False)
    result=dict(result='ISLAND02_CROWN_CARD_STUDY_SAVED',blend_sha256=A.sha(destination),source_sha256=A.sha(source),
        recipe_sha256=A.sha(config),author_sha256=A.sha(__file__),lods=rows,runtime_rollout=False,AAA_accepted=False,
        scope='Source-only candidate. UV rectangle overdraw and normal interpolation require matched visual/native cost review.')
    (out/'authoring-config.json').write_bytes(config.read_bytes());(out/'authoring-script.py').write_bytes(Path(__file__).read_bytes())
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    bpy.ops.wm.open_mainfile(filepath=str(destination),use_scripts=False)
    assert not bpy.data.is_dirty and A.sha(source)==cfg['source_sha256']
    return result
