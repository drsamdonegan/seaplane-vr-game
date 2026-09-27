"""Read-only packaged home-cost diagnosis. No production scene or config writes."""
from pathlib import Path
import json,hashlib,subprocess,gzip
H=Path(__file__).parent;R=H.parents[3];previous=H.with_name('sky-streak-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==read(previous/'production-manifest.json')['map_sha256']
for name in ('capture-runtime.ps1','summarize-runtime.py'):(H/name).write_text((previous/name).read_text())
(H/'production-manifest.json').write_bytes((previous/'production-manifest.json').read_bytes())
package_path=R/'gates/journey-package/build-new-island-sky-seam-1/package.json';package=read(package_path);assert package['result']=='PASS'
selectors=read(previous/'launcher-selection.json')
for r in selectors['selectors']:assert sha(Path(r['config']))==r['after_sha256']
run='runtime-aaa183-home-cost-1';out=R/'gates/journey-package'/run;storage=Path('D:/SeaplaneVR-Authoring/new-island/runtime')/run
assert not out.exists() and not storage.exists();storage.mkdir()
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{out}' -Target '{storage}' | Out-Null"],check=True)
view=next(v for v in read(R/'gates/journey-package/runtime-home-refresh-review-1/review-plan.json')['views'] if v['name']=='home_water')
states=[('baseline_a',-1,-1,2,2),('foliage_lod1',1,-1,2,2),('instances_hidden',-1,-1,0,2),('global_lod1',-1,1,2,2),('shadows_hidden',-1,-1,2,0),('baseline_b',-1,-1,2,2)]
commands=['log LogCsvProfiler Warning','csv.Benchmark 0','foliage.ForceLOD','r.ForceLOD','ShowFlag.InstancedStaticMeshes','ShowFlag.DynamicShadows'];records=[]
def at(frame,text):commands.append('DEFER '*frame+text)
at(60,'ToggleDebugCamera');at(90,'r.GPUCsvStatsEnabled 1')
for i,(name,foliage,lod,instances,shadows) in enumerate(states):
 frame=120+i*1000;state={'foliage.ForceLOD':foliage,'r.ForceLOD':lod,'ShowFlag.InstancedStaticMeshes':instances,'ShowFlag.DynamicShadows':shadows}
 for k,v in state.items():at(frame,f'{k} {v}')
 at(frame,view['camera_command']);at(frame+210,'SHOT SHOWUI filename='+str(out/(name+'-camera-proof.png')).replace('\\','/')+' -nosuffix')
 at(frame+220,'ke DebugCameraController ToggleDisplay');at(frame+240,'SHOT SHOWUI filename='+str(out/(name+'.png')).replace('\\','/')+' -nosuffix')
 at(frame+260,'csvprofile STARTFILE='+run+'-'+name);at(frame+280,'csvprofile FRAMES=600');at(frame+960,'ke DebugCameraController ToggleDisplay')
 records.append(dict(view,name=name,diagnostic_settings=state))
at(120+len(states)*1000,'QUIT');(out/'Binaries').mkdir();(out/'Binaries/commands.txt').write_text('\n'.join(commands)+'\n')
(out/'review-plan.json').write_text(json.dumps(dict(views=records,scope='Temporary diagnostic rendering in the existing verified packaged build. Settings restored to automatic/default in final baseline and process exits. Hidden foliage/shadows and forced LODs are diagnostic ablations, never proposed artwork or shippable quality.'),indent=2)+'\n')
world=json.loads(gzip.decompress((previous/'production-world.json.gz').read_bytes()))
inventory=[dict(label=a['label'],component=p,mesh=c.get('mesh'),instances=c.get('instance_count'),materials=c.get('materials'),casts_shadow=c.get('cast_shadow')) for a in world['actors'].values() if not a['hidden'] and not a['label'].startswith('Island02') for p,c in a['components'].items() if 'Instanced' in c['class'] and c.get('visible') and not c.get('hidden_in_game')]
(H/'visible-home-instances.json').write_text(json.dumps(inventory,indent=2)+'\n')
(H/'baseline.json').write_text(json.dumps(dict(map_sha256=read(previous/'production-manifest.json')['map_sha256'],package_sha256=sha(package_path),selectors=selectors,run=run,visible_home_instance_components=len(inventory),instance_count=sum(x['instances'] for x in inventory)),indent=2)+'\n');print(run)
