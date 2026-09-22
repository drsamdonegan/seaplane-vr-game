"""Reuse authored lower wood without adding a distant foliage transition."""
import array,hashlib,gc,json,runpy
DEST='/Game/SeaplaneVR/Islands/Island02/CanopyDistance_V1Trial'
def signature(N,mesh,lod):
 U=N.U;sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);rows=[]
 for section in range(mesh.get_num_sections(lod)):
  vs,inds,ns,uvs,ts=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,section);hashes={}
  for k,t,values in [('positions','f',(v for p in vs for v in (p.x,p.y,p.z))),('indices','I',inds),('normals','f',(v for p in ns for v in (p.x,p.y,p.z))),('uv0','f',(v for p in uvs for v in (p.x,p.y))),('tangents','f',(v for p in ts for v in (p.tangent_x.x,p.tangent_x.y,p.tangent_x.z,float(p.flip_tangent_y))))]:hashes[k]=hashlib.sha256(array.array(t,values).tobytes()).hexdigest()
  rows.append(dict(section=section,slot=sub.get_lod_material_slot(mesh,lod,section),collision=sub.is_section_collision_enabled(mesh,lod,section),triangles=len(inds)//3,vertices=len(vs),hashes=hashes));del vs,inds,ns,uvs,ts;gc.collect()
 dynamic=U.DynamicMesh();result=U.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(mesh,dynamic,U.GeometryScriptCopyMeshFromAssetOptions(),U.GeometryScriptMeshReadLOD(lod_type=U.GeometryScriptLODType.RENDER_DATA,lod_index=lod));assert result[1]==U.GeometryScriptOutcomePins.SUCCESS
 c=U.GeometryScript_VertexColors.get_mesh_per_vertex_colors(dynamic,False)
 if not c[2]:return dict(sections=rows,colors=dict(valid=False,vertex_id_gaps=c[3]))
 values=U.GeometryScript_List.convert_color_list_to_array(c[1]);payload=array.array('f',(v for p in values for v in (p.r,p.g,p.b,p.a)));unique=set(tuple((p.r,p.g,p.b,p.a)) for p in values)
 return dict(sections=rows,colors=dict(valid=True,vertex_id_gaps=c[3],vertices=len(values),sha256=hashlib.sha256(payload.tobytes()).hexdigest(),uniform=list(next(iter(unique))) if len(unique)==1 else None,unique_values=len(unique)))
def restore_bounds(N,mesh,original):
 I=N.module('import_s21');target=I.mesh_bounds(original);op=N.xyz(original.get_editor_property('positive_bounds_extension'));on=N.xyz(original.get_editor_property('negative_bounds_extension'));mesh.set_editor_property('positive_bounds_extension',N.U.Vector(0,0,0));mesh.set_editor_property('positive_bounds_extension',N.U.Vector(*op));mesh.set_editor_property('negative_bounds_extension',N.U.Vector(*on));current=I.mesh_bounds(mesh);positive=N.xyz(mesh.get_editor_property('positive_bounds_extension'));negative=N.xyz(mesh.get_editor_property('negative_bounds_extension'))
 pp=[positive[i]+target['max_cm'][i]-current['max_cm'][i] for i in range(3)];nn=[negative[i]+current['min_cm'][i]-target['min_cm'][i] for i in range(3)]
 N.write(__import__('pathlib').Path(__file__).with_name('bounds-recovery.json'),dict(current=current,target=target,positive=positive,negative=negative,pp=pp,nn=nn))
 assert min(pp+nn)>=0 and max(abs(a-b) for a,b in zip(pp+nn,positive+negative))<=max(op+on)+.001,'Only minimal nonnegative extension correction allowed'
 mesh.set_editor_property('positive_bounds_extension',N.U.Vector(*pp));mesh.set_editor_property('negative_bounds_extension',N.U.Vector(*nn))
 return dict(before=current,original_positive=positive,original_negative=negative,corrected_positive=pp,corrected_negative=nn,after=I.mesh_bounds(mesh))
def prepare(N,H,groups,limit=1,recover=False):
 U=N.U;sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);V=N.module('make_navigation_scene');T=runpy.run_path(str(H.with_name('terrain-distance-v001')/'mesh-tools.py'));path=H/'prepared.json';proof=json.loads(path.read_text()) if path.exists() else {};done=0
 for g in groups:
  src=g['mesh']
  if src in proof:continue
  mesh=U.load_asset(src);dest=DEST+'/'+mesh.get_name()+'_WoodLite01';assert recover or not U.EditorAssetLibrary.does_asset_exist(dest),'Inspect existing partial asset before retrying';before=T['facts'](N,mesh);assert before['triangles']==[258427,9891,8116,8116];assert before['screen_sizes']==[1.0,.30000001192092896,0.0,0.0]
  sig=[signature(N,mesh,i) for i in range(4)];a,b=sig[1],sig[2]
  # The only difference allowed between the authored distant models is trunk slot0.
  V.C.equal([x for x in a['sections'] if x['slot']!=0],[x for x in b['sections'] if x['slot']!=0],'All far leaf/twig section buffers exact');assert a['colors']['valid']==b['colors']['valid'];assert not a['colors']['valid'] or (a['colors']['uniform'] is not None and a['colors']['uniform']==b['colors']['uniform']),'Nonuniform colors need section-aware comparison';assert a['sections'][0]['slot']==b['sections'][0]['slot']==0
  N.write(H/'generation-progress.json',dict(result='SOURCE_INSPECTED',source=src,destination=dest,done=len(proof)))
  if recover:
   inspected=json.loads((H/'partial-inspection.json').read_text());assert src==inspected['original']['path'];candidate=U.load_asset(dest);assert candidate.get_path_name()==inspected['candidate']['path'];V.C.equal(T['facts'](N,candidate),inspected['candidate'],'Recovery only inspected partial copy')
  else:
   candidate=U.EditorAssetLibrary.duplicate_asset(src,dest);assert candidate;assert sub.set_lod_from_static_mesh(candidate,1,mesh,2,True)==1;assert sub.set_lod_screen_sizes(candidate,before['screen_sizes'])
  bounds_correction=restore_bounds(N,candidate,mesh)
  after=T['facts'](N,candidate);expected=json.loads(json.dumps(before));expected['path']=candidate.get_path_name();expected['triangles'][1]=8116;expected['build'][1]=before['build'][2];V.C.equal(after,expected,'Only held-distance trunk detail reduced; bounds/collision/screens/materials exact')
  actual=[signature(N,candidate,i) for i in range(4)];expected_sigs=[sig[0],sig[2],sig[2],sig[3]];V.C.equal(actual,expected_sigs,'Exact original near model and authored lower wood; exact foliage, shading and color buffers')
  assert U.EditorAssetLibrary.save_loaded_asset(candidate,False);package=N.ROOT/'unreal/SeaplaneVR/Content'/(dest[6:]+'.uasset');proof[src]=dict(candidate=candidate.get_path_name(),source_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/(src.split('.')[0][6:]+'.uasset')),package=package.relative_to(N.ROOT).as_posix(),sha256=N.sha(package),before=before,after=after,bounds_correction=bounds_correction,original_signatures=sig,candidate_signatures=actual,result='CANOPY_DISTANCE_COPY_VERIFIED_SAVED',near_exact=True,held_leaf_cards_exact=True,extra_transitions=0);N.write(path,proof);done+=1
  if done>=limit:break
 return dict(result='CANOPY_DISTANCE_PREPARED',completed=len(proof),total=len(groups),production_accepted=False)

def verify_saved(N,H,limit=3):
 U=N.U;V=N.module('make_navigation_scene');T=runpy.run_path(str(H.with_name('terrain-distance-v001')/'mesh-tools.py'));proof=json.loads((H/'prepared.json').read_text());path=H/('reloaded-'+str(__import__('os').getpid())+'.json');done=json.loads(path.read_text()) if path.exists() else {};count=0
 for source,row in proof.items():
  if source in done:continue
  assert N.sha(N.ROOT/row['package'])==row['sha256'];assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/(source.split('.')[0][6:]+'.uasset'))==row['source_sha256'];mesh=U.load_asset(row['candidate']);V.C.equal(T['facts'](N,mesh),row['after'],'Reloaded metadata including exact bounds');V.C.equal([signature(N,mesh,i) for i in range(4)],row['candidate_signatures'],'Reloaded full render buffers')
  done[source]=dict(result='SAVED_COPY_RELOADED_EXACT',candidate=row['candidate'],sha256=row['sha256'],bounds_exact=True,all_render_buffers_exact=True);N.write(path,done);count+=1
  if count==limit:break
 return dict(result='CANOPY_DISTANCE_RELOADED_BATCH',completed=len(done),total=18,pid=__import__('os').getpid())
