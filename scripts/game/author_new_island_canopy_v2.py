"""Blender MCP: deterministic terrain-supported canopy with a saved placement manifest."""
from pathlib import Path
import hashlib
import json
import math
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[2]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def fraction(seed,*v):return int.from_bytes(hashlib.sha256((':'.join(map(str,(seed,*v)))).encode()).digest()[:8],'little')/2**64
def noise(seed,x,y,size):
    x/=size;y/=size;ix=math.floor(x);iy=math.floor(y);fx=x-ix;fy=y-iy
    fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy)
    return sum(fraction(seed,ix+a,iy+b)*(fx if a else 1-fx)*(fy if b else 1-fy) for a in (0,1) for b in (0,1))

def main():
    p=read(ROOT/'scripts/game/new_island_canopy_v2.json');d=p['distribution'];out=ROOT/p['source_directory']
    source=ROOT/p['tree_source'];terrain=read(ROOT/'scripts/game'/p['terrain_config'])
    terrain_file=ROOT/terrain['source_directory']/terrain['blend_name']
    assert not out.exists() and not bpy.data.is_dirty
    assert Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==p['tree_source_sha256']
    assert sha(terrain_file)==p['terrain_sha256']
    # Verify actual saved prototype all-LOD geometry bounds before selecting it.
    for row in p['prototypes']:
        points=[(v.co.x*100,-v.co.y*100,v.co.z*100) for lod in range(4)
                for v in bpy.data.objects[row['name']+('_LOD'+str(lod) if lod else '')].data.vertices]
        bound=[[fn(v[a] for v in points) for a in range(3)] for fn in (min,max)]
        assert max(abs(bound[i][a]-row['bounds_cm'][i][a]) for i in range(2) for a in range(3))<.02
    bpy.ops.wm.open_mainfile(filepath=str(terrain_file))
    terrain_objects=[o for o in bpy.data.objects if o.type=='MESH']
    expected=[f'SM_Island02_Sector_{i:02d}' for i in range(terrain['terrain']['sectors'])]+['SM_Island02_LagoonFloor']+terrain.get('extra_meshes',[])
    assert sorted(o.name for o in terrain_objects)==sorted(expected) and not bpy.data.is_dirty
    graph=bpy.context.evaluated_depsgraph_get();surfaces=[]
    for o in terrain_objects:
        b=o.bound_box
        surfaces.append((o.name,min(v[0] for v in b),max(v[0] for v in b),min(v[1] for v in b),max(v[1] for v in b),BVHTree.FromObject(o,graph)))
    def ground(x,y):
        found=[]
        for name,x0,x1,y0,y1,bvh in surfaces:
            if x0<=x<=x1 and y0<=-y<=y1:
                point,normal,face,distance=bvh.ray_cast(Vector((x,-y,300)),Vector((0,0,-1)),400)
                if point is not None:found.append((point.z,normal.z,name))
        return max(found) if found else None
    with bpy.data.libraries.load(str(source),link=False) as (available,loaded):
        loaded.objects=[r['name'] for r in p['prototypes']]
    templates={o.name:o for o in loaded.objects}
    plants=bpy.data.collections.new('Island02_WoodedRim');bpy.context.scene.collection.children.link(plants)
    rows=[];spatial={};byname={r['name']:r for r in p['prototypes']};rejected={}
    def reject(reason):rejected[reason]=rejected.get(reason,0)+1
    for i in range(d['candidates']):
        h=[fraction(d['seed'],i,k) for k in range(7)]
        x=(2*h[0]-1)*d['extent_m'];y=d['centre_y_m']+(2*h[1]-1)*d['extent_m'];g=ground(x,y)
        if not g or g[0]<d['minimum_height_m'] or g[1]<d['minimum_normal_z']:reject('unsupported_or_steep');continue
        cover=.65*noise(d['seed'],x,y,27)+.35*noise(d['seed']+1,x,y,11)
        if cover<d['opening_threshold']:reject('rock_opening');continue
        small=h[2]<.18 or g[1]<.72
        family='small_tree' if small else ('broadleaf_rim' if math.hypot(x,y-d['centre_y_m'])<d['rim_radius_m'] else ('broadleaf_a' if h[2]<.6 else 'broadleaf_b'))
        choices=[r for r in p['prototypes'] if family in r['name']];proto=choices[min(int(h[3]*len(choices)),len(choices)-1)]
        span=d['small_height_m'] if small else d['tree_height_m'];height=span[0]+(span[1]-span[0])*h[4]
        b=proto['bounds_cm'];sz=height/((b[1][2]-b[0][2])/100)
        sx=sz*(d['width_factor'][0]+(d['width_factor'][1]-d['width_factor'][0])*h[5]);sy=sx*(.9+.2*h[6])
        radius=max((b[1][0]-b[0][0])*sx,(b[1][1]-b[0][1])*sy)/200
        cell=(math.floor(x/20),math.floor(y/20))
        neighbours=[r for dx in range(-2,3) for dy in range(-2,3) for r in spatial.get((cell[0]+dx,cell[1]+dy),[])]
        if any(math.hypot(x-r['location_m'][0],y-r['location_m'][1])<d['spacing_factor']*(radius+r['radius_m']) for r in neighbours):reject('spacing');continue
        feet=[ground(x+dx,y+dy) for dx,dy in ((.3,0),(-.3,0),(0,.3),(0,-.3))]
        if any(v is None for v in feet) or max(v[0] for v in feet)-min(v[0] for v in feet)>d['maximum_root_relief_m']:reject('root_relief');continue
        yaw=2*math.pi*fraction(d['seed'],i,8);c,s=math.cos(yaw),math.sin(yaw);z=g[0]-d['root_sink_m']
        corners=[(x+c*xx*sx/100-s*yy*sy/100,y+s*xx*sx/100+c*yy*sy/100,z+zz*sz/100)
                 for xx in (b[0][0],b[1][0]) for yy in (b[0][1],b[1][1]) for zz in (b[0][2],b[1][2])]
        bounds=[[fn(v[a] for v in corners) for a in range(3)] for fn in (min,max)]
        if any(all(bounds[0][a]<=pr['high'][a] and bounds[1][a]>=pr['low'][a] for a in range(3)) for pr in p['protected_prisms_m']):reject('gameplay_envelope');continue
        row=dict(id=len(rows),prototype=proto['name'],location_m=[x,y,z],yaw_deg=math.degrees(yaw),scale=[sx,sy,sz],
                 ground_z_m=g[0],ground_mesh=g[2],root_relief_m=max(v[0] for v in feet)-min(v[0] for v in feet),radius_m=radius,bounds_m=bounds)
        rows.append(row);spatial.setdefault(cell,[]).append(row)
        o=bpy.data.objects.new('Island02_Tree_%04d'%row['id'],templates[proto['name']].data);plants.objects.link(o)
        o.location=(x,-y,z);o.rotation_euler[2]=-yaw;o.scale=(sx,sy,sz)
        o.color=(.095+.045*h[5],.18+.06*h[4],.04+.035*h[6],1)
        o['island02_placement_id']=row['id'];o['native_prototype']=proto['mesh']
        if len(rows)>=d['maximum_plants']:break
    assert len(rows)>=d['minimum_plants'],'Dense compact rim composition requires substantial coverage'
    out.mkdir(parents=True);write(out/'authoring-config.json',p)
    counts={name:sum(r['prototype']==name for r in rows) for name in byname};assert all(counts.values())
    report=dict(result='CANOPY_SOURCE_PASS',source=str(out/p['blend_name']),config_sha256=sha(out/'authoring-config.json'),
                terrain_sha256=p['terrain_sha256'],tree_source_sha256=p['tree_source_sha256'],author_sha256=sha(Path(__file__)),
                count=len(rows),counts=counts,rejected=rejected,placements=rows,
                scope='Saved terrain-supported composition; native placement, pixels, motion and performance still required')
    bpy.ops.wm.save_as_mainfile(filepath=str(out/p['blend_name']),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(out/p['blend_name']));assert not bpy.data.is_dirty
    for row in rows:
        o=bpy.data.objects['Island02_Tree_%04d'%row['id']]
        expected=[row['location_m'][0],-row['location_m'][1],row['location_m'][2]]
        assert max(abs(o.location[a]-expected[a]) for a in range(3))<.0001
        assert abs(o.rotation_euler[2]+math.radians(row['yaw_deg']))<1e-6
        assert max(abs(o.scale[a]-row['scale'][a]) for a in range(3))<1e-6
    report['source_sha256']=sha(out/p['blend_name']);write(out/'manifest.json',report)
    assert sha(source)==p['tree_source_sha256'] and sha(terrain_file)==p['terrain_sha256']
    return {k:v for k,v in report.items() if k!='placements'}
