from pathlib import Path
import datetime
import hashlib
import json
import subprocess

root=Path('C:/Users/User/Desktop/seaplane-vr-game')
out=Path('D:/SeaplaneVR-Assets/aircraft/warbird-v001')
folder=out/'engine-integration-02'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def evidence(p):return {'path':str(p),'sha256':sha(p)}
source=folder/'Warbird-engine-accessories.blend'
assert sha(source)=='566c341c2e58648fad99af7cf9573d55734b2c0af723b991f675d60cccf688b2'
manifest=read(folder/'engine-integration-manifest.json')
assert manifest['part_count']==1586 and manifest['triangles']==3259320 and len(manifest['assemblies'])==17
assert manifest['rear_joint']['part_count']==107
audit=read(folder/'reopen-solid-audit.json')
assert audit['status']=='PASS' and not audit['issues'] and not audit['missing_dependencies']
state=read(out/'final-engine-joint-scope-result.json')['structuredContent']['result']['state']
assert state['dirty'] is False and state['parts']==1586
reports=[]
for name,count in [('joint',2316),('mechanism',45),('accessory',40),('generator',439),('pump',50),('pump-mount',141),('generator-mount',13337)]:
    path=folder/f'reopen-{name}-surface-clearance.json';report=read(path)
    assert report['status']=='PASS' and not report['failures'] and len(report['pairs'])==count
    if name=='joint':assert len(report['contacts'])==6 and all(r['pass'] for r in report['contacts'])
    if name=='pump':assert len(report['mating_contacts'])==4 and all(r['pass'] for r in report['mating_contacts'])
    if name.endswith('mount'):assert report['mount_contact_pass']
    reports.append({**evidence(path),'selected_pairs':count,'status':'PASS','scope':report['scope']})
placement=read(folder/'reopen-mechanism-placement.json')
assert placement['status']=='PASS' and placement['instance_count']==808
service=read(folder/'reopen-generator-service-samples.json')
assert service['status']=='PASS' and len(service['samples'])==17 and not service['failures']
prior=read(out/'generator-installation-native-review.json')
preserved={}
for name,rec in prior['preserved'].items():
    if isinstance(rec,dict) and 'sha256' in rec and name!='journey_h225':
        assert sha(rec['path'])==rec['sha256'];preserved[name]=rec
for rec in manifest['source_files']:
    assert sha(rec['path'])==rec['sha256'];preserved[Path(rec['path']).parent.name]=rec
journey=root/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
assert sha(journey)=='c1460b3f2b81639b53740f5092cb1047b28e607fca4bbb52e92b45f28f25329d'
preserved['journey_h227']=evidence(journey)
selections=[read(p)['packaged_build'] for p in [root/'tools/psvr2/.local/machine.json',root.parent/'seaplane-vr-playtest/tools/psvr2/.local/machine.json']]
assert selections==[r'D:\SeaplaneVR-Builds\home-wooded-relief-2\archive\Windows']*2
preserved.update(normal_main_and_playtest=selections,repair_build='D:/SeaplaneVR-Builds/repair-prototype-2/archive/Windows')
record={
    'schema':'aircraft-engine-integration-native-review-v1','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'result':'CONSTRUCTION_CHECKPOINT','whole_aircraft_complete':False,'source':evidence(source),
    'parts':1586,'assemblies':17,'evaluated_triangles':3259320,'new_rear_joint_parts':107,
    'reopen_audit':evidence(folder/'reopen-solid-audit.json'),'surface_reports':reports,
    'mechanism_placement':{**evidence(folder/'reopen-mechanism-placement.json'),'separate_shared_mesh_instances':808},
    'generator_service':{**evidence(folder/'reopen-generator-service-samples.json'),'bolt_offsets':8,'unit_offsets':9,'scope':service['scope']},
    'images_visually_reviewed':[evidence(folder/(name+'.png')) for name in ('engine_rear_integrated','engine_rear_joint_exploded','engine_rear_drive')],
    'source_hashes':{name:sha(root/'scripts/aircraft/warbird'/name) for name in ('rear_joint.py','engine_integration.py','review.py','author.py','geometry.py','engine.json')},
    'corrections':['Higher-resolution coupling bore preserves nominal journal clearance after 32-sided cutter caused actual native contact.',
                   'Mount plane and generator service checks now follow their assembly frame in the integrated engine.',
                   'New separate casing halves, seals, gaskets, dry bolt access towers, keyed coupling and mounting hardware join the preserved sources.'],
    'limitations':['Original estimated geometry, not a rated operating engine.',
                   'Annular induction chamber is reserved space; inlet/distribution equipment/outlet pipes remain absent.',
                   'Selected static and sampled surface tests only; no continuous sweep, containment, thread-flank or complete tool/hand clearance acceptance.',
                   'Magnetos, ignition, starter, complete oil/fuel/electrical/cooling systems and engine mounts remain unfinished.',
                   'Whole-aircraft construction, final finish, UVs, runtime LODs and Unreal integration are incomplete. No new repair gameplay.'],
    'unreal_or_package_changes':False,'preserved':preserved
}
review_path=out/'engine-integration-native-review.json';review_path.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
survey_code="$taskNative = @(Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^(blender|UnrealEditor.*|SeaplaneVR.*|UnrealBuildTool|AutomationTool|ShaderCompileWorker|UnrealPak|BuildPatchTool)\\.exe$' -or ($_.Name -eq 'dotnet.exe' -and $_.CommandLine -match 'UnrealBuildTool|AutomationTool') } | Select-Object ProcessId,Name,CommandLine); ConvertTo-Json -InputObject $taskNative -Depth 3"
survey=json.loads(subprocess.check_output(['powershell','-NoProfile','-Command',survey_code],text=True));assert survey==[],survey
release={'result':'RELEASED','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
         'owner_thread':'01a0d68e-5c16-7840-b3b3-9a4a9859ffe1','next_owner_thread':'01a099e6-8286-7080-9e11-e1a188f77df7',
         'scope':'Finite rear support/drive joint and engine-source integration batch',
         'owned_blender_pid_closed':10760,'native_processes':survey,'pending_native_calls':0,
         'unreal_or_package_changes':False,'review_receipt':evidence(review_path),'preserved':preserved,'whole_aircraft_complete':False}
release_path=out/'engine-integration-native-release.json';release_path.write_text(json.dumps(release,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'review':str(review_path),'release':str(release_path),'native_processes':survey,'source_sha256':sha(source)}))
