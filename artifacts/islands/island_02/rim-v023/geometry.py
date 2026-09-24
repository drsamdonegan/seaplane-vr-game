"""Unequal bounded outcrops connect the wooded shoulder to varied outer buttresses."""
from pathlib import Path
import hashlib,json,runpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT=ROOT/'artifacts/islands/island_02/rim-v023'
P=json.loads((OUT/'config.json').read_text())

def modify(mesh,name):
    helper=ROOT/P['topology_helper']
    assert hashlib.sha256(helper.read_bytes()).hexdigest()==P['topology_helper_sha256']
    G=runpy.run_path(str(helper));scope=G['modify'].__globals__;scope['P'].update(P['topology'])
    smooth=G['smooth'];A=G['array'];Q=P['sections'][name];scope_data={}
    verts=A(mesh.vertices,'co',3,np.float32);faces=A(mesh.loops,'vertex_index',1,np.int32).reshape(-1,3)
    grid=verts[:33640].reshape(145,232,3)
    tree=BVHTree.FromPolygons([Vector(x) for x in verts],faces.tolist(),all_triangles=True)
    fragment_path=ROOT/'artifacts/islands/island_02/rim-v007/geometry.py'
    assert hashlib.sha256(fragment_path.read_bytes()).hexdigest()=='5b0cf6f1810243edf24af2e638166a8506003866e81bd30cf2320abb24d98fb8'
    fragment=runpy.run_path(str(fragment_path))['relief']
    caps=[]
    for item in P['outcrops'][name]:
        col=item['column'];r=item['row'];ri=int(r);t=r-ri
        centre=grid[col,ri,:2]*(1-t)+grid[col,ri+1,:2]*t
        radial=centre-np.array([0,-161.16]);radial/=np.linalg.norm(radial)
        tangent=np.array([-radial[1],radial[0]])
        polygon=centre+np.asarray(item['outline'])@np.array([tangent,radial])
        edges=np.roll(polygon,-1,axis=0)-polygon
        if np.cross(edges[0],edges[1])<0:polygon=polygon[::-1]
        hit=tree.ray_cast(Vector((*centre,110)),Vector((0,0,-1)),120)
        assert hit[0] is not None
        caps.append(dict(item,centre=centre,polygon=polygon,radial=radial,tangent=tangent,top=hit[0].z+item['raise_m']))
    def form(coords,c,r,base_grid,sample):
        scope_data.update(c=c.copy(),r=r.copy())
        result=np.zeros_like(coords);xy=sample[:,:2];ground=(r>=132)&(r<=135)
        fragments=fragment(xy[:,0],xy[:,1]);cap_height=np.full(len(coords),-1e5)
        for item in caps:
            polygon=item['polygon'];edges=np.roll(polygon,-1,axis=0)-polygon
            offset=xy[:,None,:]-polygon[None,:,:]
            distance=(edges[None,:,0]*offset[:,:,1]-edges[None,:,1]*offset[:,:,0])/np.linalg.norm(edges,axis=1)[None,:]
            local=xy-item['centre'];along=local@item['tangent'];across=local@item['radial']
            raw=-np.minimum(0,distance.min(1))*item['side_slope']
            # Short finite beds follow each local outcrop; no continuous terraced ring.
            depth=np.interp(raw,[0,.28,.55,1.1,1.32,1.8,2.08,2.6,2.82,3.6,3.9,4.8,5.2,6],
                           [0,.23,.61,.95,1.40,1.63,2.18,2.40,2.98,3.36,4.02,4.50,5.32,6])
            depth=np.where(raw>6,raw,depth)
            height=item['top']+along*item['tangent_slope']+across*item['radial_slope']-depth+fragments*.32
            cap_height=np.maximum(cap_height,height)
        soil=sample[:,2]-.18+fragments*.24
        top=np.maximum(soil,cap_height)
        mask=smooth(132.1,132.45,r)*(1-smooth(134.85,135,r))*ground
        result[:,2]=(top-sample[:,2])*mask
        projection=np.interp(c,Q['columns'],Q['projection_m'])
        lean=np.interp(coords[:,2],[0,12,25,45,65,90],[0,.3,.85,1,1.1,1.1])
        outer=smooth(133.7,135,r)*(1-smooth(184,198,r))
        radial=coords[:,:2]-np.array([0.,-161.16]);radial/=np.maximum(np.linalg.norm(radial,axis=1)[:,None],1e-8)
        dipped_z=coords[:,2]+.035*(c-72)+.18*projection
        beds=np.interp(dipped_z,Q['bed_height_m'],Q['bed_projection_m']);joints=np.zeros_like(c)
        for centre,width,depth in Q['joints']:
            drift=.45*np.interp(coords[:,2],[0,20,35,50,80],[0,-1,.5,1,-.5])
            joints-=depth*np.maximum(0,1-np.abs(c-centre-drift)/width)
        result[:,:2]=radial*((projection*lean+beds+joints)*outer)[:,None]
        return result
    scope['shoulder_adjustment']=form
    record=G['modify'](mesh,P['subdivision_cuts'])
    assert record['closed'] and record['normals_pass']
    f=A(mesh.loops,'vertex_index',1,np.int32).reshape(-1,3)
    normals=A(mesh.polygons,'normal',3,np.float32);materials=A(mesh.polygons,'material_index',1,np.int32)
    c=scope_data['c'][f];r=scope_data['r'][f]
    exposed=(c.min(1)>8)&(c.max(1)<136)&(r.min(1)>132.05)&(r.max(1)<134.95)&(normals[:,2]<.72)&(materials==2)
    materials[exposed]=0;mesh.polygons.foreach_set('material_index',materials)
    record.update(new_exposed_rock_triangles=int(exposed.sum()),outcrop_centres=[dict(centre=x['centre'].tolist(),top=x['top']) for x in caps],
                  material_edit_scope='Steep newly exposed faces strictly within shoulder interior; retained four material slots')
    return dict(name=name,**record)
