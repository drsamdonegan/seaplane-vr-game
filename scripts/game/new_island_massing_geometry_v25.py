"""Restore offshore depth compressed by V8 while preserving the compact lagoon and dry island."""
from pathlib import Path
import importlib.util
import json
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('coast_source_loader',ROOT/'scripts/game/new_island_massing_geometry_v9.py')
G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)
COAST=None
RECORDS=[]

def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)

def initialize(p):
    global COAST
    G.initialize(p);q=p['coast_revision'];centre=np.array(q['centre_xy_m']);count=q['angular_bins']
    radius=np.zeros(count);population=np.zeros(count,dtype=int)
    for v,_,_ in G.CACHE.values():
        xy=v[:,:2]-centre;r=np.linalg.norm(xy,axis=1)
        valid=(v[:,2]>=q['coast_height_band_m'][0])&(v[:,2]<=q['coast_height_band_m'][1])&(r>=q['minimum_outer_radius_m'])
        a=np.mod(np.arctan2(xy[valid,1],xy[valid,0]),2*np.pi)
        bins=np.floor(a*count/(2*np.pi)).astype(int)%count
        np.maximum.at(radius,bins,r[valid]);np.add.at(population,bins,1)
    valid=population>0;angles=(np.arange(count)+.5)*2*np.pi/count
    assert valid.sum()>=q['minimum_populated_bins'],'Outer-coast sampling is incomplete'
    COAST=np.interp(angles,angles[valid],radius[valid],period=2*np.pi)
    for _ in range(q['contour_filter_iterations']):COAST=.25*np.roll(COAST,-1)+.5*COAST+.25*np.roll(COAST,1)
    assert COAST.min()>=q['minimum_outer_radius_m']
    out=ROOT/p['source_directory']
    if out.exists():
        (out/'coast-contour.json').write_text(json.dumps(dict(angles_rad=angles.tolist(),radius_m=COAST.tolist(),
            populated_bins=int(valid.sum()),population=population.tolist(),method='Outermost measured near-waterline source vertices; circular interpolation/filter across the arch opening.'),indent=2)+'\n')

def reshape(p,name):
    source,faces,roles=G.CACHE[name];v=source.copy();q=p['coast_revision']
    xy=v[:,:2]-np.array(q['centre_xy_m']);r=np.linalg.norm(xy,axis=1);a=np.mod(np.arctan2(xy[:,1],xy[:,0]),2*np.pi)
    angles=(np.arange(len(COAST))+.5)*2*np.pi/len(COAST)
    outer=np.interp(a,angles,COAST,period=2*np.pi)
    weight=smooth(outer-q['inland_blend_m'][0],outer-q['inland_blend_m'][1],r)
    depth=q['retained_depth_m'];compressed=q['previous_depth_compression'];deep=v[:,2]<-depth
    restored=-depth+(v[:,2]+depth)/compressed
    v[deep,2]+=weight[deep]*(restored[deep]-v[deep,2])
    assert np.array_equal(v[~deep],source[~deep]) and np.array_equal(v[:,:2],source[:,:2])
    assert np.array_equal(v[r<=q['protected_inner_radius_m']],source[r<=q['protected_inner_radius_m']])
    assert np.all(v[:,2]<=source[:,2]+1e-10),'Only deepening is allowed'
    moved=np.any(v!=source,axis=1)
    RECORDS.append(dict(mesh=name,vertices=len(v),changed_vertices=int(moved.sum()),maximum_deepening_m=float(np.max(source[:,2]-v[:,2])),
        minimum_z_before_m=float(source[:,2].min()),minimum_z_after_m=float(v[:,2].min()),
        minimum_changed_radius_m=float(r[moved].min()) if moved.any() else None,
        dry_and_shallow_vertices_exact=True,xy_exact=True,protected_inner_vertices_exact=True))
    out=ROOT/p['source_directory']
    if out.exists():(out/'coast-revision.json').write_text(json.dumps(dict(result='COAST_DEPTH_SOURCE_SCOPE_PASS',records=RECORDS),indent=2)+'\n')
    return v.tolist(),faces,roles

def sector(p,index):return reshape(p,f'SM_Island02_Sector_{index:02d}')
def floor(p):return reshape(p,'SM_Island02_LagoonFloor')
def extra(p):return [(name,reshape(p,name)) for name in p['extra_meshes']]
