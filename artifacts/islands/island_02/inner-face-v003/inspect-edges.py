from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
    source=OUT.parent/'inner-face-v002/DriftwoodCove_InnerFace.blend';oldsource=OUT.parent/'canopy-v023/DriftwoodCove_Canopy.blend'
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and sha(source)=='63a3c70421ddf9bb4c1033deee3cc88f59b9732d42756b08d4b316e0046426a2'
    G=runpy.run_path(str(OUT.parent/'massing-v032/author-qualified-source.py'));a=G['array'];candidate={};records=[]
    for suffix,col in [('02',144),('03',0)]:
        name='SM_Island02_Sector_'+suffix;o=bpy.data.objects[name];v=a(o.data.vertices,'co',3,np.float32);f=a(o.data.loops,'vertex_index',1,np.int32).reshape(-1,3)
        xy=v[:,:2].astype(float)*[1,-1]-[0,161.16];theta=np.arctan2(xy[:,1],xy[:,0]);mask=np.all((abs(theta-theta[col*232])<1e-6)[f],axis=1)
        edges=np.sort(np.concatenate([f[mask][:,[0,1]],f[mask][:,[1,2]],f[mask][:,[2,0]]]),axis=1);unique,count=np.unique(edges,axis=0,return_counts=True);boundary=[tuple(x) for x in unique[count==1]]
        flags={tuple(sorted(e.vertices)):e.use_edge_sharp for e in o.data.edges};candidate[name]=dict(signature=G['signature'](o),boundary=boundary,flags={k:flags[k] for k in boundary})
    bpy.ops.wm.open_mainfile(filepath=str(oldsource),use_scripts=False,load_ui=False)
    try:
        for name,c in candidate.items():
            flags={tuple(sorted(e.vertices)):e.use_edge_sharp for e in bpy.data.objects[name].data.edges}
            assert all(k in flags for k in c['boundary']);restore=[list(map(int,k)) for k in c['boundary'] if flags[k] and not c['flags'][k]]
            records.append(dict(name=name,boundary_edges=len(c['boundary']),original_sharp_edges=sum(flags[k] for k in c['boundary']),candidate_sharp_edges=sum(c['flags'].values()),edges_to_restore=restore))
    finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    assert all(G['signature'](bpy.data.objects[name])==c['signature'] for name,c in candidate.items())
    report=dict(result='SOURCE_CAP_EDGE_LOSS_CONFIRMED',source_sha256=sha(source),original_sha256=sha(oldsource),records=records)
    (OUT/'edge-plan.json').write_text(json.dumps(report,indent=2)+'\n');return report
