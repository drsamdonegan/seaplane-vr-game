"""UV-only shore-rock lighting preparation; run serially through Blender MCP."""
from pathlib import Path
import hashlib,importlib.util,json
import bpy,numpy as np
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/shore-rocks-v1'
OUT=ROOT/'artifacts/environment/shore-rock-lightmaps-v2'
def module(name,file):
    s=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main(base):
    p=json.loads((ROOT/'scripts/game/shore_rock_lightmaps.json').read_text(encoding='utf-8'))
    assert p['stage']=='SOURCE_PREPARATION' and base in p['assets']
    rule=p['assets'][base];source=SOURCE/(base+'.blend');assert hashlib.sha256(source.read_bytes()).hexdigest()==rule['source_sha256']
    assert not bpy.data.is_dirty,'Preserve the current Blender session before opening a derivative source'
    target=OUT/(base+'.blend');assert not target.exists(),'Preserve earlier preparation'
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    helper=module('_shore_lm_snapshot','author_pier_lightmap_uv.py');packer=module('_shore_lm_pack','pack_pier_lightmap_charts.py')
    objects={o.name:o for o in bpy.data.objects};expected=[base+('_LOD'+str(i) if i else '') for i in range(4)];assert set(objects)==set(expected)
    original={n:helper.snapshot(o.data) for n,o in objects.items()};transforms={n:[list(r) for r in o.matrix_world] for n,o in objects.items()};slots={n:[m.name if m else None for m in o.data.materials] for n,o in objects.items()}
    OUT.mkdir(parents=True,exist_ok=True);rows=[]
    for lod,name in enumerate(expected):
        obj=objects[name];mesh=obj.data;assert len(mesh.uv_layers)==1 and not obj.modifiers and len(mesh.polygons)==rule['triangles'][lod]
        assert all(len(face.vertices)==3 for face in mesh.polygons)
        uv1=mesh.uv_layers.new(name='UV1ShoreLightmap',do_init=False);mesh.uv_layers.active_index=1
        seams=np.empty(len(mesh.edges),np.bool_);mesh.edges.foreach_get('use_seam',seams)
        bpy.ops.object.select_all(action='DESELECT');obj.hide_set(False);obj.select_set(True);bpy.context.view_layer.objects.active=obj
        bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT')
        assert p['unwrap_method']=='ANGLE_BASED'
        assert bpy.ops.uv.unwrap(method='ANGLE_BASED',fill_holes=True,correct_aspect=True,margin=0)=={'FINISHED'}
        bpy.ops.object.mode_set(mode='OBJECT');mesh.uv_layers.active_index=0;mesh.uv_layers[0].active_render=True;mesh.edges.foreach_set('use_seam',seams);uv1=mesh.uv_layers[1]
        data=helper.snapshot(mesh);assert all(np.array_equal(data[k],v) for k,v in original[name].items()),'Only the new UV channel may change'
        uv=helper.array(uv1.data,'uv',2);scaled=data['vertices'].astype(float)*rule['conservative_scale']
        items=packer.charts(dict(data,vertices=scaled,uv1=uv));points=scaled[data['loops'].reshape(-1,3)]
        for chart in items:
            q=chart['uv'];x=points[chart['faces']];a=q[:,1]-q[:,0];b=q[:,2]-q[:,0]
            ua=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]);wa=np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1)
            factor=float(np.sqrt(ua/wa).min());assert factor>0,'Projection produced a collapsed chart'
            chart['uv']/=factor;chart['size']/=factor
        resolution=p['provisional_base_resolution']//2**lod;lo=0.;hi=float(resolution)
        for _ in range(25):
            mid=(lo+hi)/2
            if packer.pack(items,resolution,mid) is None:hi=mid
            else:lo=mid
        density=lo*.995;placements=packer.pack(items,resolution,density);assert placements is not None
        packed=np.empty((len(points),3,2),np.float32)
        for chart in items:packed[chart['faces']]=(chart['uv']*density+placements[chart['index']])/resolution
        uv1.data.foreach_set('uv',packed.ravel());data['uv1']=packed.reshape(-1,2);np.savez_compressed(OUT/(name+'.npz'),**data)
        rows.append(dict(base=base,name=name,lod=lod,triangles=len(points),charts=len(items),effective_resolution=resolution,minimum_area_density=density,conservative_scale=rule['conservative_scale']))
    for n,o in objects.items():
        assert transforms[n]==[list(r) for r in o.matrix_world] and slots[n]==[m.name if m else None for m in o.data.materials]
        assert all(np.array_equal(helper.snapshot(o.data)[k],v) for k,v in original[n].items())
    bpy.ops.wm.save_as_mainfile(filepath=str(target));assert hashlib.sha256(source.read_bytes()).hexdigest()==rule['source_sha256']
    result=dict(status='SOURCE_PREPARATION_REQUIRES_FULL_LAYOUT_VERIFICATION',source_sha256=rule['source_sha256'],candidate_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),lods=rows,geometry_material_basis_uv0_preserved=True,bake_attempted=False)
    (OUT/(base+'-manifest.json')).write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');return result

def repair_overlaps():
    source=ROOT/'artifacts/environment/shore-rock-lightmaps-v2';target=ROOT/'artifacts/environment/shore-rock-lightmaps-v3'
    assert not target.exists() and not bpy.data.is_dirty
    profile=json.loads((ROOT/'scripts/game/shore_rock_lightmaps.json').read_text(encoding='utf-8'));packer=module('_shore_repair_pack','pack_pier_lightmap_charts.py');helper=module('_shore_repair_snapshot','author_pier_lightmap_uv.py')
    target.mkdir();reports=[]
    for base,rule in profile['assets'].items():
        bpy.ops.wm.open_mainfile(filepath=str(source/(base+'.blend')),use_scripts=False,load_ui=False)
        report=json.loads((source/(base+'-manifest.json')).read_text(encoding='utf-8'))
        for row in report['lods']:
            name=row['name'];d=dict(np.load(source/(name+'.npz')));uv=d['uv1'].reshape(-1,3,2).astype(float);points=d['vertices'][d['loops'].reshape(-1,3)].astype(float)*rule['conservative_scale']
            pairs=json.loads((ROOT/'gates/shore-rock-lightmaps/layout-v2'/(name+'-layout.json')).read_text(encoding='utf-8'))['all_overlap_pairs'];peeled=[]
            while pairs:
                ids,counts=np.unique(np.asarray(pairs).ravel(),return_counts=True);chosen=int(ids[np.argmax(counts)]);peeled.append(chosen);pairs=[pair for pair in pairs if chosen not in pair]
            for i,face in enumerate(peeled):
                p=points[face];area=np.linalg.norm(np.cross(p[1]-p[0],p[2]-p[0]))/2;edge=np.sqrt(4*area/np.sqrt(3));uv[face]=np.array([[0,0],[edge,0],[edge/2,edge*np.sqrt(3)/2]])+[10*(i+1),10*(i+1)]
            items=packer.charts(dict(d,vertices=d['vertices'].astype(float)*rule['conservative_scale'],uv1=uv.reshape(-1,2)))
            for c in items:
                q=c['uv'];p=points[c['faces']];a=q[:,1]-q[:,0];b=q[:,2]-q[:,0];ua=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]);wa=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1);factor=float(np.sqrt(ua/wa).min());assert factor>0;c['uv']/=factor;c['size']/=factor
            res=row['effective_resolution'];lo=0.;hi=float(res)
            for _ in range(25):
                mid=(lo+hi)/2
                if packer.pack(items,res,mid) is None:hi=mid
                else:lo=mid
            density=lo*.995;positions=packer.pack(items,res,density);assert positions is not None;packed=np.empty_like(uv,dtype=np.float32)
            for c in items:packed[c['faces']]=(c['uv']*density+positions[c['index']])/res
            mesh=bpy.data.objects[name].data;before=helper.snapshot(mesh);mesh.uv_layers[1].data.foreach_set('uv',packed.ravel());assert all(np.array_equal(helper.snapshot(mesh)[k],v) for k,v in before.items())
            d['uv1']=packed.reshape(-1,2);np.savez_compressed(target/(name+'.npz'),**d);row.update(peeled_overlap_faces=peeled,charts=len(items),minimum_area_density=density)
        file=target/(base+'.blend');bpy.ops.wm.save_as_mainfile(filepath=str(file));report.update(candidate_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),repair='Only faces identified by full overlap verification are separated into individual area-matched UV charts. Original geometry and UV0 remain fixed.');(target/(base+'-manifest.json')).write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');reports.append(report)
    return dict(status='OVERLAP_REPAIR_REQUIRES_FULL_VALIDATION',assets=reports)
