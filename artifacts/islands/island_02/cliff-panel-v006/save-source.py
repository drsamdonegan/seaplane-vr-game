"""Save/reopen the qualified experimental panel source; preserve the retained parent."""
from pathlib import Path
import bpy,numpy as np,json,runpy,time,hashlib,traceback,os
H=Path(__file__).parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
    q=json.loads((H/'config.json').read_text());S=H.parent/q['parent_source'];T=H/q['source_name'];assert not T.exists() and not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve();assert sha(S)==q['parent_sha256']
    checked=json.loads((H/'geometry-check.json').read_text());roots=json.loads((H/'root-review.json').read_text());assert checked['result']=='PANEL_FINITE_GEOMETRY_PASS' and not roots['newly_exposed'] and roots['maximum_gap_change_m']==0
    assert json.loads((H/'clay-review.json').read_text())['decision']=='qualify_in_native'
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];sig=G['signature'];snapshot=runpy.run_path(str(H.with_name('cliff-cage-v067')/'save-study.py'))['plant_snapshot'];expected=json.loads((S.parent/'source-readback.json').read_text());obj=bpy.data.objects[q['object']];old=obj.data;assert json.loads(json.dumps(sig(obj)))==expected['terrain_signature'] and snapshot(sig)==expected['plant_signatures']
    nv=len(old.vertices);edges=arr(old.edges,'vertices',2,np.int32);sharp=arr(old.attributes['sharp_edge'].data,'value',1,bool).ravel();pairs=np.sort(edges[sharp],axis=1);keys=pairs[:,0].astype(np.int64)*nv+pairs[:,1];d=np.load(H/'candidate.npz');sp=d['split_edges'];mask=np.isin(sp[:,0].astype(np.int64)*nv+sp[:,1],keys);mid=d['new_edge_vertices'][mask];sp=sp[mask];pairs=np.concatenate([pairs,np.stack([sp[:,0],mid],axis=1),np.stack([mid,sp[:,1]],axis=1)]);pairs.sort(axis=1)
    started=time.monotonic();r=dict(result='PANEL_SOURCE_SAVE_STARTED',pid=os.getpid(),source_saved=False,native_accepted=False,production_promoted=False)
    try:
        nn=runpy.run_path(str(H/'preview.py'))['build'](q);m=obj.data;m.name='SM_Island02_CliffPanel06';m.update(calc_edges=True);newedges=arr(m.edges,'vertices',2,np.int32);newedges.sort(axis=1);sharpkeys=pairs[:,0].astype(np.int64)*len(m.vertices)+pairs[:,1];values=np.isin(newedges[:,0].astype(np.int64)*len(m.vertices)+newedges[:,1],sharpkeys);attribute=m.attributes.get('sharp_edge') or m.attributes.new('sharp_edge','BOOLEAN','EDGE');attribute.data.foreach_set('value',values);m.update()
        assert np.max(abs(arr(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3)-nn))<1e-6
        assert np.array_equal(arr(m.vertices,'co',3,np.float32),d['vertices']) and np.array_equal(arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3),d['triangles']) and np.array_equal(arr(m.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2),d['corner_uv'])
        assert snapshot(sig)==expected['plant_signatures'] and len(bpy.data.objects)==823;signature=json.loads(json.dumps(sig(obj)))
        bpy.ops.wm.save_as_mainfile(filepath=str(T),compress=True);r['source_saved']=True;bpy.ops.wm.open_mainfile(filepath=str(T),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and json.loads(json.dumps(sig(bpy.data.objects[q['object']])))==signature and snapshot(sig)==expected['plant_signatures']
        (H/'source-readback.json').write_text(json.dumps(dict(terrain_signature=signature,plant_signatures=expected['plant_signatures']),indent=2)+'\n')
        r.update(result='PANEL_SOURCE_SAVED_REOPENED',source=str(T),source_sha256=sha(T),source_bytes=T.stat().st_size,candidate_sha256=sha(H/'candidate.npz'),vertices=len(d['vertices']),triangles=len(d['triangles']),all822_plants_exact=True,root_base_samples=roots['points'],root_gap_change_m=0,finite_geometry_pass=True,scope='Experimental connected cliff panel for actual Unreal comparison. Foot below 3 m, all original plant geometry/poses and sampled support preserved. No native or whole-goal acceptance.')
    except Exception:r.update(result='PANEL_SOURCE_SAVE_FAILED',error=traceback.format_exc());raise
    finally:
        bpy.ops.wm.open_mainfile(filepath=str(S),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and sha(S)==q['parent_sha256'];r.update(parent4_restored_clean=True,elapsed=time.monotonic()-started);(H/'source-manifest.json').write_text(json.dumps(r,indent=2)+'\n')
    return r
