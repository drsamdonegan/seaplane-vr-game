"""Read-only inventory and one representative leaf-buffer export."""
from pathlib import Path
import array, gzip, hashlib, json, os, re, traceback
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def normal(v):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(v)))

def main(N,mode,run_id):
    U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit')
    assert os.getpid()==read(N.ROOT/'gates/mcp/aaa186-home-geometry-native-1/editor-process.json')['pid']
    N.clean_world();out=H/run_id;out.mkdir(exist_ok=False)
    (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    expected=normal(json.loads(gzip.decompress((H.with_name('sky-streak-v001')/'production-world.json.gz').read_bytes())))
    def verify():
        N.clean_world()
        V.C.equal(normal(O.observe(U,V)),expected,'Read-only home geometry inventory preserves complete production world')
        assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==read(H.with_name('home-render-cost-v001')/'baseline.json')['map_sha256']
    result=dict(mode=mode,pid=os.getpid())
    try:
        verify()
        if mode=='INSPECT':
            original=read(H.with_name('home-render-cost-v001')/'native-inventory.json')
            sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
            groups=original['groups']['canopy'];meshes={};sections={}
            for row in groups:
                c=U.find_object(None,row['path']);mesh=c.static_mesh
                assert mesh.get_path_name()==row['mesh'] and c.get_instance_count()==row['instances']
                assert [c.get_material(i).get_path_name() for i in range(c.get_num_materials())]==row['materials']
                current=dict(triangles=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],screen_sizes=list(sub.get_lod_screen_sizes(mesh)),minimum_lod_platforms={str(k):v for k,v in mesh.get_minimum_lod_for_platforms().items()})
                V.C.equal(current,original['meshes'][row['mesh']],'Current home mesh LOD metadata')
                meshes[row['mesh']]=current
            # One mature tree and one small tree represent the two topology families.
            representatives=[groups[0],next(g for g in groups if 'small_tree' in g['label'])]
            for group in representatives:
                mesh=U.load_asset(group['mesh']);lods=[]
                for lod in (0,1):
                    rows=[]
                    for section in range(mesh.get_num_sections(lod)):
                        vs,ix,ns,uv,ts=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,section)
                        slot=sub.get_lod_material_slot(mesh,lod,section)
                        row=dict(section=section,slot=slot,material=group['materials'][slot],vertices=len(vs),triangles=len(ix)//3)
                        if group is representatives[0] and lod==0 and slot==1:
                            buffers={}
                            for name,typecode,values in [('positions','f',(a for p in vs for a in (p.x,p.y,p.z))),('indices','I',ix),('normals','f',(a for p in ns for a in (p.x,p.y,p.z))),('uv0','f',(a for p in uv for a in (p.x,p.y))),('tangents','f',(a for p in ts for a in (p.tangent_x.x,p.tangent_x.y,p.tangent_x.z,float(p.flip_tangent_y))))]:
                                payload=array.array(typecode,values).tobytes();p=H/('mature-near-leaves-'+name+'.bin');assert not p.exists();p.write_bytes(payload)
                                buffers[name]=dict(path=p.name,typecode=typecode,bytes=len(payload),sha256=hashlib.sha256(payload).hexdigest())
                            row['buffers']=buffers
                        rows.append(row)
                    assert sum(r['triangles'] for r in rows)==mesh.get_num_triangles(lod)
                    lods.append(dict(lod=lod,sections=rows))
                sections[group['mesh']]=lods
            N.write(H/'geometry-inventory.json',dict(groups=groups,meshes=meshes,representative_sections=sections))
            verify();result.update(result='HOME_GEOMETRY_INSPECTED_UNCHANGED',groups=len(groups),meshes=len(meshes))
        elif mode=='CLOSE':
            verify();assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify()
            result.update(result='HOME_GEOMETRY_READ_ONLY_CLOSED');N.write(out/'result.json',result)
            U.SystemLibrary.execute_console_command(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),'QUIT_EDITOR')
            return json.dumps(result)
        else:raise ValueError(mode)
        N.write(out/'result.json',result);return json.dumps(result)
    except Exception:
        result['error']=traceback.format_exc();N.write(out/'result.json',result);raise
