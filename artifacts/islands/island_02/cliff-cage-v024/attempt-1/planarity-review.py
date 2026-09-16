"""Independent saved-face plane and actual shading-normal check."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy
H=Path(__file__).parent

def run():
    q=json.loads((H/'config.json').read_text());source=H/q['candidate'];assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    cage=np.load(H/'face-cage.npz');v=cage['control_vertices_m'];f=cage['control_triangles'];normals=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);normals/=np.linalg.norm(normals,axis=1)[:,None]
    records=[]
    for name in ('SM_Island02_Sector_04','SM_Island02_Sector_05'):
        o=bpy.data.objects[name];m=o.data;xyz=np.asarray([tuple(x.co) for x in m.vertices]);faces=np.asarray([tuple(x.vertices) for x in m.polygons]);d=np.load(H/(name+'.npz'));base=d['before_vertices'];top=np.full(len(xyz),45.)
        c=runpy.run_path(str(H/'evaluator.py'))['diagnostic'](q,base,d['top_values'],d['stable_chart']);owner=c['owner'];same=(owner[faces[:,0]]==owner[faces[:,1]])&(owner[faces[:,0]]==owner[faces[:,2]])&(owner[faces[:,0]]>=0)
        # Verify only faces wholly on the cage (exclude boundary/top fades by actual position).
        target=c['target'];on=np.max(abs(xyz-target),axis=1)<2e-5;select=same&np.all(on[faces],axis=1)
        ids=np.flatnonzero(select);assert len(ids)>1000
        planes=owner[faces[ids,0]];anchor=v[f[planes,0]];error=np.max(abs(np.einsum('ijk,ik->ij',xyz[faces[ids]]-anchor[:,None,:],normals[planes])),axis=1)
        geom=np.cross(xyz[faces[ids,1]]-xyz[faces[ids,0]],xyz[faces[ids,2]]-xyz[faces[ids,0]]);geom/=np.linalg.norm(geom,axis=1)[:,None]
        plane_angle=np.degrees(np.arccos(np.clip(abs(np.einsum('ij,ij->i',geom,normals[planes])),0,1)))
        flat=[int(i) for i in ids if not m.polygons[int(i)].use_smooth];assert flat
        corner=np.array([tuple(n.vector) for n in m.corner_normals]);shade=[];geomshade=[]
        for i in flat:
            p=m.polygons[i];n=np.array(p.normal);shade.extend(np.degrees(np.arccos(np.clip(corner[p.loop_start:p.loop_start+3]@n,-1,1))).tolist())
            tri=xyz[faces[i]];gn=np.cross(tri[1]-tri[0],tri[2]-tri[0]);gn/=np.linalg.norm(gn)
            cn=corner[p.loop_start:p.loop_start+3];cn=cn/np.linalg.norm(cn,axis=1)[:,None]
            geomshade.extend(np.degrees(np.arccos(np.clip(cn@gn,-1,1))).tolist())
        assert error.max()<2e-5
        assert max(geomshade)<.1
        records.append(dict(name=name,verified_plane_faces=len(ids),distinct_control_faces=len(set(planes)),max_plane_distance_m=float(error.max()),geometric_normal_angle_percentiles_deg=np.percentile(plane_angle,[50,95,100]).tolist(),flat_faces=len(flat),actual_shading_vs_blender_polygon_normal_percentiles_deg=np.percentile(shade,[50,95,100]).tolist(),actual_shading_vs_double_geometric_normal_percentiles_deg=np.percentile(geomshade,[50,95,100]).tolist(),custom_normals=m.has_custom_normals))
    r=dict(result='SAVED_FINAL_SPACE_CAGE_PLANE_REVIEW',source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),records=records,scope='Actual saved mesh faces wholly contained in one cage triangle and outside blend zones. Curved blends and faces crossing cage edges are excluded and require visual review. Not art/native/collision acceptance.')
    (H/'planarity-review.json').write_text(json.dumps(r,indent=2)+'\n');return r
