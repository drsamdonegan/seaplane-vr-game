"""Deterministic original soil/litter PBR tile, authored in Blender through MCP."""
from pathlib import Path
import hashlib
import json
import math
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]

def main():
    assert not bpy.data.filepath and not bpy.data.is_dirty, 'Use inspected clean dedicated Blender scene'
    p = json.loads((ROOT/'scripts/game/environment_ground_finish.json').read_text())
    out = ROOT/p['source_directory']
    assert not out.exists(), 'Preserve previous source'
    out.mkdir(parents=True)
    n = p['resolution']
    def hash2(x, y, seed):
        a = np.sin(x*127.1+y*311.7+seed*74.7)*43758.5453
        return a-np.floor(a)
    def noise(cells, seed):
        axis = np.arange(n, dtype=np.float32)*cells/n
        lo = np.floor(axis).astype(np.int32); f = axis-lo; f=f*f*(3-2*f)
        a,b=lo[:,None],lo[None,:]; u,v=f[:,None],f[None,:]
        return ((1-u)*(1-v)*hash2(a,b,seed)+u*(1-v)*hash2((a+1)%cells,b,seed)
                +(1-u)*v*hash2(a,(b+1)%cells,seed)+u*v*hash2((a+1)%cells,(b+1)%cells,seed)).astype(np.float32)
    macro = noise(4,1)*.55+noise(11,3)*.3+noise(29,9)*.15
    grain = noise(256,17)*.6+noise(512,23)*.4
    height = noise(64,6)*.65+grain*.35
    cover = np.clip((macro-.28)*2.6,0,1)
    soil=np.array(p['soil_srgb'],np.float32); litter=np.array(p['litter_srgb'],np.float32)
    rgb=soil[None,None,:]*(1-cover[:,:,None])+litter[None,None,:]*cover[:,:,None]
    rgb *= (.65+grain*.7)[:,:,None]
    # Scattered limestone grit and olive/pine litter, with deterministic wrap at tile edges.
    yy,xx=np.mgrid[-20:21,-20:21]
    for i in range(p['fragments']):
        x=int(hash2(i,0,29)*n); y=int(hash2(i,1,29)*n)
        angle=float(hash2(i,2,29))*math.tau
        u=xx*math.cos(angle)+yy*math.sin(angle);v=-xx*math.sin(angle)+yy*math.cos(angle)
        length=2+float(hash2(i,3,29))*14
        width=1+float(hash2(i,4,29))*3
        shape=(u/length)**2+(v/width)**2
        mask=shape<1
        rock=i%5==0
        value=np.array([.45,.43,.35] if rock else [.22,.22,.09],np.float32)
        value*=.65+float(hash2(i,5,29))*.75
        iy=(y+yy)%n;ix=(x+xx)%n
        shade=np.clip(1-shape,0,1)
        local=rgb[iy,ix]
        local[mask]=value*(.7+.3*shade[mask,None])
        rgb[iy,ix]=local
        local_h=height[iy,ix];local_h[mask]+=(.6 if rock else .22)*shade[mask];height[iy,ix]=local_h
    # DirectX tangent normal: the green direction matches Unreal's texture convention.
    dx=(np.roll(height,-1,1)-np.roll(height,1,1))*p['normal_strength']
    dy=(np.roll(height,-1,0)-np.roll(height,1,0))*p['normal_strength']
    normal=np.stack((-dx,dy,np.ones_like(dx)),axis=-1)
    normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
    images={}
    for name,data in [('T_GroundLitter_Base',rgb),('T_GroundLitter_Normal',normal*.5+.5)]:
        rgba=np.ones((n,n,4),np.float32);rgba[:,:,:3]=np.clip(data,0,1)
        image=bpy.data.images.new(name,width=n,height=n,alpha=True,float_buffer=False)
        image.colorspace_settings.name='Non-Color'
        image.pixels.foreach_set(rgba.ravel());image.update()
        image.filepath_raw=str(out/(name+'.png'));image.file_format='PNG';image.save()
        images[name]=image
    bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True)
    bpy.ops.mesh.primitive_plane_add(size=p['tile_metres'])
    obj=bpy.context.object;obj.name='GroundLitter_8m_Preview'
    mat=bpy.data.materials.new('GroundLitter_PBR');mat.use_nodes=True
    obj.data.materials.append(mat)
    nodes=mat.node_tree.nodes;links=mat.node_tree.links;bsdf=nodes.get('Principled BSDF')
    for name in ('T_GroundLitter_Base','T_GroundLitter_Normal'):
        tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(out/(name+'.png')))
        if name.endswith('Base'):
            tex.image.colorspace_settings.name='sRGB';links.new(tex.outputs['Color'],bsdf.inputs['Base Color'])
        else:
            tex.image.colorspace_settings.name='Non-Color';nm=nodes.new('ShaderNodeNormalMap')
            links.new(tex.outputs['Color'],nm.inputs['Color']);links.new(nm.outputs['Normal'],bsdf.inputs['Normal'])
        tex.image.pack()
    bsdf.inputs['Roughness'].default_value=.93
    bpy.context.scene.unit_settings.system='METRIC'
    blend=out/'GroundLitter.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    report={'result':'BLENDER_GROUND_SAVED','parameters':p,'files':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(out.iterdir()) if f.is_file()},
            'normal_convention':'DirectX; invert G for Blender preview if required', 'source':'Original deterministic soil, plant litter and limestone grit; no downloaded assets'}
    (out/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    return report
