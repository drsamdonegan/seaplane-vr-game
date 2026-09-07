"""Blender MCP analysis of existing cliff foot and plateau seam, without scene changes."""
from pathlib import Path
import json,math,hashlib
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2]
def main():
    root=ROOT/'artifacts/navigation/island-nav-900x30-runtime-v1/persisted'
    names=['SM_NAV_InteriorCliff_01','SM_NAV_InteriorCliff_02_A','SM_NAV_InteriorCliff_02_B','SM_NAV_InteriorCliff_03','SM_NAV_InteriorCliff_04']
    verts=[];faces=[];hashes={}
    for name in names:
        path=root/(name+'.npz');a=np.load(path);offset=len(verts);verts.extend(a['verts'].tolist());faces.extend((a['faces']+offset).tolist());hashes[name]=hashlib.sha256(path.read_bytes()).hexdigest()
    tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
    top=np.asarray(json.loads((ROOT/'gates/environment-reshape/shared-cliff-top.json').read_text()))
    angles=np.mod(np.arctan2(top[:,1]-80,top[:,0]),2*math.pi);radius=np.linalg.norm(top[:,:2]-[0,80],axis=1)
    order=np.argsort(angles);angles=angles[order];radius=radius[order];heights=top[order,2]
    rows=[]
    for i in range(720):
        theta=2*math.pi*i/720;direction=Vector((math.cos(theta),math.sin(theta),0))
        hit,normal,index,distance=tree.ray_cast(Vector((0,80,3.2)),direction,400)
        cap=float(np.interp(theta,angles,radius,period=2*math.pi));height=float(np.interp(theta,angles,heights,period=2*math.pi))
        rows.append({'angle_deg':i/2,'foot_radius_m':float(distance) if hit else None,'top_radius_m':cap,'top_height_m':height})
    result={'result':'CLIFF_CONTOURS_MEASURED','scene_file':bpy.data.filepath,'scene_objects':len(bpy.data.objects),'origin_blender_m':[0,80],'foot_height_m':3.2,'source_sha256':hashes,'rows':rows}
    out=ROOT/'gates/environment-reshape/cliff-contours.json';out.write_text(json.dumps(result,indent=2)+'\n')
    return {'result':result['result'],'receipt':str(out),'rays':len(rows),'hits':sum(r['foot_radius_m'] is not None for r in rows),'scene_unchanged':True}
