"""Connected shoulder-to-buttress deformation, bounded away from all sector seams."""
from pathlib import Path
import hashlib, json, runpy
import numpy as np
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT=ROOT/'artifacts/islands/island_02/rim-v022'
P=json.loads((OUT/'config.json').read_text())

def modify(mesh, name):
    assert name in P['targets']
    helper=ROOT/P['topology_helper']
    assert hashlib.sha256(helper.read_bytes()).hexdigest()==P['topology_helper_sha256']
    G=runpy.run_path(str(helper)); scope=G['modify'].__globals__
    scope['P'].update(P['topology'])
    smooth=G['smooth']; Q=P['sections'][name]; scope_data={}
    fragment_helper=ROOT/'artifacts/islands/island_02/rim-v007/geometry.py'
    assert hashlib.sha256(fragment_helper.read_bytes()).hexdigest()=='5b0cf6f1810243edf24af2e638166a8506003866e81bd30cf2320abb24d98fb8'
    fragment=runpy.run_path(str(fragment_helper))['relief']
    def form(coords,c,r,grid,sample):
        result=np.zeros_like(coords);scope_data.update(c=c.copy(),r=r.copy())
        ci=np.clip(np.floor(c).astype(int),0,143); u=c-ci
        ground=(r>=132)&(r<=135)
        strength=np.interp(c,Q['scarp_controls'],Q['scarp_strength'])
        pieces=fragment(sample[:,0],sample[:,1])
        # Unequal inclined beds with a short broken scarp and broad cap, rather
        # than elevation quantisation around the entire island.
        for band in range(3):
            q=np.clip(r-132-band,0,1)
            mask=ground&(r>=132+band)&(r<=133+band)
            low=(1-u)*grid[ci,132+band,2]+u*grid[ci+1,132+band,2]
            high=(1-u)*grid[ci,133+band,2]+u*grid[ci+1,133+band,2]
            centre=np.interp(c,Q['scarp_controls'],Q['scarp_centres'][band])
            centre+=np.clip(pieces,-.7,.7)*.08
            step=np.clip((q-centre)/.16+.5,0,1)
            level=(1-strength)*q+strength*step
            result[mask,2]=(low+(high-low)*level-sample[:,2])[mask]
        # Broad, unequal vertical masses vary in plan, with restrained finite
        # bedding on their faces. Never alter the wet coast, seabed or inner wall.
        projection=np.interp(c,Q['columns'],Q['projection_m'])
        lean=np.interp(coords[:,2],[0,12,25,45,65,90],[0,.3,.85,1,1.1,1.1])
        outer=smooth(133.7,135,r)*(1-smooth(184,198,r))
        radial=coords[:,:2]-np.array([0.,-161.16])
        radial/=np.maximum(np.linalg.norm(radial,axis=1)[:,None],1e-8)
        # A modest dip offsets beds independently within each buttress.
        dipped_z=coords[:,2]+.035*(c-72)+.18*np.interp(c,Q['columns'],Q['projection_m'])
        beds=np.interp(dipped_z,Q['bed_height_m'],Q['bed_projection_m'])
        joints=np.zeros_like(c)
        for centre,width,depth in Q['joints']:
            drift=.45*np.interp(coords[:,2],[0,20,35,50,80],[0,-1,.5,1,-.5])
            joints-=depth*np.maximum(0,1-np.abs(c-centre-drift)/width)
        result[:,:2]=radial*((projection*lean+beds+joints)*outer)[:,None]
        # Small chips cross the sloping contact; deterministic and bounded.
        broken=np.interp(c,[0,14,23,32,39,47,58,66,74,86,97,104,118,129,144],
                         [0,.05,-.07,.09,-.03,.06,-.08,.04,.08,-.05,.02,-.09,.06,-.04,0])
        result[:,2]+=broken*smooth(132.3,132.8,r)*(1-smooth(134.7,135,r))*ground
        result[:,2]+=pieces*.6*smooth(132.15,132.6,r)*(1-smooth(134.85,135,r))*ground
        return result
    scope['shoulder_adjustment']=form
    record=G['modify'](mesh,P['subdivision_cuts'])
    assert record['closed'] and record['normals_pass']
    faces=G['array'](mesh.loops,'vertex_index',1,np.int32).reshape(-1,3)
    normals=G['array'](mesh.polygons,'normal',3,np.float32)
    materials=G['array'](mesh.polygons,'material_index',1,np.int32)
    c=scope_data['c'][faces];r=scope_data['r'][faces]
    exposed=(c.min(1)>8)&(c.max(1)<136)&(r.min(1)>132.05)&(r.max(1)<134.95)&(normals[:,2]<.72)&(materials==2)
    materials[exposed]=0
    mesh.polygons.foreach_set('material_index',materials)
    record['new_exposed_rock_triangles']=int(exposed.sum())
    record['material_edit_scope']='Steep newly exposed faces strictly within the bounded shoulder interior; retained four material slots'
    return dict(name=name,**record)
