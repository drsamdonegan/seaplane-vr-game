from pathlib import Path
import bpy,numpy as np,json,runpy,os,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('cliff-cage-v067')
def run():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==(P/'DriftwoodCove_ContinuousStudy.blend').resolve()
    assert not (H/'footprint-review.json').exists();start=time.monotonic();q=json.loads((H/'footprint-config.json').read_text());level=q['section_local_height_m'];G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array']
    terrain=bpy.data.objects['SM_Island02_Continuous67'];bvh=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());prototypes={};rows=[];samples=[];ids=[];gaps=[]
    plants=sorted([o for o in bpy.data.objects if o.name.startswith('Island02_Tree_')],key=lambda x:x.name)
    for index,o in enumerate(plants):
        key=o.data.name
        if key not in prototypes:
            m=o.data;v=arr(m.vertices,'co',3,np.float32).astype(float);m.calc_loop_triangles();f=arr(m.loop_triangles,'vertices',3,np.int32);xyz=v[f];cross=(xyz[:,:,2].min(1)<level)&(xyz[:,:,2].max(1)>level);segments=[]
            for tri in xyz[cross]:
                points=[]
                for a,b in [(0,1),(1,2),(2,0)]:
                    if (tri[a,2]<level)!=(tri[b,2]<level):points.append(tri[a]+(tri[b]-tri[a])*((level-tri[a,2])/(tri[b,2]-tri[a,2])))
                if len(points)==2:segments.append(points)
            assert segments,key
            prototypes[key]=dict(segments=np.array(segments),lower=v[v[:,2]<=level],vertex_count=len(v))
        proto=prototypes[key];M=np.asarray(o.matrix_world);segments=proto['segments']@M[:3,:3].T+M[:3,3];points=[]
        for a,b in segments:
            count=max(2,int(np.ceil(np.linalg.norm(b-a)/q['maximum_sample_spacing_world_m']))+1);points.extend(np.linspace(a,b,count))
        section_count=len(points);points.extend(proto['lower']@M[:3,:3].T+M[:3,3]);points=np.asarray(points);allgap=[]
        for p in points:
            hit=bvh.ray_cast(Vector((p[0],p[1],110)),Vector((0,0,-1)),160)[0];assert hit is not None,(o.name,p.tolist());allgap.append(float(p[2]-hit.z))
        allgap=np.asarray(allgap);worst=int(allgap.argmax());bad=allgap>q['report_gap_above_m'];row=dict(id=int(o.name[-4:]),name=o.name,prototype=key,location_blender_m=list(o.location),section_samples=section_count,lower_vertex_samples=len(points)-section_count,maximum_gap_m=float(allgap.max()),minimum_gap_m=float(allgap.min()),samples_above_ground=int(bad.sum()),worst_point_blender_m=points[worst].tolist(),section_maximum_gap_m=float(allgap[:section_count].max()),lower_vertex_maximum_gap_m=float(allgap[section_count:].max()))
        rows.append(row);samples.append(points.astype(np.float32));gaps.append(allgap.astype(np.float32));ids.append(np.full(len(points),row['id'],np.int32))
    np.savez_compressed(H/'footprint-samples.npz',points=np.concatenate(samples),gap_m=np.concatenate(gaps),plant_ids=np.concatenate(ids))
    worst=sorted(rows,key=lambda x:x['maximum_gap_m'],reverse=True);failed=[r for r in rows if r['samples_above_ground']]
    result=dict(result='SAVED67_ACTUAL_TRUNK_FOOTPRINT_DIAGNOSIS',pid=os.getpid(),plants=len(rows),sample_count=sum(len(p) for p in samples),trees_with_gap_over_report_threshold=len(failed),maximum_gap_m=worst[0]['maximum_gap_m'],worst=worst[:20],rows=rows,source_unchanged=not bpy.data.is_dirty,elapsed=time.monotonic()-start,scope=q['scope'])
    (H/'footprint-review.json').write_text(json.dumps(result,indent=2)+'\n');return {k:v for k,v in result.items() if k not in ['rows','worst']}|dict(worst=worst[:5])
