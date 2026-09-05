"""Source-bound foliage placement; all scene authoring goes through Blender MCP."""
from pathlib import Path
import hashlib, importlib.util, json, math
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from collections import Counter, defaultdict

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
G=Path('C:/Users/User/Desktop/seaplane-vr-game')
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def write(path,value):
    path=Path(path);assert not path.exists(),str(path);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value,indent=2)+'\n')
def cfg():return json.loads((HERE/'placement-config.json').read_text())
def nav(c):return (HERE/c['navigation_bundle']).resolve()
def arrays(mesh):
    mesh.calc_loop_triangles();v=np.empty(len(mesh.vertices)*3,np.float32);mesh.vertices.foreach_get('co',v)
    f=np.empty(len(mesh.loop_triangles)*3,np.int32);mesh.loop_triangles.foreach_get('vertices',f)
    return v.reshape(-1,3),f.reshape(-1,3)
def snapshot():
    rows={}
    for obj in bpy.data.objects:
        row={'type':obj.type,'matrix_world':[list(x) for x in obj.matrix_world],'parent':obj.parent.name if obj.parent else None}
        if obj.type=='MESH':
            v,f=arrays(obj.data);row.update(vertices=len(v),triangles=len(f),vertices_sha256=hashlib.sha256(v.tobytes()).hexdigest(),triangles_sha256=hashlib.sha256(f.tobytes()).hexdigest(),materials=[m.name for m in obj.data.materials])
        rows[obj.name]=row
    return rows
def inspect():
    c=cfg();source=nav(c)/'Island_Navigable_Runtime.blend';assert sha(source)==c['navigation_blend_sha256'];assert sha(nav(c)/'runtime-profile.json')==c['navigation_profile_sha256']
    previous={'path':bpy.data.filepath,'dirty':bpy.data.is_dirty};assert not bpy.data.is_dirty,'Preserve current source before changing scenes'
    bpy.ops.wm.open_mainfile(filepath=str(source));rows=snapshot();write(HERE/'navigation-before.json',rows)
    result={'previous':previous,'source':str(source),'source_sha256':sha(source),'objects':len(rows),'scale_length':bpy.context.scene.unit_settings.scale_length,'eligible_sectors':{n:rows[n] for n in c['eligible_sectors']}}
    write(HERE/'inspection.json',result);return {'source_sha256':sha(source),'objects':len(rows),'eligible_sectors':[{k:v for k,v in row.items() if k in ('vertices','triangles')} for row in result['eligible_sectors'].values()]}

def import_prototypes():
    c=cfg();source=nav(c)/'Island_Navigable_Runtime.blend';assert Path(bpy.data.filepath).resolve()==source
    assert snapshot()==json.loads((HERE/'navigation-before.json').read_text()),'Navigation source changed'
    fbx=Path(c['foliage_bundle'])/'foliage_meshes/Foliage_Sources.fbx';assert sha(fbx)==c['foliage_fbx_sha256']
    before=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=str(fbx),global_scale=1,use_custom_normals=True)
    imported=[o for o in bpy.data.objects if o not in before];wanted={f'SM_Veg_{family}_{i:02d}' for family,count in c['families'].items() for i in range(count)}
    assert wanted.issubset({o.name for o in imported}),'Missing retained source prototypes'
    module_path=G/'scripts/game/foliage_material_slots.py';spec=importlib.util.spec_from_file_location('retained_foliage_slots',module_path);S=importlib.util.module_from_spec(spec);spec.loader.exec_module(S)
    rows=[];folder=HERE/'prototypes';folder.mkdir(exist_ok=False)
    for obj in imported:
        if obj.name not in wanted:
            bpy.data.objects.remove(obj,do_unlink=True);continue
        name=obj.name;v,f=arrays(obj.data);matrix=np.array(obj.matrix_world,dtype=np.float64);world=v@matrix[:3,:3].T+matrix[:3,3]
        assert np.isfinite(world).all() and .1<float(world[:,2].max())<20,'Physical prototype scale'
        original_matrix=[list(r) for r in obj.matrix_world]
        obj.data.transform(obj.matrix_world);obj.parent=None;obj.matrix_world=Matrix.Identity(4);obj.hide_render=True;obj.hide_set(True)
        v,f=arrays(obj.data);record=folder/(name+'.npz');np.savez_compressed(record,verts=v,faces=f)
        used=sorted(set(p.material_index for p in obj.data.polygons));source_slots=[obj.data.materials[i].name for i in used]
        assert set(source_slots)==set(S.expected_source_slots(name)),('Source material identities',name,source_slots)
        package=G/'unreal/SeaplaneVR/Content/Generated/Island/Foliage'/(name+'.uasset');assert package.exists()
        row={'id':name,'unreal_mesh':'/Game/Generated/Island/Foliage/'+name+'.'+name,'uasset_file':str(package),'uasset_sha256':sha(package),
            'original_fbx_import_matrix':original_matrix,'source_normalized_matrix':[list(r) for r in obj.matrix_world],
            'bounds_local_m':[v.min(0).tolist(),v.max(0).tolist()],'vertices':len(v),'triangles':len(f),
            'source_slots':source_slots,'material_mapping':{s:S.SOURCE_TO_TARGET[s] for s in source_slots},'array_file':'prototypes/'+record.name,'array_sha256':sha(record)}
        rows.append(row)
    assert {r['id'] for r in rows}==wanted
    after=snapshot();before=json.loads((HERE/'navigation-before.json').read_text());assert all(after[n]==r for n,r in before.items()),'Changed navigation while importing prototypes'
    result={'schema':1,'source_fbx_sha256':sha(fbx),'slot_resolver_sha256':sha(module_path),'slot_audit_sha256':sha(G/'scripts/game/foliage_source_slots.json'),
        'prototypes':sorted(rows,key=lambda r:r['id']),'source_axis':'X forward,Y left,Z up; metres; no prototype scaling','source_navigation_objects_preserved':len(before)}
    write(HERE/'prototype-inventory.json',result);bpy.context.scene['foliage_profile_id']=c['profile_id'];bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'Navigation_Foliage_Work.blend'))
    return {'prototypes':len(rows),'triangles_unique':sum(r['triangles'] for r in rows),'bounds':{r['id']:r['bounds_local_m'] for r in rows if r['id'].endswith('_00')}}

def uniforms(seed,index):
    return np.frombuffer(hashlib.sha256((seed+':'+str(index)).encode()).digest(),dtype='<u4').astype(np.float64)/4294967296

def field(x,y,size,seed):
    x/=size;y/=size;ix=math.floor(x);iy=math.floor(y);u=x-ix;v=y-iy;u=u*u*(3-2*u);v=v*v*(3-2*v)
    a=float(uniforms(seed,f'{ix},{iy}')[0]);b=float(uniforms(seed,f'{ix+1},{iy}')[0]);d=float(uniforms(seed,f'{ix},{iy+1}')[0]);e=float(uniforms(seed,f'{ix+1},{iy+1}')[0])
    return (a*(1-u)+b*u)*(1-v)+(d*(1-u)+e*u)*v

def prepare_surfaces():
    c=cfg();folder=nav(c);profile=json.loads((folder/'runtime-profile.json').read_text());readback=json.loads((folder/'saved-readback.json').read_text())
    names=sorted(r['mesh_name'] for r in profile['assets'] if r['role']=='render' and len(r['lods'])==4);assert len(names)==23
    vertices=[];faces=[];mapping=[];triangles=[];weights=[];candidates=[];masks=[];bindings={};surface_data={}
    for sector_id,name in enumerate(names):
        path=folder/'persisted'/(name+'.npz');assert sha(path)==readback['records'][name]['npz_sha256'];bindings[name]={'file':str(path),'sha256':sha(path)}
        d=np.load(path);v=d['verts'].astype(np.float64);f=d['faces'];m=d['masks'];surface_data[name]=(v,f,m)
        offset=sum(len(a) for a in vertices);vertices.append(v);faces.append(f+offset);mapping.extend((sector_id,i) for i in range(len(f)))
        if name not in c['eligible_sectors']:continue
        t=v[f];n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);length=np.linalg.norm(n,axis=1);nz=n[:,2]/np.maximum(length,1e-12)
        ok=(nz>=math.cos(math.radians(c['max_ground_slope_deg'])))&(t[:,:,2].min(1)>=c['min_ground_z_m'])
        for i in np.flatnonzero(ok):
            candidates.append((sector_id,int(i)));triangles.append(t[i]);weights.append(float(n[i,2]/2))
    whole_v=np.concatenate(vertices);whole_f=np.concatenate(faces)
    tree=BVHTree.FromPolygons(whole_v.tolist(),whole_f.tolist(),all_triangles=True)
    data={'tree':tree,'mapping':mapping,'names':names,'surface_data':surface_data,'candidate_meta':candidates,'candidate_triangles':np.array(triangles),
        'cdf':np.cumsum(weights),'bindings':bindings,'profile':profile,'all_terrain_triangles':len(whole_f),'config_sha256':sha(HERE/'placement-config.json')}
    bpy.app.driver_namespace['navigation_foliage_surface_cache']=data
    return data

def barycentric_xy(t,x,y):
    a=t[0,:2];u=t[1,:2]-a;v=t[2,:2]-a;p=np.array([x,y])-a;det=u[0]*v[1]-u[1]*v[0]
    b=(p[0]*v[1]-p[1]*v[0])/det;d=(u[0]*p[1]-u[1]*p[0])/det
    return np.array([1-b-d,b,d])

def ground(cache,x,y,c):
    location,normal,index,_=cache['tree'].ray_cast(Vector((float(x),float(y),160)),Vector((0,0,-1)),240)
    if index is None:return None
    sector_id,face_id=cache['mapping'][index];name=cache['names'][sector_id]
    if name not in c['eligible_sectors']:return None
    v,f,m=cache['surface_data'][name];t=v[f[face_id]];n=np.cross(t[1]-t[0],t[2]-t[0]);n/=np.linalg.norm(n)
    if n[2]<math.cos(math.radians(c['max_ground_slope_deg'])):return None
    bary=barycentric_xy(t,x,y)
    if bary.min()<-.0001 or bary.max()>1.0001:return None
    z=float(bary@t[:,2]);green=float(bary@m[f[face_id],1])
    if z<c['min_ground_z_m'] or green<c['minimum_moss_mask']:return None
    return {'sector_id':sector_id,'face_id':face_id,'barycentric':bary.tolist(),'normal':n.tolist(),'height_m':z,'moss':green}

def exclusions(cache,c):
    p=cache['profile'];lane=p['lane'];start=np.array(lane['start_source_m']);end=np.array(lane['end_source_m'])
    boxes=[{'id':'takeoff_lane_900x30','bounds_xy_m':[[-15,float(end[1])],[15,float(start[1])]]}]
    for r in p['assets']:
        if r['role']!='render' or len(r['lods'])!=1:continue
        lo,hi=np.array(r['bounds_local_source_m'])+np.array(r['placement_source_m']);pad=c['dock_padding_m']
        boxes.append({'id':r['mesh_name'],'bounds_xy_m':[(lo[:2]-pad).tolist(),(hi[:2]+pad).tolist()]})
    pivot=np.array(p['gangway']['pivot_source_m']);radius=0.;ylo=1e9;yhi=-1e9
    for r in p['assets']:
        if r['mesh_name'] not in p['gangway']['render_meshes']:continue
        lo,hi=np.array(r['bounds_local_source_m']);radius=max(radius,math.hypot(max(abs(lo[0]),abs(hi[0])),max(abs(lo[2]),abs(hi[2]))));ylo=min(ylo,lo[1]);yhi=max(yhi,hi[1])
    # A full disk projection conservatively encloses the complete hinge rotation.
    pad=c['dock_padding_m'];boxes.append({'id':'continuous_gangway_sweep','bounds_xy_m':[[float(pivot[0]-radius-pad),float(pivot[1]+ylo-pad)],[float(pivot[0]+radius+pad),float(pivot[1]+yhi+pad)]]})
    boarding=HERE.parent/'2026-09-05-aircraft-boarding-source/candidate-v2/runtime-profile.json';b=json.loads(boarding.read_text())
    assert sha(boarding)=='eaa86b9dbcd8765bc68b90d6f83e28e8c328b37dccd105110098c444b1c41d46'
    centre=np.array(b['aircraft_pose']['source_root_world_m']);pad=c['aircraft_padding_m']
    # Root source extents [-4.15,+4.10]X,[-5.25,+5.25]Y, rotated-90deg at berth.
    boxes.append({'id':'full_aircraft_berth_and_10m_forward','bounds_xy_m':[[float(centre[0]-5.25-pad),float(centre[1]-4.10-10-pad)],[float(centre[0]+5.25+pad),float(centre[1]+4.15+pad)]]})
    return {'boxes':boxes,'shore_route_xy_m':p['shore_route']['waypoints_source_m'],'route_radius_m':c['route_clearance_radius_m'],
        'projection':'Full rotated prototype AABB versus reserved XY columns: conservative at every height','boarding_profile_sha256':sha(boarding)}

def distance_to_route(xy,points):
    best=1e30;q=np.array(xy)
    for a,b in zip(points,points[1:]):
        a=np.array(a);b=np.array(b);v=b-a;t=np.clip((q-a)@v/(v@v),0,1);best=min(best,float(np.linalg.norm(q-(a+t*v))))
    return best

def bound_for(position,yaw,prototype):
    lo,hi=np.array(prototype['bounds_local_m']);co=math.cos(yaw);si=math.sin(yaw);corners=np.array([[x,y,z] for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])])
    rotation=np.array([[co,-si,0],[si,co,0],[0,0,1]]);corners=corners@rotation.T+position
    return corners.min(0),corners.max(0)

def clear(position,yaw,prototype,zones):
    lo,hi=bound_for(position,yaw,prototype);separation=1e30
    for row in zones['boxes']:
        a,b=np.array(row['bounds_xy_m']);delta=np.maximum(np.maximum(a-hi[:2],lo[:2]-b),0)
        if not delta.any():return None
        separation=min(separation,float(np.linalg.norm(delta)))
    local=np.array(prototype['bounds_local_m']);radius=max(math.hypot(x,y) for x in local[:,0] for y in local[:,1])
    route=distance_to_route(position[:2],zones['shore_route_xy_m'])-radius-zones['route_radius_m']
    if route<=0:return None
    return {'minimum_reserved_box_separation_m':separation,'route_clearance_lower_bound_m':route}

def generate():
    c=cfg();assert bpy.context.scene.get('foliage_profile_id')==c['profile_id'];assert not (HERE/'planned-placements.json').exists()
    cache=prepare_surfaces();zones=exclusions(cache,c);inventory=json.loads((HERE/'prototype-inventory.json').read_text())
    prototypes={r['id']:r for r in inventory['prototypes']};families={family:sorted(n for n in prototypes if n.startswith('SM_Veg_'+family+'_')) for family in c['families']}
    density=c['candidate_density_per_m2'];count=math.ceil(cache['cdf'][-1]*density);rows=[];rejected=Counter();grid=defaultdict(list);spacing=c['minimum_tree_spacing_m'];foot=c['root_footprint_radius_m']
    for index in range(count):
        u=uniforms(c['seed'],index);choice=int(np.searchsorted(cache['cdf'],u[0]*cache['cdf'][-1]));t=cache['candidate_triangles'][choice]
        root=math.sqrt(u[1]);bary=np.array([1-root,root*(1-u[2]),root*u[2]]);point=bary@t;x,y=point[:2]
        patch=field(x,y,64,c['seed']+'patch');large=field(x,y,190,c['seed']+'clearings');probability=.16+.64*patch
        if large<.26:probability*=.35
        if u[3]>probability:rejected['cluster_density']+=1;continue
        hit=ground(cache,x,y,c)
        if hit is None:rejected['height_slope_material_or_occluded']+=1;continue
        cell=(math.floor(x/spacing),math.floor(y/spacing))
        if any((x-r[0])**2+(y-r[1])**2<spacing**2 for ix in range(cell[0]-1,cell[0]+2) for iy in range(cell[1]-1,cell[1]+2) for r in grid[(ix,iy)]):
            rejected['minimum_tree_spacing']+=1;continue
        family='broadleaf_a' if u[4]<.43 else 'broadleaf_b' if u[4]<.79 else 'broadleaf_rim' if u[4]<.93 else 'small_tree'
        names=families[family];name=names[min(len(names)-1,int(u[5]*len(names)))];prototype=prototypes[name];yaw=float(u[6]*2*math.pi)
        heights=[];supported=True
        for dx,dy in ((foot,0),(-foot,0),(0,foot),(0,-foot)):
            check=ground(cache,x+dx,y+dy,c)
            if check is None:supported=False;break
            heights.append(check['height_m'])
        if not supported or max(heights+[hit['height_m']])-min(heights+[hit['height_m']])>c['maximum_root_height_span_m']:
            rejected['root_footprint']+=1;continue
        offset=-max(0,prototype['bounds_local_m'][0][2])-c['ground_embed_m'];position=[float(x),float(y),hit['height_m']+offset]
        clearance=clear(position,yaw,prototype,zones)
        if clearance is None:rejected['reserved_gameplay_volume']+=1;continue
        q=[0.,0.,math.sin(yaw/2),math.cos(yaw/2)]
        if q[3]<0:q=[-v for v in q]
        row={'id':f'navveg-canopy-{index:06d}','batch_id':'navveg:'+name,'prototype_id':name,'position_source_m':position,'quaternion_source_xyzw':q,
            'scale':[1.,1.,1.],'terrain':{'sector':cache['names'][hit['sector_id']],'triangle_index':hit['face_id'],'barycentric':hit['barycentric'],
                'surface_height_m':hit['height_m'],'normal_source':hit['normal'],'slope_deg':math.degrees(math.acos(hit['normal'][2])),'moss_mask':hit['moss'],
                'root_offset_m':offset,'footprint_heights_m':heights,'footprint_radius_m':foot},'clearance':clearance}
        rows.append(row);grid[cell].append((float(x),float(y)))
        if len(rows)>=c['max_canopy_instances']:break
    assert len(rows)>8000,'Insufficient reviewable canopy coverage'
    # Non-vacuous geometric exclusion controls: exact route and berth positions fail.
    prototype=prototypes[rows[0]['prototype_id']]
    assert clear([79.65,180,30],0,prototype,zones) is None
    assert clear([86.65,155.7,30],0,prototype,zones) is None
    assert clear([0,-300,30],0,prototype,zones) is None
    result={'schema':1,'profile_id':c['profile_id'],'config_sha256':sha(HERE/'placement-config.json'),'builder_sha256':sha(__file__),
        'prototype_inventory_sha256':sha(HERE/'prototype-inventory.json'),'source_navigation_profile_sha256':c['navigation_profile_sha256'],
        'terrain_sources':cache['bindings'],'eligible_projected_area_m2':float(cache['cdf'][-1]),'terrain_triangles_raycast':cache['all_terrain_triangles'],
        'attempted_candidates':index+1,'rejection_counts':dict(rejected),'count':len(rows),'family_counts':dict(Counter(r['prototype_id'].rsplit('_',1)[0] for r in rows)),
        'placement_method':'SHA256-indexed area-weighted barycentric candidates; smooth deterministic clustered thinning; variable source prototypes; hard3.4m trunk exclusion; scale1',
        'exclusions':zones,'negative_controls_rejected':['route_occupied','berth_occupied','lane_occupied'],'instances':rows,'acceptance_eligible':False}
    write(HERE/'planned-placements.json',result)
    return {k:result[k] for k in ('eligible_projected_area_m2','attempted_candidates','rejection_counts','count','family_counts','negative_controls_rejected')}
