"""Offline layout for a short, irregular understorey comparison. No native mutations."""
from pathlib import Path
import json,gzip,hashlib,math,numpy as np
from scipy.spatial import cKDTree
H=Path(__file__).absolute().parent;P=H.with_name('home-cliff-join-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert not (H/'proposal02.json').exists();inspection=read(H/'asset-inspection.json');groups=sorted([g for g in inspection['groups'] if '/CompactShrubs_V1Trial/' in g['mesh']],key=lambda x:x['mesh']);assert len(groups)==3
ground=np.load(P/'wall-upper.npz');v=ground['vertices'];f=ground['triangles'];mat=ground['material_indices'];rim=np.intersect1d(np.unique(f[mat==0]),np.unique(f[mat==1]));p=v[rim,:2];xy=p-[0,195.25];angles=np.degrees(np.arctan2(xy[:,1],xy[:,0]));radii=np.linalg.norm(xy,axis=1)
world=json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes()));roots=[]
for a in world['actors'].values():
 for c in a['components'].values():
  if c.get('observable_render_eligible') and any(tag in (c.get('mesh') or '') for tag in ['/HomeCanopyDistance_V1/','/SmallPlants_V1/','/CompactShrubs_V1Trial/']):
   roots.extend([[t[0]/100,-t[1]/100] for t in c['instance_local_transforms']])
tree=cKDTree(roots);rng=np.random.default_rng(23102);items=[];omitted=[]
for cluster,angle in enumerate([-51,-46.8,-42.5,-37.6,-33.2,-28.1,-24.5,-19.0,-14.2,-8.8,-4.9,.7,5.0,9.0,13.2,15.4,17.8,20.1,22.0,24.6,28.7,33.8,38.0,42.7,47.1,52.9,58.1,63.4,68.0,74.1,79.0]):
 for j,(tangent,inset) in enumerate([(-1.2,3.1),(.9,4.6),(1.4,2.65),(-.6,6.0)][:3+cluster%2]):
  a=math.radians(angle+tangent/4.5);near=np.argsort(abs(angles-math.degrees(a)))[:3]
  assert max(abs(angles[near]-math.degrees(a)))<1.5
  edge=np.percentile(radii[near],90);u=np.array([math.cos(a),math.sin(a)]);point=np.array([0,195.25])+u*(edge-inset);distance=float(tree.query(point)[0])
  if distance<1.05:omitted.append(dict(cluster=cluster,reason='Retain space around existing plant',nearest_trunk_m=distance));continue
  variant=(cluster+j)%3;g=groups[variant];scale=float(rng.uniform(.72,1.06));height=float(rng.uniform(.78,1.23));yaw=float(rng.uniform(-180,180));items.append(dict(name='HomeForestEdge02_%02d'%len(items),cluster=cluster,variant=variant,source_xy_m=point.tolist(),yaw_deg=yaw,scale=[scale,scale,height],custom_data=[0.,0.],nearest_trunk_m=distance,edge_inset_m=inset))
result=dict(result='OFFLINE_FOREST_EDGE_PROPOSAL',scope='Irregular understorey pockets along the existing larger-island outer forest rim, -51 to 79 degrees; canopy and terrain unchanged.',world_sha256=sha(H/'world-baseline.json.gz'),ground_file=str(P/'wall-upper.npz'),ground_sha256=sha(P/'wall-upper.npz'),source=str(P/'HomeCliffJoin02.blend'),source_sha256=read(P/'wall-source-manifest.json')['sha256'],groups=groups,mesh_info={g['mesh']:inspection['meshes'][g['mesh']] for g in groups},items=items,omitted=omitted,seed=23102,ground_fit_pending=True,native_visual_acceptance=False)
(H/'proposal02.json').write_text(json.dumps(result,indent=2)+'\n');print('Proposed',len(items),'shrubs across 31 proposed clumps;',len(omitted),'positions omitted near mature trunks.')
