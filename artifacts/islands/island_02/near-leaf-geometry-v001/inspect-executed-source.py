"""Bounded near-leaf authoring through official Blender MCP."""
from pathlib import Path
import bpy, numpy as np, json, hashlib, os, runpy
H=Path(__file__).parent
R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,data):(H/name).write_text(json.dumps(data,indent=2)+'\n')
def arrays(mesh):return runpy.run_path(str(R/'scripts/game/export_new_island_crown_prototype.py'))['arrays'](mesh)
def inspect():
    cfg=read(H/'config.json');src=Path(cfg['source']);assert sha(src)==cfg['source_sha256']
    assert os.getpid()==read(Path(cfg['source_gate'])/'blender-mcp-process.json')['pid']
    assert not bpy.data.is_dirty
    bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty
    obj=bpy.data.objects[cfg['source_name']];current=arrays(obj.data)
    assert len(current['faces'])==258427
    parent=H.with_name('crown-prototype-v002')/'DriftwoodCove_DenseCrown.blend'
    assert sha(parent)=='a93791d8b7a27574cb23a03e37a370948981e4ad23c1decf8d72640b1a210c71'
    with bpy.data.libraries.load(str(parent),link=False) as (available,loaded):
        assert 'SM_Island02_Crown_A' in available.objects
        loaded.objects=['SM_Island02_Crown_A']
    ref=loaded.objects[0];ref.name='REFERENCE_LEAF_POLYGONS';bpy.context.collection.objects.link(ref)
    source=arrays(ref.data);a=current['material_indices']==1;b=source['material_indices']==1
    assert np.array_equal(current['vertices_cm'][current['faces'][a]],source['vertices_cm'][source['faces'][b]])
    assert np.array_equal(current['corner_uvs'][a],source['corner_uvs'][b])
    assert np.max(np.abs(current['corner_normals'][a]-source['corner_normals'][b]))<1e-6
    lengths=[len(p.vertices) for p in ref.data.polygons if p.material_index==1]
    unique,counts=np.unique(lengths,return_counts=True)
    result=dict(result='NEAR_LEAF_SOURCE_INSPECTED',pid=os.getpid(),source=str(src),source_sha256=sha(src),parent=str(parent),parent_sha256=sha(parent),source_object=obj.name,reference_object=ref.name,vertices=len(current['vertices_cm']),triangles=len(current['faces']),leaf_triangles=int(a.sum()),leaf_polygons=len(lengths),leaf_polygon_vertex_counts={str(int(n)):int(c) for n,c in zip(unique,counts)},reference_leaf_positions_uv_normals_match=True)
    np.savez_compressed(H/'source-near.npz',**current)
    write('source-inspection.json',result);return result

def close():
    cfg=read(H/'config.json');assert sha(Path(cfg['source']))==cfg['source_sha256']
    # Reopen the last declared saved checkpoint to discard only this owned scratch scene.
    checkpoint=H/'NearLeafGeometry01.blend'
    if not checkpoint.exists():checkpoint=Path(cfg['source'])
    bpy.ops.wm.open_mainfile(filepath=str(checkpoint),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty
    result=dict(result='NEAR_LEAF_SOURCE_CLOSED',pid=os.getpid(),checkpoint=str(checkpoint),sha256=sha(checkpoint))
    write('source-closed.json',result)
    from bl_ext.user_default.mcp import mcp_to_blender_server
    mcp_to_blender_server.stop();return result
