"""Prepare precise existing-stone placements and bed contacts without native mutation."""
from pathlib import Path
import json,gzip,hashlib
import numpy as np
from scipy.spatial.transform import Rotation
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
H=Path(__file__).parent;P=H.with_name('both-shore-natural-v001')
cfg=json.loads((H/'composition.json').read_text());nearby=json.loads((H/'nearby-stones.json').read_text());survey=json.loads((P/'dressing-inspection.json').read_text());d=np.load(P/'flank-proposal.npz');v=d['vertices'];f=d['faces']
tri=mtri.Triangulation(v[:,0],-v[:,1],f);bed=mtri.LinearTriInterpolator(tri,v[:,2]);origin=np.array(cfg['island_origin_cm']);rotation=np.array([[.8,.6],[-.6,.8]])
def local(world):
 p=world.copy();p[:,:2]=(p[:,:2]-origin)@rotation;return p/100
def transformed(vertices,pose):return Rotation.from_quat(pose[3:7]).apply(vertices*pose[7:10])+pose[:3]
rows=[];footprints=[]
for key,xy in cfg['placements_local_xy_m'].items():
 row=next(r for r in nearby if r['key']==key);old=np.array(row['transform']);vertices=np.array(survey['meshes'][row['mesh']]['vertices']);old_world=transformed(vertices,old);old_local=local(old_world);old_bed=bed(old_local[:,0],old_local[:,1]);assert not np.ma.getmaskarray(old_bed).any(),key
 prior_embed=float(np.max(old_bed-old_local[:,2]));new=old.copy();new[:2]=np.array(xy)*100@rotation.T+origin;new_world=transformed(vertices,new);new_local=local(new_world);new_bed=bed(new_local[:,0],new_local[:,1]);assert not np.ma.getmaskarray(new_bed).any(),key
 offset=float(np.max(new_bed-new_local[:,2]))-prior_embed;new[2]+=offset*100;new_world[:,2]+=offset*100;new_local[:,2]+=offset
 assert abs(float(np.max(new_bed-new_local[:,2]))-prior_embed)<1e-9
 assert new_local[:,0].min()>14.5,'Stone enters central approach strip'
 contact=int(np.argmax(new_bed-new_local[:,2]));point_world=new_world[contact].copy();point_world[2]=float(new_bed[contact])*100
 rows.append(dict(row,old_transform=old.tolist(),new_transform=new.tolist(),old_local_xy_m=row['local_xy_m'],new_local_xy_m=xy,prior_embed_cm=prior_embed*100,vertical_delta_cm=offset*100,translation_cm=float(np.linalg.norm(new[:3]-old[:3])),native_bed_contact_cm=point_world.tolist(),source_mesh_vertices=len(vertices),all_vertices_outside_access_strip=True))
 footprints.append(new_local[:,:2])
report=dict(result='BEACH_STONE_COMPOSITION_PROPOSAL',native_applied=False,source_authored=False,world_sha256=hashlib.sha256((H/'world-baseline.json.gz').read_bytes()).hexdigest(),bed_source=str(P/'flank-proposal.npz'),bed_sha256=hashlib.sha256((P/'flank-proposal.npz').read_bytes()).hexdigest(),instances=len(rows),max_translation_cm=max(r['translation_cm'] for r in rows),min_vertical_delta_cm=min(r['vertical_delta_cm'] for r in rows),max_vertical_delta_cm=max(r['vertical_delta_cm'] for r in rows),rows=rows)
(H/'proposal.json').write_text(json.dumps(report,indent=2));fig,axes=plt.subplots(1,2,figsize=(12,7),layout='constrained')
for ax,title,candidate in zip(axes,['Current visible arc','Unequal clusters and open sand'],[False,True]):
 c=ax.tripcolor(tri,v[:,2],shading='gouraud',cmap='terrain',vmin=-3,vmax=2);ax.set(xlim=(17,26),ylim=(215,226),aspect='equal',title=title,xlabel='Island-local east (m)',ylabel='Island-local north (m)');ax.grid(alpha=.15)
 for row,footprint in zip(rows,footprints):
  xy=row['new_local_xy_m'] if candidate else row['old_local_xy_m'];ax.scatter(*xy,c='#6c301e',s=24);ax.annotate(row['key'],xy,fontsize=7,xytext=(3,3),textcoords='offset points')
  if candidate:ax.plot(footprint[:,0],footprint[:,1],'.',color='#5a4638',markersize=.9,alpha=.4)
fig.savefig(H/'composition-plan.png',dpi=140);plt.close(fig)
print({k:v for k,v in report.items() if k!='rows'})
