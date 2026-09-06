"""Read-only Pass3.F size/spacing/camera audit from current native transforms."""
from pathlib import Path
import hashlib,json
import numpy as np
from scipy.spatial import cKDTree

ROOT=Path(__file__).resolve().parents[2]
WORLD=ROOT/'gates/mcp/p3-water-grid-finish-1/after.json'
PLAN=ROOT/'docs/audits/2026-09-05-navigation-foliage-native-plan/native-contract.json'
OUT=ROOT/'gates/p3-canopy-composition/host-audit-1.json'


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def summary(a): return {k:float(v) for k,v in zip(('min','p10','p50','p90','max'),np.quantile(a,[0,.1,.5,.9,1]))}


def main():
    assert not OUT.exists(),'Retain prior evidence'
    world=json.loads(WORLD.read_text());plan=json.loads(PLAN.read_text());rows=[];points=[];widths=[];heights=[]
    for row in plan['prototypes']:
        matches=[a for a in world['actors'].values() if row['actor_tag_proposed'] in a['tags']]
        assert len(matches)==1
        components=[c for c in matches[0]['components'].values() if 'instance_count' in c]
        assert len(components)==1;c=components[0]
        assert c['mesh']==row['derivative_mesh_proposed']+'.'+row['prototype'] and c['instance_count']==row['instance_count']
        poses=np.asarray(c['instance_local_transforms']);assert np.max(np.abs(poses[:,7:]-1))<1e-6
        assert c['world_transform']==[0,0,0,0,0,0,1,1,1,1]
        bounds=np.asarray(row['lods'][0]['bounds_unreal_cm'])/100
        size=bounds[1]-bounds[0];width=float(np.sqrt(size[0]*size[1]))
        points.extend(poses[:,:3]/100);widths.extend([width]*len(poses));heights.extend([size[2]]*len(poses))
        rows.append({'prototype':row['prototype'],'instances':len(poses),'lod0_size_m':size.tolist(),
                     'source_geometry_file':row['lods'][0]['source_arrays'],'material_mapping':row['material_mapping']})
    points=np.asarray(points);widths=np.asarray(widths)
    nearest=cKDTree(points[:,:2]).query(points[:,:2],k=2)[0][:,1]
    captures=json.loads((ROOT/'docs/audits/2026-09-06-pass2-exit/views/manifest.json').read_text(encoding='utf-8-sig'))
    cameras={}
    for row in captures['views']:
        if row['name'] not in ('pier','exterior','aerial'): continue
        loc=row['arguments']['captureTransform']['location'];pos=np.array([loc[k] for k in ('x','y','z')])/100
        distance=np.linalg.norm(points-pos,axis=1)
        cameras[row['name']]={'camera_m':pos.tolist(),'root_distance_m':summary(distance),'roots_beyond_current_1500m_cull':int(np.sum(distance>1500))}
    report={'schema':'canopy-composition-audit-v1','scope':'Read-only native transforms plus previously verified prototype/source summaries; no new render/cull/ground query',
            'sources':{str(f.relative_to(ROOT)):sha(f) for f in (WORLD,PLAN,Path(__file__))},
            'instances':len(points),'prototypes':rows,'root_bounds_m':[points.min(axis=0).tolist(),points.max(axis=0).tolist()],
            'equivalent_xy_bound_diameter_m':summary(widths),'height_m':summary(heights),'nearest_root_spacing_xy_m':summary(nearest),
            'cameras':cameras,'all_leaf_roles_share_one_material':all(len(set(v for k,v in row['material_mapping'].items() if 'Leaf' in k))==1 for row in rows),
            'limits':['XY bounds are not measured crown silhouettes or actual coverage.','Root distances are a culling lead, not proof of rendered HISM visibility.',
                      'Original ground-support proof is historical; any changed footprint must be rechecked.'],'acceptance_eligible':False}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('prototypes','sources')},indent=2))


if __name__=='__main__': main()
