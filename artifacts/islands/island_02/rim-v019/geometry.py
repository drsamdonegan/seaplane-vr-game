"""Connected piecewise-planar caps; no smooth three-scarp or grain field."""
from pathlib import Path
import hashlib,json,runpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT=ROOT/'artifacts/islands/island_02/rim-v019'
P=json.loads((OUT/'config.json').read_text())

def modify(mesh):
    helper=ROOT/P['topology_helper'];assert hashlib.sha256(helper.read_bytes()).hexdigest()==P['topology_helper_sha256']
    G=runpy.run_path(str(helper));scope=G['modify'].__globals__;A=G['array']
    verts=A(mesh.vertices,'co',3,np.float32);faces=A(mesh.loops,'vertex_index',1,np.int32).reshape(-1,3)
    tree=BVHTree.FromPolygons([Vector(x) for x in verts],faces.tolist(),all_triangles=True)
    caps=[]
    for q in P['caps']:
        x,y=q['centre'];hit=tree.ray_cast(Vector((x,y,100)),Vector((0,0,-1)),200);assert hit[0] is not None
        polygon=np.asarray(q['outline'],float)+np.array(q['centre'])
        edges=np.roll(polygon,-1,axis=0)-polygon
        assert all(np.cross(edges[i],edges[(i+1)%len(edges)])>0 for i in range(len(edges)))
        caps.append(dict(q,base_height_m=hit[0].z,top_height_m=hit[0].z+q['raise_m']))
    grain_path=ROOT/P['grain_source'];assert hashlib.sha256(grain_path.read_bytes()).hexdigest()==P['grain_source_sha256']
    grain=np.load(grain_path);grain_values=grain['fine_radius_m'];grain_width=float(np.ptp(grain['u_m']));grain_height=float(np.ptp(grain['z_m']))
    def micro(x,y):
        # Mirror the retained CC0-derived height field. This is restrained surface relief,
        # not the cap massing or the long joint layout.
        xx=np.mod(x/grain_width,2);yy=np.mod(y/grain_height,2);xx=np.where(xx>1,2-xx,xx);yy=np.where(yy>1,2-yy,yy)
        xx=np.clip(xx*(grain_values.shape[1]-1),0,grain_values.shape[1]-1.000001);yy=np.clip(yy*(grain_values.shape[0]-1),0,grain_values.shape[0]-1.000001)
        ix=xx.astype(int);iy=yy.astype(int);xx-=ix;yy-=iy
        return (grain_values[iy,ix]*(1-xx)*(1-yy)+grain_values[iy,ix+1]*xx*(1-yy)+grain_values[iy+1,ix]*(1-xx)*yy+grain_values[iy+1,ix+1]*xx*yy)*P['grain_gain']
    plate_path=ROOT/P['plate_detail_source'];assert hashlib.sha256(plate_path.read_bytes()).hexdigest()==P['plate_detail_source_sha256']
    plate=runpy.run_path(str(plate_path))['relief']
    diagnostics={}
    def form(coords,c,r,grid,sample):
        xy=sample[:,:2]
        field=np.full(len(coords),-1e5);winner=np.full(len(coords),-1,int)
        top_fragments=plate(xy[:,0],xy[:,1])*P['plate_detail_gain']
        for i,q in enumerate(caps):
            polygon=np.asarray(q['outline'],float)+np.asarray(q['centre']);edges=np.roll(polygon,-1,axis=0)-polygon
            offset=xy[:,None,:]-polygon[None,:,:]
            inside_distance=(edges[None,:,0]*offset[:,:,1]-edges[None,:,1]*offset[:,:,0])/np.linalg.norm(edges,axis=1)[None,:]
            along=np.sum(offset*edges[None,:,:],axis=2)/np.sum(edges**2,axis=1)[None,:]
            for edge in range(len(edges)):
                fractions=[0,.14,.3,.49,.66,.83,1]
                values=np.roll(np.array([0,.45,-.75,.25,-.35,.7,0]),(i+edge)%4);values[0]=values[-1]=0
                inside_distance[:,edge]+=np.interp(along[:,edge],fractions,values,left=0,right=0)*P['edge_chips_m']
            top=q['top_height_m']+(xy[:,0]-q['centre'][0])*P['cap_slope'][0]+(xy[:,1]-q['centre'][1])*P['cap_slope'][1]
            local=xy-np.asarray(q['centre'])
            top+=top_fragments
            raw_depth=-np.minimum(0,inside_distance.min(axis=1))*q['side_slope']
            # Finite side beds remain monotone through depth; they do not quantize
            # unrelated terrain heights into global contour terraces.
            shifted=raw_depth*(1+.055*np.sin(local[:,0]*.63+i)+.025*np.cos(local[:,1]*.81))
            bed_depth=np.interp(shifted,P['bed_depth_input_m'],P['bed_depth_output_m'])
            bed_depth=np.where(shifted>6,shifted,bed_depth)
            height=top-bed_depth+micro(xy[:,0]+i*1.7,xy[:,1]-i*2.3)
            mask=height>field;field[mask]=height[mask];winner[mask]=i
        region=((xy[:,0]>=5)&(xy[:,0]<=35)&(xy[:,1]>=-274)&(xy[:,1]<=-252)&(r>=132)&(r<=135))
        edge_weight=np.minimum.reduce([np.clip((xy[:,0]-5)/2,0,1),np.clip((35-xy[:,0])/2,0,1),np.clip((xy[:,1]+274)/2,0,1),np.clip((-252-xy[:,1])/2,0,1)])
        soil_weight=np.clip((r-132)/.15,0,1)*np.clip((135-r)/.2,0,1)
        soil=sample[:,2]-P['soil_cut_m']*soil_weight
        desired=np.maximum(soil,field)
        dz=(desired-sample[:,2])*edge_weight*region
        result=np.zeros_like(coords);result[:,2]=dz
        diagnostics.update(caps=caps,affected_samples=int(np.count_nonzero(np.abs(dz)>1e-8)),cap_winning_samples=int(np.count_nonzero(region&(field>soil))),minimum_height_change_m=float(dz.min()),maximum_height_change_m=float(dz.max()))
        return result
    scope['shoulder_adjustment']=form
    result=G['modify'](mesh,P['subdivision_cuts'])
    assert result['normals_pass'] and result['closed']
    result.update(diagnostics,form='Three unequal inclined polyhedral outcrops joined as one terrain surface; planar sides and caps sampled on the bounded ground topology',has_custom_normals=mesh.has_custom_normals)
    return result
