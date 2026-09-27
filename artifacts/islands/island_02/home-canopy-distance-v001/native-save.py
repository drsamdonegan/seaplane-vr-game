"""Validate, explicitly save and reopen only the new far-canopy family and map."""
from pathlib import Path
import json,gzip,runpy
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def main(N,s,mode,O,V,verify):
    U=N.U;E=U.MaterialEditingLibrary;sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);M=runpy.run_path(str(H.with_name('canopy-distance-v001')/'mesh-tools.py'))
    W=N.module('new_island_water_native');assets=[];rows=[]
    for key,p in sorted(s['prepared'].items(),key=lambda x:int(x[0])):
        g=s['groups'][int(key)];original=U.load_asset(g['mesh']);mesh=U.load_asset(p['candidate']);mat=U.load_asset(p['material'])
        assert [M['signature'](N,m,i) for m in [original,mesh] for i in [0,1]]==p['signatures']*2
        assert [mesh.get_num_triangles(i) for i in range(4)]==[258427,8116,12,8116]
        assert max(abs(a-b) for a,b in zip(sub.get_lod_screen_sizes(mesh),[1,.3,.008,0]))<1e-6
        assert [mesh.get_material(i) for i in range(4)]==[original.get_material(i) for i in range(4)]
        assert mesh.get_material(sub.get_lod_material_slot(mesh,2,0))==mat
        assert max(abs(a-b) for a,b in zip(N.xyz(mesh.get_bounding_box().min)+N.xyz(mesh.get_bounding_box().max),g['bounds_min']+g['bounds_max']))<.002
        assert not list(E.recompile_material(mat)),p['material']
        signature,graph=W.graph_proof(N,mat)
        assert sum(n['class']=='MaterialExpressionVertexInterpolator' for n in graph['nodes'])==1
        for prop in ['collision_trace_flag','double_sided_geometry']:
            assert mesh.get_editor_property('body_setup').get_editor_property(prop)==original.get_editor_property('body_setup').get_editor_property(prop)
        assets.extend(p[k] for k in ['proxy','texture','material','candidate'])
        rows.append(dict(index=int(key),near_middle_exact=True,material_signature=signature,material_graph=graph,shader_errors=[]))
    assert len(assets)==len(set(assets))==72
    for path,digest in read(H/'original-assets.json').items():assert N.sha(N.ROOT/path)==digest,path
    verify(N,s,O.observe(U,V))
    dirty=[p.get_path_name() for p in list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())]
    assert set(dirty)<={p.split('.')[0] for p in assets}|{N.MAP},dirty
    result=dict(result='CANOPY_SAVE_SCOPE_VERIFIED',assets=72,groups=18,trees=3770,dirty=dirty,variants=rows)
    if mode=='SAVE':
        before=O.observe(U,V)
        for path in assets:assert U.EditorAssetLibrary.save_loaded_asset(U.load_asset(path),False),path
        assert U.EditorLoadingAndSavingUtils.save_map(ed.get_editor_world(),N.MAP)
        assert U.EditorLoadingAndSavingUtils.load_map(N.MAP)
        after=O.observe(U,V);verify(N,s,after)
        stable=runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world']
        assert stable(after)==stable(before);N.clean_world();s['saved']=True;s['after']=after
        (H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(after).encode(),mtime=0))
        packages={str((N.ROOT/'unreal/SeaplaneVR/Content'/Path(p[6:].split('.')[0]+'.uasset')).relative_to(N.ROOT)).replace('\\','/'):N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/Path(p[6:].split('.')[0]+'.uasset')) for p in assets}
        source_blends={f'crown-{p["index"]:02d}-v002/HomeCrown.blend':p['source_sha256'] for p in read(H/'exports.json')}
        for name,digest in source_blends.items():assert N.sha(H/name)==digest,name
        result.update(result='HOME_CANOPY_SAVED_AND_MAP_REOPENED_EXACT',packages=packages,source_blends=source_blends,map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'))
        for path,digest in read(H/'original-assets.json').items():assert N.sha(N.ROOT/path)==digest,path
        N.write(H/'saved-manifest.json',result)
    else:N.write(H/'save-inspection.json',result)
    return {k:v for k,v in result.items() if k not in ['variants','dirty','packages']}
