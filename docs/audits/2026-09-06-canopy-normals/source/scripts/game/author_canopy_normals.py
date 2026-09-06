"""Blender MCP: inspect and author closed-lobe normals across the fixed84 source meshes."""
from pathlib import Path
from collections import Counter,defaultdict
import hashlib,json,math
import bpy,numpy as np

ROOT=Path(__file__).resolve().parents[2]
PROFILE=ROOT/'scripts/game/canopy_normals_profile.json'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def array(items,field,width,dtype=np.float32):
    a=np.empty(len(items)*width,dtype=dtype);items.foreach_get(field,a);return a.reshape((-1,width)) if width>1 else a
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def geometry(o):
    m=o.data
    return {'vertices':digest(array(m.vertices,'co',3)),'loops':digest(array(m.loops,'vertex_index',1,np.int32)),
      'polygon_starts':digest(array(m.polygons,'loop_start',1,np.int32)),'polygon_sizes':digest(array(m.polygons,'loop_total',1,np.int32)),
      'material_indices':digest(array(m.polygons,'material_index',1,np.int32)),
      'materials':[s.material.name if s.material else None for s in o.material_slots],
      'uvs':{u.name:digest(array(u.data,'uv',2)) for u in m.uv_layers},
      'colours':{c.name:{'domain':c.domain,'type':c.data_type,'value':digest(array(c.data,'color',4))} for c in m.color_attributes},
      'transform':[[float(v) for v in row] for row in o.matrix_world],
      'modifiers':[(v.name,v.type) for v in o.modifiers]}
def closed_lobes(o,p):
    m=o.data;verts=array(m.vertices,'co',3).astype(np.float64);parent=list(range(len(verts)))
    def find(v):
        while parent[v]!=v:parent[v]=parent[parent[v]];v=parent[v]
        return v
    for face in m.polygons:
        first=int(face.vertices[0])
        for v in face.vertices[1:]:parent[find(int(v))]=find(first)
    groups=defaultdict(list)
    for face in m.polygons:groups[find(int(face.vertices[0]))].append(face.index)
    kept=[];excluded=Counter()
    for faces in groups.values():
        roles={o.material_slots[m.polygons[i].material_index].material.name for i in faces}
        if not all(x.startswith('MAT_Leaf_') for x in roles):excluded['nonleaf']+=1;continue
        if len(faces)<p['minimum_closed_lobe_polygons']:excluded['small_or_card']+=1;continue
        edges=Counter();vertices=set()
        for i in faces:
            vs=list(m.polygons[i].vertices);vertices.update(vs)
            edges.update(tuple(sorted((vs[j],vs[(j+1)%len(vs)]))) for j in range(len(vs)))
        if any(n!=2 for n in edges.values()):excluded['open_or_nonmanifold']+=1;continue
        size=np.ptp(verts[list(vertices)],axis=0)
        if max(size)<=0 or min(size)/max(size)<p['minimum_lobe_axis_ratio']:excluded['thin_volume']+=1;continue
        kept.append(faces)
    return kept,dict(excluded)
def candidate_normals(o,groups,p):
    m=o.data;positions=array(m.vertices,'co',3).astype(np.float64)
    original=array(m.corner_normals,'vector',3);wanted=original.copy();selected=[]
    for group in groups:
        incident=defaultdict(list)
        cosine=math.cos(math.radians(p['maximum_smoothing_crease_degrees']))
        for i in group:
            face=m.polygons[i];vs=list(face.vertices);normal=np.array(face.normal,dtype=float)
            assert np.isfinite(normal).all() and np.linalg.norm(normal)>.99
            for j,v in enumerate(vs):
                a=positions[vs[j-1]]-positions[v];b=positions[vs[(j+1)%len(vs)]]-positions[v]
                denom=np.linalg.norm(a)*np.linalg.norm(b);assert denom>1e-12,'Degenerate lobe corner'
                angle=math.acos(float(np.clip(a.dot(b)/denom,-1,1)));incident[v].append((normal,angle))
        for i in group:
            face=m.polygons[i];selected.append(i)
            for loop in face.loop_indices:
                v=m.loops[loop].vertex_index;face_normal=np.array(face.normal,dtype=float)
                n=sum((normal*angle for normal,angle in incident[v] if normal.dot(face_normal)>=cosine),np.zeros(3,dtype=float))
                length=np.linalg.norm(n);assert length>1e-9
                wanted[loop]=n/length
    return original,wanted,selected
def main(mode):
    assert mode in ('INSPECT','AUTHOR')
    p=read(PROFILE);source=ROOT/p['source'];assert sha(source)==p['source_sha256'] and sha(ROOT/p['plan'])==p['plan_sha256']
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty,'Exact clean source must be inspected/opened first'
    plan=read(ROOT/p['plan']);names=[r['prototype']+('' if lod==0 else '_LOD'+str(lod)) for r in plan['prototypes'] for lod in range(4)]
    assert set(bpy.data.objects.keys())==set(names) and len(names)==84
    out=ROOT/p['destination'];report={'schema':'canopy-normals-author-v1','mode':mode,'source_sha256':sha(source),'profile_sha256':sha(PROFILE),'script_sha256':sha(__file__),'rows':[],'whole_game_acceptance':False}
    if mode=='AUTHOR':assert not out.exists(),'Retain previous candidate';out.mkdir(parents=True)
    baseline={};expectations={}
    for name in names:
        o=bpy.data.objects[name];assert o.type=='MESH' and not o.modifiers and tuple(o.scale)==(1,1,1)
        baseline[name]=geometry(o);groups,excluded=closed_lobes(o,p);old,wanted,selected=candidate_normals(o,groups,p)
        mask=np.zeros(len(old),dtype=bool)
        for i in selected:mask[list(o.data.polygons[i].loop_indices)]=True
        assert len(selected)>0,'Every LOD must have at least one supported closed crown lobe'
        angles=np.degrees(np.arccos(np.clip(np.sum(old*wanted,axis=1),-1,1)))
        assert float(angles[mask].max())<=p['maximum_smoothing_crease_degrees']+.01,'Inverted or over-smoothed source corner'
        row={'object':name,'closed_lobes':len(groups),'selected_polygons':len(selected),'excluded_components':excluded,'selected_corners':int(mask.sum()),'normal_change_deg':dict(zip(('p50','p90','max'),np.quantile(angles[mask],[.5,.9,1]).tolist())),'geometry':baseline[name]}
        if mode=='AUTHOR':
            flags=array(o.data.polygons,'use_smooth',1,np.bool_)
            sharp_flags=array(o.data.edges,'use_edge_sharp',1,np.bool_)
            for i in selected:o.data.polygons[i].use_smooth=True
            o.data.normals_split_custom_set(wanted.tolist());o.data.update()
            actual=array(o.data.corner_normals,'vector',3)
            # Some isolated source lobes cannot round-trip these requested directions
            # through Blender's native custom-normal representation. Keep those complete
            # disconnected lobes original; never widen the authored-normal tolerance.
            bad=np.max(np.abs(actual-wanted),axis=1)>=.002
            rejected=[g for g in groups if any(bad[l] for i in g for l in o.data.polygons[i].loop_indices)]
            row['native_first_max_error']=float(np.max(np.abs(actual-wanted)))
            row['preserved_unrepresentable_lobes']=len(rejected)
            if rejected:
                rejected_faces={i for g in rejected for i in g}
                for i in rejected_faces:
                    face=o.data.polygons[i];face.use_smooth=bool(flags[i])
                    for l in face.loop_indices:
                        wanted[l]=old[l];mask[l]=False
                        e=o.data.loops[l].edge_index;o.data.edges[e].use_edge_sharp=bool(sharp_flags[e])
                selected=[i for i in selected if i not in rejected_faces]
                assert selected,'No supported smoothed lobe remains'
                o.data.normals_split_custom_set(wanted.tolist());o.data.update()
                actual=array(o.data.corner_normals,'vector',3)
            row.update(authored_lobes=len(groups)-len(rejected),authored_polygons=len(selected),
                       authored_corners=int(mask.sum()),native_final_max_error=float(np.max(np.abs(actual-wanted))))
            assert geometry(o)==baseline[name],'Normals edit changed geometry/channels/transform'
            assert np.max(np.abs(actual-wanted))<.002,'Native authored normal differs'
            assert np.max(np.abs(actual[~mask]-old[~mask]))<.002,'Unselected normal changed'
            unselected=np.ones(len(flags),dtype=bool);unselected[selected]=False
            assert np.array_equal(array(o.data.polygons,'use_smooth',1,np.bool_)[unselected],flags[unselected])
            selected_edges={o.data.loops[l].edge_index for i in selected for l in o.data.polygons[i].loop_indices}
            other_edges=np.ones(len(sharp_flags),dtype=bool);other_edges[list(selected_edges)]=False
            assert np.array_equal(array(o.data.edges,'use_edge_sharp',1,np.bool_)[other_edges],sharp_flags[other_edges]),'Unselected edge sharp flag changed'
            np.savez_compressed(out/(name+'-normals.npz'),original=old,expected=wanted,actual=actual,selected=mask)
            expectations[name]=(actual,array(o.data.polygons,'use_smooth',1,np.bool_),array(o.data.edges,'use_edge_sharp',1,np.bool_))
        report['rows'].append(row)
    if mode=='AUTHOR':
        target=out/'Canopy_Normals.blend';bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
        bpy.ops.wm.open_mainfile(filepath=str(target));assert not bpy.data.is_dirty and sha(source)==p['source_sha256']
        for name,(normals,flags,sharp_flags) in expectations.items():
            o=bpy.data.objects[name];assert geometry(o)==baseline[name]
            assert np.array_equal(array(o.data.corner_normals,'vector',3),normals) and np.array_equal(array(o.data.polygons,'use_smooth',1,np.bool_),flags)
            assert np.array_equal(array(o.data.edges,'use_edge_sharp',1,np.bool_),sharp_flags)
        report.update(saved_blend=target.relative_to(ROOT).as_posix(),saved_blend_sha256=sha(target),saved_reopened=True,geometry_channels_transforms_preserved=True)
        (out/'author.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    else:assert not bpy.data.is_dirty
    return report
