from pathlib import Path
import datetime
import hashlib
import json
import subprocess

root=Path('C:/Users/User/Desktop/seaplane-vr-game')
out=Path('D:/SeaplaneVR-Assets/aircraft/warbird-v001')
folder=out/'generator-installation-01'

def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def evidence(path):return {'path':str(path),'sha256':sha(path)}

source=folder/'Warbird-accessory-generator-oil-pump.blend'
assert sha(source)=='07d09686c1ab7208e1dead6a278b8d0cd76fe0d998c0390a68ecebc24c0c56de'
manifest=read(folder/'generator-installation-manifest.json')
assert manifest['part_count']==355 and manifest['triangles']==584830
audit=read(folder/'reopen-solid-audit.json')
assert audit['status']=='PASS' and not audit['issues'] and not audit['missing_dependencies']
native=read(out/'review-generator-installation-01-result.json')['structuredContent']['result']
assert native['state']['dirty'] is False and native['state']['parts']==355
reports=[]
for name,count in [('accessory',40),('generator',439),('pump',50),('pump-mount',141),('generator-mount',13337)]:
    path=folder/f'reopen-{name}-surface-clearance.json';report=read(path)
    assert report['status']=='PASS' and not report['failures'] and len(report['pairs'])==count
    if name=='pump':assert len(report['mating_contacts'])==4 and all(r['pass'] for r in report['mating_contacts'])
    if name.endswith('mount'):assert report['mount_contact_pass'] and abs(report['mount_face_gap_m'])<1e-7
    reports.append({**evidence(path),'selected_pairs':count,'status':'PASS','scope':report['scope']})
service=read(folder/'reopen-generator-service-samples.json')
assert service['status']=='PASS' and not service['failures'] and len(service['samples'])==17
preserved={}
baseline=read(out/'oil-pump-native-review.json')
for name in ('journey_h225','workshop','accessory02','generator02'):
    rec=baseline['preserved'][name];assert sha(rec['path'])==rec['sha256'];preserved[name]=rec
for directory,filename,expected in [
    ('oil-pump-review-04','Warbird-oil-pump.blend','b513955b113662c65481f1853f679c4ed6886790dd697966240babf04a6eddfe'),
    ('oil-pump-installation-02','Warbird-accessory-oil-pump.blend','606d885a84bab8e8892b9ca92f47668435c846eb80ce82e8dd94877d791ca581')
]:
    path=out/directory/filename;assert sha(path)==expected;preserved[directory]=evidence(path)
selections=[read(path)['packaged_build'] for path in [root/'tools/psvr2/.local/machine.json',root.parent/'seaplane-vr-playtest/tools/psvr2/.local/machine.json']]
assert selections==[r'D:\SeaplaneVR-Builds\home-rocky-crown-1\archive\Windows']*2
preserved.update(normal_main_and_playtest=selections,repair_build='D:/SeaplaneVR-Builds/repair-prototype-2/archive/Windows')
files=['generator_installation.py','generator.py','generator.json','generator_layout.py','accessory.py','accessory.json',
       'accessory_layout.py','oil_pump.py','oil_pump.json','oil_pump_installation.py','geometry.py','review.py','author.py']
record={
    'schema':'aircraft-generator-installation-native-review-v1','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'result':'CONSTRUCTION_CHECKPOINT','whole_aircraft_complete':False,'source':evidence(source),
    'parts':355,'evaluated_triangles':584830,'reopen_audit':evidence(folder/'reopen-solid-audit.json'),
    'surface_reports':reports,'service_samples':{**evidence(folder/'reopen-generator-service-samples.json'),
        'bolt_offsets':8,'generator_offsets':9,'scope':service['scope']},
    'images_visually_reviewed':[evidence(folder/(name+'.png')) for name in
                              ('accessory_generator_installed','accessory_generator_bolts','accessory_generator_detached')],
    'source_hashes':{name:sha(root/'scripts/aircraft/warbird'/name) for name in files},
    'corrections':['Widened generator flange and matching case pad to 88 mm radius; moved bolt circle to 81 mm for direct withdrawal access.',
                   'Shortened coupling entry 1.9 mm for gearbox shaft shoulder room.',
                   'Added four separate mount bolts/washers and matched actual connector/service metadata.'],
    'limitations':['Original estimated dimensions, not rated engineering.',service['scope'],
                   'Generator wiring/cooling and winding finish remain incomplete.',
                   'Engine induction/starter, complete oil system, main-engine integration and aircraft construction remain incomplete.',
                   'No new Unreal pump/generator gameplay, final texture/UV/LOD work or headset acceptance.'],
    'unreal_or_package_changes':False,'preserved':preserved
}
review_path=out/'generator-installation-native-review.json'
review_path.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
survey_code="$taskNative = @(Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^(blender|UnrealEditor.*|SeaplaneVR.*|UnrealBuildTool|AutomationTool|ShaderCompileWorker|UnrealPak|BuildPatchTool)\\.exe$' -or ($_.Name -eq 'dotnet.exe' -and $_.CommandLine -match 'UnrealBuildTool|AutomationTool') } | Select-Object ProcessId,Name,CommandLine); ConvertTo-Json -InputObject $taskNative -Depth 3"
survey=json.loads(subprocess.check_output(['powershell','-NoProfile','-Command',survey_code],text=True))
assert survey==[],survey
release={'result':'RELEASED','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
         'owner_thread':'01a0d68e-5c16-7840-b3b3-9a4a9859ffe1','next_owner_thread':'01a099e6-8286-7080-9e11-e1a188f77df7',
         'scope':'Finite generator/accessory/oil-pump source installation review',
         'owned_blender_pid_closed':25556,'native_processes':survey,'pending_native_calls':0,
         'unreal_or_package_changes':False,'review_receipt':evidence(review_path),'preserved':preserved,'whole_aircraft_complete':False}
release_path=out/'generator-installation-native-release.json'
release_path.write_text(json.dumps(release,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'review':str(review_path),'release':str(release_path),'source_sha256':sha(source),'native_processes':survey}))
