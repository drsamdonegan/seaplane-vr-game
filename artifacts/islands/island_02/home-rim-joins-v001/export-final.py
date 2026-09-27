from pathlib import Path
import bpy,numpy as np,json,hashlib
H=Path(__file__).parent;SOURCE=H/'HomeRimContinuous02.blend'
def inspect_export():
 from io_scene_fbx import parse_fbx
 root,_=parse_fbx.parse(str(H/'HomeRimJoin_Plateau_02.fbx'));g=next(e for e in next(e for e in root.elems if e.id==b'Objects').elems if e.id==b'Geometry');layer=next(e for e in g.elems if e.id==b'LayerElementNormal');return {e.id.decode():str(e.props)[:100] for e in layer.elems}
def inspect_bad():
 o=bpy.data.objects['HomeRimJoin_Plateau_02'];mesh=o.data;v=np.array([x.co[:] for x in mesh.vertices]);f=np.array([p.vertices[:] for p in mesh.polygons]);mask=(f==40770).any(1);ids=np.flatnonzero(mask);d=np.load(H/'Plateau-final-source.npz');return dict(vertex=v[40770].tolist(),source_world=d['vertices'][40770].tolist(),faces=f[mask].tolist(),coordinates=v[f[mask]].tolist(),areas=np.linalg.norm(np.cross(v[f[mask,1]]-v[f[mask,0]],v[f[mask,2]]-v[f[mask,0]]),axis=1).tolist(),normal=mesh.vertices[40770].normal[:],corner_normals=[mesh.corner_normals[j].vector[:] for i in ids for j in mesh.polygons[i].loop_indices])
def main():
 assert Path(bpy.data.filepath).resolve()==SOURCE.resolve();bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False);digest=hashlib.sha256(SOURCE.read_bytes()).hexdigest();report=[];meta={t['key']:t for t in json.loads((H/'inspection.json').read_text())['targets']};bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
 for key in ['Plateau','Coast']:
  o=bpy.data.objects['HomeRimJoin_'+key+'_02'];d=np.load(H/(key+'-final-source.npz'));v=d['vertices'];f=d['triangles'];tr=meta[key]['world_transform'];assert tr[3:7]==[0,0,0,1];local=v*100;local[:,1]*=-1;local=(local-np.array(tr[:3]))/np.array(tr[7:]);local[:,1]*=-1;o.data.vertices.foreach_set('co',local.ravel());o.data.update()
  if key=='Plateau':
   for edge in o.data.edges:
    if 40770 in edge.vertices:edge.use_edge_sharp=True
  normals=d['normals']*np.array(tr[7:]);normals/=np.linalg.norm(normals,axis=1)[:,None];o.data.normals_split_custom_set_from_vertices(normals.tolist())
  for other in bpy.context.selected_objects:other.select_set(False)
  o.hide_set(False);o.select_set(True);bpy.context.view_layer.objects.active=o;out=H/(o.name+'.fbx');assert not out.exists()
  assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(out),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
  from io_scene_fbx import parse_fbx
  root,_=parse_fbx.parse(str(out));objects=next(e for e in root.elems if e.id==b'Objects');g=next(e for e in objects.elems if e.id==b'Geometry');fv=np.array(next(e for e in g.elems if e.id==b'Vertices').props[0]).reshape(-1,3);idx=np.array(next(e for e in g.elems if e.id==b'PolygonVertexIndex').props[0]);assert (idx<0).sum()==len(f) and abs(fv-local).max()<.006
  normlayer=next(e for e in g.elems if e.id==b'LayerElementNormal');fn=np.array(next(e for e in normlayer.elems if e.id==b'Normals').props[0]).reshape(-1,3);fn=fn[np.array(next(e for e in normlayer.elems if e.id==b'NormalsIndex').props[0])];vid=np.where(idx<0,-idx-1,idx);err=np.linalg.norm(fn-normals[vid],axis=1);assert err.max()<.015,(key,float(err.max()),int(vid[np.argmax(err)]));report.append(dict(normal_export_max_error=float(err.max()),key=key,file=str(out),sha256=hashlib.sha256(out.read_bytes()).hexdigest(),triangles=len(f),vertices=len(v),bounds_cm=[fv.min(0).tolist(),fv.max(0).tolist()]))
 bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty and hashlib.sha256(SOURCE.read_bytes()).hexdigest()==digest
 result=dict(result='TWO_NORMAL_CONTINUITY_EXPORTS_VERIFIED',source_sha256=digest,meshes=report);(H/'export-final.json').write_text(json.dumps(result,indent=2));return result
