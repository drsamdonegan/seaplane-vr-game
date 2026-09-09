"""Metric chart packing for the inspected pier; execute through Blender MCP.

Reuses the valid projected charts and connected beam nets. Only UV1 changes.
Pixel-space shelves make the gutter and usable texel density explicit.
"""
from pathlib import Path
import bpy, hashlib, importlib.util, json
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/pier-lightmap-uv-v3'
OUT=ROOT/'artifacts/environment/pier-lightmap-uv-v4'


def charts(data):
    uv=data['uv1'].reshape(-1,3,2).astype(float)
    ids=data['loops'].reshape(-1,3)
    points=data['vertices'][ids].astype(float)
    parents=list(range(len(uv)))
    def root(i):
        while parents[i]!=i:parents[i]=parents[parents[i]];i=parents[i]
        return i
    edges={}
    for i in range(len(uv)):
        for j,k in [(0,1),(1,2),(2,0)]:
            key=tuple(sorted(((int(ids[i,j]),*uv[i,j]),(int(ids[i,k]),*uv[i,k]))))
            if key in edges:parents[root(i)]=root(edges[key])
            else:edges[key]=i
    groups={}
    for i in range(len(uv)):groups.setdefault(root(i),[]).append(i)
    result=[]
    for index,faces in enumerate(groups.values()):
        q=uv[faces].copy();p=points[faces]
        a,b=q[:,1]-q[:,0],q[:,2]-q[:,0]
        uv_area=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]).sum()/2
        world_area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1).sum()/2
        assert uv_area>0 and world_area>0
        q*=np.sqrt(world_area/uv_area)
        q-=q.min((0,1));size=q.max((0,1))
        if size[1]>size[0]:q=q[:,:,[1,0]];q[:,:,0]*=-1;q-=q.min((0,1));size=q.max((0,1))
        result.append(dict(index=index,faces=faces,uv=q,size=size))
    return result


def pack(items,resolution,density):
    border=4.5;gap=4.5;limit=resolution-2*border
    rectangles=[(c,c['size'][0]*density+gap,c['size'][1]*density+gap) for c in items]
    rectangles.sort(key=lambda r:(-r[2],-r[1],r[0]['index']))
    rows=[];height=0;placements={}
    for chart,w,h in rectangles:
        if w>limit+gap or h>limit+gap:return None
        choices=[(limit+gap-row['used']-w,i) for i,row in enumerate(rows) if row['height']>=h and row['used']+w<=limit+gap]
        if choices:row=rows[min(choices)[1]]
        else:
            if height+h>limit+gap:return None
            row=dict(y=height,height=h,used=0);rows.append(row);height+=h
        placements[chart['index']]=(row['used']+border,row['y']+border)
        row['used']+=w
    return placements


def main():
    assert not OUT.exists() and not bpy.data.is_dirty
    spec=importlib.util.spec_from_file_location('_pier_uv_snapshot',ROOT/'scripts/game/author_pier_lightmap_uv.py')
    common=importlib.util.module_from_spec(spec);spec.loader.exec_module(common)
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE/'PierLightmapUV.blend'),use_scripts=False,load_ui=False)
    report=json.loads((SOURCE/'manifest.json').read_text())
    OUT.mkdir(parents=True)
    for row in report['lods']:
        name=row['name'];data=np.load(SOURCE/(name+'.npz'))
        obj=bpy.data.objects[name];before=common.snapshot(obj.data)
        assert all(np.array_equal(data[k],v) for k,v in before.items())
        if row['base']=='SM_Pier_Understructure':row['provisional_base_resolution']=512
        resolution=row['provisional_base_resolution']//2**row['lod'];row['effective_resolution']=resolution
        items=charts(data)
        low=0.;high=float(resolution)
        assert pack(items,resolution,.1) is not None
        for _ in range(24):
            middle=(low+high)/2
            if pack(items,resolution,middle) is None:high=middle
            else:low=middle
        density=low*.995;placements=pack(items,resolution,density)
        assert density>=4, 'Allocation cannot provide useful lighting density'
        uv=np.zeros((len(obj.data.polygons),3,2),dtype=np.float32)
        for chart in items:uv[chart['faces']]=(chart['uv']*density+placements[chart['index']])/resolution
        obj.data.uv_layers[1].data.foreach_set('uv',uv.ravel())
        assert all(np.array_equal(v,common.snapshot(obj.data)[k]) for k,v in before.items())
        np.savez_compressed(OUT/(name+'.npz'),**before,uv1=uv.reshape(-1,2))
        row.update(charts=len(items),chart_average_texels_per_metre=density,pixel_gutter=4.5,pixel_border=4.5)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'PierLightmapUV.blend'))
    report.update(status='SOURCE_SAVED_REQUIRES_LAYOUT_VERIFICATION',repair='Reuse validated charts; normalize chart area in metres and pack deterministic pixel-space shelves. Geometry, UV0, normals and colours unchanged.',
                  candidate_sha256=hashlib.sha256((OUT/'PierLightmapUV.blend').read_bytes()).hexdigest())
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    return dict(status=report['status'],lods=report['lods'])
