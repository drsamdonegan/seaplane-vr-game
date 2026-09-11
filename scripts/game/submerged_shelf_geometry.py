"""Read-only native bounds and triangles for the visible submerged shelf edge."""
from pathlib import Path
import gzip,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_shelf_geometry_shared',ROOT/'scripts/game/cliff_material_finish.py');B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
A,S,N,O,F=B.A,B.S,B.N,B.O,B.F
PROFILE=ROOT/'scripts/game/submerged_shelf_geometry.json'

def box_hit(ray,lo,hi):
    origin,direction=ray['origin_cm'],ray['direction'];lower=(0-origin[2])/direction[2];upper=(-5000-origin[2])/direction[2]
    for i in range(3):
        if abs(direction[i])<1e-9:
            if not lo[i]<=origin[i]<=hi[i]:return False
        else:
            a=(lo[i]-origin[i])/direction[i];b=(hi[i]-origin[i])/direction[i];lower=max(lower,min(a,b));upper=min(upper,max(a,b))
    return lower<=upper

def main(mode,run_id):
    S.require(mode in ['INSPECT','READ','CLOSE'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Fixed submerged geometry inspection')
    p=S.read(PROFILE);out=Path(p['native_evidence_storage_root'])/run_id;S.require(not out.exists(),'Fresh native geometry evidence');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False)
    try:
        base=ROOT/p['baseline'];pins=S.read(base/'result.json')['packages'];expected=json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()))
        level=U.get_editor_subsystem(U.LevelEditorSubsystem);S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Clean production map without PIE')
        def verify():
            now=O.observe(U,N);S.compare_world(now,expected,N.C);S.require(A.packages()==pins and not O.dirty_package_names(U),'Saved scene and assets unchanged');return now
        before=verify();F.world_file(out/'world-before.json.gz',before)
        if mode=='INSPECT':
            rows=[]
            for ap,a in before['actors'].items():
                for cp,row in a.get('components',{}).items():
                    if not row.get('observable_render_eligible') or not row.get('mesh') or cp==p['water']:continue
                    c=U.load_object(None,cp);centre,extent,_=U.SystemLibrary.get_component_bounds(c);lo=[centre.x-extent.x,centre.y-extent.y,centre.z-extent.z];hi=[centre.x+extent.x,centre.y+extent.y,centre.z+extent.z]
                    hits=[i for i,ray in enumerate(p['rays']) if lo[2]<0 and box_hit(ray,lo,hi)]
                    if hits:rows.append(dict(component=cp,actor_label=c.get_owner().get_actor_label(),mesh=row['mesh'],materials=row['materials'],bounds_cm=[lo,hi],rays=hits,triangles=c.static_mesh.get_num_triangles(0),sections=c.static_mesh.get_num_sections(0)))
            p['candidates']=rows;p['stage']='INSPECTED';r['candidates']=rows;level.editor_set_game_view(True)
        elif mode=='READ':
            S.require(p['stage']=='INSPECTED','Inspect native bounds first');index=p['read_index'];S.require(0<=index<len(p['candidates']),'Declared candidate index')
            row=p['candidates'][index];c=U.load_object(None,row['component']);mesh=c.static_mesh;S.require(mesh.get_path_name()==row['mesh'],'Exact inspected mesh');transform=c.get_world_transform();sections=[]
            for i in range(mesh.get_num_sections(0)):
                vertices,indices,_,_,_=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,i);points=[transform.transform_location(v) for v in vertices]
                sections.append(dict(vertices_cm=[[v.x,v.y,v.z] for v in points],indices=list(indices)))
            F.world_file(out/'surface.json.gz',{**row,'sections':sections});r.update(candidate=row,surface='surface.json.gz')
        F.world_file(out/'world-after.json.gz',verify());F.write(PROFILE,p);r.update(result='SUBMERGED_SHELF_'+mode+'_PASS',packages=pins,dirty=[])
        if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Native shelf inspection failed'));return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid']))
