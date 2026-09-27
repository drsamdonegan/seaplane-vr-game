from pathlib import Path
import datetime
import hashlib
import json
import subprocess

root=Path('C:/Users/User/Desktop/seaplane-vr-game')
out=Path('D:/SeaplaneVR-Assets/aircraft/warbird-v001')
folder=out/'magneto-installation-03'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def evidence(p):return {'path':str(p),'sha256':sha(p)}
manifest=read(folder/'magneto-installation-manifest.json')
assert manifest['part_count']==1796 and manifest['triangles']==3679848 and len(manifest['assemblies'])==22
source=folder/'Warbird-engine-magnetos.blend'
audit=read(folder/'reopen-solid-audit.json')
assert audit['status']=='PASS' and not audit['issues'] and not audit['missing_dependencies']
state=read(out/'reopen-magneto-installation-result.json')['structuredContent']['result']['state']
assert state['dirty'] is False and state['parts']==1796
reports=[]
for name in ('left-internal','right-internal','mount','pump-mount','generator-mount','accessory','joint'):
    path=folder/f'reopen-{name}-surface-clearance.json';report=read(path)
    assert report['status']=='PASS' and not report['failures']
    if name=='mount':assert len(report['contacts'])==8 and all(c['pass'] for c in report['contacts'])
    if name=='joint':assert len(report['contacts'])==6 and all(c['pass'] for c in report['contacts'])
    if name in ('pump-mount','generator-mount'):assert report['mount_contact_pass']
    reports.append({**evidence(path),'selected_pairs':len(report['pairs']),'status':'PASS','scope':report['scope']})
service=read(folder/'reopen-service-samples.json')
assert service['status']=='PASS' and len(service['samples'])==34 and not service['failures']
preserved={}
for name,rec in read(out/'engine-integration-native-review.json')['preserved'].items():
    if isinstance(rec,dict) and 'sha256' in rec:
        assert sha(rec['path'])==rec['sha256'];preserved[name]=rec
for rec in manifest['source_files']:
    assert sha(rec['path'])==rec['sha256'];preserved[Path(rec['path']).parent.name]=rec
selections=[read(p)['packaged_build'] for p in (root/'tools/psvr2/.local/machine.json',root.parent/'seaplane-vr-playtest/tools/psvr2/.local/machine.json')]
assert selections==[r'D:\SeaplaneVR-Builds\home-wooded-relief-2\archive\Windows']*2
preserved.update(normal_main_and_playtest=selections,repair_build='D:/SeaplaneVR-Builds/repair-prototype-2/archive/Windows')
record={'schema':'aircraft-magneto-installation-native-review-v1',
        'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'result':'CONSTRUCTION_CHECKPOINT','whole_aircraft_complete':False,
        'source':evidence(source),'parts':1796,'assemblies':22,'evaluated_triangles':3679848,
        'reopen_audit':evidence(folder/'reopen-solid-audit.json'),'surface_reports':reports,
        'magneto_service':{**evidence(folder/'reopen-service-samples.json'),'samples':34,'scope':service['scope']},
        'images_visually_reviewed':[evidence(folder/(name+'.png')) for name in ('engine_rear_integrated','engine_rear_magnetos','engine_rear_magnetos_detached')],
        'source_hashes':{name:sha(root/'scripts/aircraft/warbird'/name) for name in ('magneto_installation.py','magneto_fit.py','accessory.py','author.py')},
        'corrections':['Separate left impulse spacer and two-dog adapter; right direct coupling and shortened shaft.',
                       'Flat flange seats, shorter mounting bolts and narrow washers clear the housings.',
                       'Faced inherited 0.15 mm boss protrusions below gasket seats; removed four Boolean wire edges without solid faces.'],
        'limitations':manifest['known_incomplete']+[
            'Selected static and sampled surfaces only; no continuous sweep, containment, full hand/tool access or lower-spacer-bolt removal acceptance.',
            'Original estimated dimensions; no ignition phase, impulse release, operating reliability or historical replica acceptance.',
            'Construction source only. No new Unreal repair interaction or audio change in this batch.'],
        'preserved':preserved,'unreal_or_package_changes':False}
survey_code="$taskNative=@(Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^(blender|UnrealEditor.*|SeaplaneVR.*|UnrealBuildTool|AutomationTool|ShaderCompileWorker|UnrealPak|BuildPatchTool)\\.exe$' -or ($_.Name -eq 'dotnet.exe' -and $_.CommandLine -match 'UnrealBuildTool|AutomationTool') } | Select-Object ProcessId,Name,CommandLine); ConvertTo-Json -InputObject $taskNative -Depth 3"
survey=json.loads(subprocess.check_output(['powershell','-NoProfile','-Command',survey_code],text=True));assert survey==[],survey
review_path=out/'magneto-installation-native-review.json';review_path.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
release={'result':'RELEASED','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
         'owner_thread':'01a0d68e-5c16-7840-b3b3-9a4a9859ffe1','next_owner_thread':'01a099e6-8286-7080-9e11-e1a188f77df7',
         'scope':'Finite dual magneto source integration batch','owned_blender_pid_closed':9796,
         'native_processes':survey,'pending_native_calls':0,'unreal_or_package_changes':False,
         'review_receipt':evidence(review_path),'preserved':preserved,'whole_aircraft_complete':False}
release_path=out/'magneto-installation-native-release.json';release_path.write_text(json.dumps(release,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'review':str(review_path),'release':str(release_path),'native_processes':survey,'source_sha256':sha(source)}))
