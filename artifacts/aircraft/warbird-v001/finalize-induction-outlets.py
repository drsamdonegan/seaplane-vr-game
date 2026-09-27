from pathlib import Path
import datetime
import hashlib
import json
import subprocess

root=Path('C:/Users/User/Desktop/seaplane-vr-game')
out=Path('D:/SeaplaneVR-Assets/aircraft/warbird-v001');folder=out/'induction-outlets-03'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def evidence(p):return {'path':str(p),'sha256':sha(p)}
manifest=read(folder/'induction-manifest.json');source=folder/'Warbird-engine-intake-pipes.blend'
assert manifest['part_count']==1949 and manifest['triangles']==4162990 and len(manifest['assemblies'])==32
audit=read(folder/'reopen-solid-audit.json')
assert audit['status']=='PASS' and not audit['issues'] and not audit['missing_dependencies']
state=read(out/'reopen-induction-outlets-result.json')['structuredContent']['result']['state']
assert state['dirty'] is False and state['parts']==1949
reports=[]
for filename in ('surface-clearance','joint-surface-clearance','magneto-mount-surface-clearance','changed-head-region'):
    path=folder/('reopen-'+filename+'.json');r=read(path)
    assert r['status']=='PASS' and not r['failures']
    if filename=='surface-clearance':assert len(r['contacts'])==45 and all(c['pass'] for c in r['contacts'])
    reports.append({**evidence(path),'selected_pairs':len(r['pairs']),'scope':r['scope']})
service=read(folder/'reopen-service-samples.json');bores=read(folder/'reopen-bore-samples.json')
assert service['status']=='PASS' and len(service['samples'])==108 and not service['failures']
assert bores['status']=='PASS' and len(bores['samples'])==234 and not bores['failures']
placement=read(folder/'reopen-mechanism-placement.json')
assert placement['status']=='PASS' and placement['instance_count']==808
head_current=read(folder/'reopen-head-neighbour-clearance.json')
head_base=read(folder/'baseline-head-neighbour-clearance.json')
assert head_current['status']=='REVIEW_REQUIRED' and head_base['status']=='REVIEW_REQUIRED'
assert len(head_current['failures'])==36 and len(head_base['failures'])==36
assert {(r['a'],r['b']) for r in head_current['failures']}=={(r['a'],r['b']) for r in head_base['failures']}
preserved={}
for name,rec in read(out/'magneto-installation-native-review.json')['preserved'].items():
    if isinstance(rec,dict) and 'sha256' in rec and not name.startswith('journey_'):
        assert sha(rec['path'])==rec['sha256'];preserved[name]=rec
for rec in manifest['source_files']:
    assert sha(rec['path'])==rec['sha256'];preserved[Path(rec['path']).parent.name]=rec
journey=root/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
assert sha(journey)=='3ec8c3658f2c609eba16b1470225fb2e2540e8cc0cfa5df4d91956e21e9eb313'
preserved['journey_h229']=evidence(journey)
selections=[read(p)['packaged_build'] for p in (root/'tools/psvr2/.local/machine.json',root.parent/'seaplane-vr-playtest/tools/psvr2/.local/machine.json')]
assert selections==[r'D:\SeaplaneVR-Builds\home-cliff-structure-1\archive\Windows']*2
package=root/'gates/journey-package/build-home-cliff-structure-1/package.json'
assert sha(package)=='10c3fe51328b71c0f793a8c9866f9abf5cf14d2fdc030835eaad8a1743430a9b'
preserved.update(normal_main_and_playtest=selections,package_receipt=evidence(package),repair_build='D:/SeaplaneVR-Builds/repair-prototype-2/archive/Windows')
record={'schema':'aircraft-induction-outlets-native-review-v1','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'result':'INTAKE_CONSTRUCTION_CHECKPOINT_WITH_INHERITED_HEAD_FINDINGS','whole_aircraft_complete':False,'source':evidence(source),
        'parts':1949,'assemblies':32,'evaluated_triangles':4162990,'new_induction_parts':153,
        'reopen_audit':evidence(folder/'reopen-solid-audit.json'),'surface_reports':reports,
        'service':{**evidence(folder/'reopen-service-samples.json'),'samples':108,'scope':service['scope']},
        'bores':{**evidence(folder/'reopen-bore-samples.json'),'samples':234,'minimum_clear_radius_m':bores['minimum_clear_radius_m'],'scope':bores['scope']},
        'mechanism_placement':evidence(folder/'reopen-mechanism-placement.json'),
        'unresolved_head_interfaces':{'candidate':evidence(folder/'reopen-head-neighbour-clearance.json'),
                                    'baseline':evidence(folder/'baseline-head-neighbour-clearance.json'),
                                    'affected_pairs':36,'status':'REVIEW_REQUIRED',
                                    'next_action':'Dedicated valve and spark-plug fit correction; no whole-head acceptance.'},
        'images_visually_reviewed':[evidence(folder/(name+'.png')) for name in ('engine_rear_integrated','engine_rear_intake_connection','engine_rear_intake_exploded')],
        'source_hashes':{name:sha(root/'scripts/aircraft/warbird'/name) for name in ('induction.py','induction.json','induction_review.py','author.py')},
        'limitations':manifest['known_incomplete']+['Discrete static/sampled checks only, no full flow or continuous service-path acceptance.'],
        'execution_notes':['All three final images were written before the render call reported a return-value schema error (list instead of dict). The images were visually inspected, then the restored source was saved/reopened and audited through a successful separate MCP call.'],
        'preserved':preserved,'unreal_or_package_changes':False}
survey_code="$taskNative=@(Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^(blender|UnrealEditor.*|SeaplaneVR.*|UnrealBuildTool|AutomationTool|ShaderCompileWorker|UnrealPak|BuildPatchTool)\\.exe$' -or ($_.Name -eq 'dotnet.exe' -and $_.CommandLine -match 'UnrealBuildTool|AutomationTool') } | Select-Object ProcessId,Name,CommandLine); ConvertTo-Json -InputObject $taskNative -Depth 3"
survey=json.loads(subprocess.check_output(['powershell','-NoProfile','-Command',survey_code],text=True));assert survey==[],survey
review_path=out/'induction-outlets-native-review.json';review_path.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
release={'result':'RELEASED','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
         'owner_thread':'01a0d68e-5c16-7840-b3b3-9a4a9859ffe1','next_owner_thread':'01a099e6-8286-7080-9e11-e1a188f77df7',
         'scope':'Finite induction outlet and pipe source batch','owned_blender_pid_closed':18256,
         'native_processes':survey,'pending_native_calls':0,'unreal_or_package_changes':False,
         'review_receipt':evidence(review_path),'preserved':preserved,'whole_aircraft_complete':False}
release_path=out/'induction-outlets-native-release.json';release_path.write_text(json.dumps(release,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'review':str(review_path),'release':str(release_path),'source_sha256':sha(source),'native_processes':survey}))
