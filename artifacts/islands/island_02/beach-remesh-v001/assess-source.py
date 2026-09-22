"""Read-only source profiles and conservative local stone envelope review."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent

def run():
 assert not bpy.data.is_dirty
 p=np.load(H/'patch-proposal.npz');manifest=json.loads((H/'source-manifest.json').read_text());assert Path(bpy.data.filepath).resolve()==Path(manifest['source']).resolve()
 trees=[BVHTree.FromPolygons(a.tolist(),p['faces'].tolist(),all_triangles=True) for a in [p['original_vertices'],p['vertices']]];profiles=[]
 for axis,levels in [('x',[-30,-25,-20,-15,-10,0,10,15,20,25,30]),('y',[204,210,214,218,220,222,224,226,230])]:
  for level in levels:
   rows=[]
   for t in np.arange(198 if axis=='x' else -38,240.001 if axis=='x' else 38.001,.1):
    x,y=(level,t) if axis=='x' else (t,level);pair=[]
    for tree in trees:
     co,n,face,dist=tree.ray_cast(Vector((float(x),-float(y),8)),Vector((0,0,-1)),30);pair.append(dict(z=float(co.z),slope=float(np.degrees(np.arccos(np.clip(n.z,-1,1))))) if co else None)
    rows.append(dict(t=float(t),before=pair[0],after=pair[1]))
   profiles.append(dict(axis=axis,level=level,samples=rows))
 (H/'proposal-profiles.json').write_text(json.dumps(profiles,indent=2)+'\n')
 cfg=json.loads((H/'design-config.json').read_text());rect=cfg['protected_bed_rectangle_m'];berth=json.loads((H/'berth-design.json').read_text());stone_rows=[];stone_before=json.loads((H/'stone-before.json').read_text())
 for obj in bpy.context.scene.objects:
  if not obj.name.startswith(('Island02_BeachScatter_','Island02_ReefShelf_')):continue
  stone_before[obj.name]['mesh_name']=obj.data.name
  a=np.array([list(obj.matrix_world@v.co) for v in obj.data.vertices]);a[:,1]*=-1;lo=a.min(0);hi=a.max(0)
  if lo[0]>rect[1][0] or hi[0]<rect[0][0] or lo[1]>rect[1][1] or hi[1]<rect[0][1]:continue
  stone_rows.append(dict(name=obj.name,local_aabb_m=[lo.tolist(),hi.tolist()],conservative_bed_design_body_gap_m=berth['conservative_body_bottom_m']-float(hi[2])))
 r=dict(result='SAVED_REMESH_SOURCE_REVIEW',profiles=len(profiles),stones_overlapping_rectangle=len(stone_rows),stone_aabb_candidates_above_design_body_bottom=[x for x in stone_rows if x['conservative_bed_design_body_gap_m']<0],minimum_conservative_stone_gap_m=min([x['conservative_bed_design_body_gap_m'] for x in stone_rows],default=None),scope='Profiles of the saved mesh proposal and conservative source stone AABBs. Rectangle includes unused corner regions; overlap candidates need exact geometry/native swept-box testing before judging actual berth usability.',source_clean=not bpy.data.is_dirty,whole_goal_accepted=False)
 (H/'source-assessment.json').write_text(json.dumps(r,indent=2)+'\n');(H/'channel-stones.json').write_text(json.dumps(stone_rows,indent=2)+'\n');(H/'stone-before.json').write_text(json.dumps(stone_before,indent=2)+'\n');return r
