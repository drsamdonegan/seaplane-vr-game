"""Inspect canopy cover, then seat additional approved trees into gaps in the wooded rim."""
from pathlib import Path
import bpy,json,hashlib,math,os,runpy,copy,random
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path('C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/cove-integration-v001');P=H.with_name('arrival-camp-v001')/'DriftwoodCove_ArrivalCamp.blend'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def inspect():
 assert sha(P)=='535900c6c29a5cce029244041680804ebbb1628fa9afd9376eb7b7dd699a2ae7';bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 terrain=bpy.data.objects['SM_Island02_Continuous69'];bv=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());plants=[o for o in bpy.context.scene.objects if o.name.startswith('Island02_Tree_')];types={};sites=[]
 for o in plants:
  if o.data.name not in types:types[o.data.name]=dict(bounds_m=[list(v) for v in o.bound_box],count=0)
  types[o.data.name]['count']+=1
 for y in range(-20,301,3):
  for x in range(-160,161,3):
   co,n,i,d=bv.ray_cast(Vector((x,-y,140)),Vector((0,0,-1)),220)
   if co is not None and co.z>18 and n.z>.88 and (terrain.data.polygons[i].material_index==2 or n.z>.96):sites.append(dict(position_m=[co.x,-co.y,co.z],normal=[n.x,-n.y,n.z],material=terrain.data.polygons[i].material_index))
 r=dict(result='COVE_INTEGRATION_SOURCE_INSPECTED',pid=os.getpid(),objects=len(bpy.context.scene.objects),plants=len(plants),types=types,plantable_grid_points=len(sites),sampled_plantable_area_m2=len(sites)*9)
 (H/'source-inspection.json').write_text(json.dumps(r,indent=2));(H/'site-survey.json').write_text(json.dumps(sites,indent=2));return r
