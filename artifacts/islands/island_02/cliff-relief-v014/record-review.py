"""Record the actual native stills and selected motion frames inspected by the agent."""
from pathlib import Path
import hashlib,json,subprocess,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');S=Path(__file__).parent;B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
O=R/'docs/audits/new-island/2026-09-16-physical-cliff-review';D=Path('D:/SeaplaneVR-Authoring/new-island/audits/2026-09-16-physical-cliff-review')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
decision=read(S/'art-decision.json');assert decision['reviewed_all_images'] and not decision['retained']
check=read(B/'aaa03-relief14-check-1/result.json');assert check['result']=='CLIFF_RELIEF_CHECK_PASS_UNSAVED'
restored=read(B/'aaa03-relief14-archive-remove-1/result.json');assert restored['result']=='TRIAL_ARCHIVED_COMPLETE_PACKAGE_SET_RESTORED'
motion=read(B/'aaa03-relief14-motion-1/result.json');assert motion['result']=='CLIFF_DIAGNOSTIC_PASS' and not motion['error'] and not motion['restore_errors']
assert not O.exists() and not D.exists();D.mkdir()
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{O}' -Target '{D}' | Out-Null"],check=True)
images=[]
for phase in ('before','after'):
    for view,filename in [('detail','relief_detail'),('flank','shore_flank'),('wide','whole_lagoon'),('join','shared_join')]:
        p=B/f'aaa03-relief14-{phase}-{view}-1'/(filename+'.png');receipt=read(p.parent/'result.json')
        assert receipt['result']=='CAPTURE_REQUESTED' and p.read_bytes()[-12:]==b'\x00\x00\x00\x00IEND\xaeB`\x82'
        target=O/(phase+'-'+view+'.png');shutil.copy2(p,target)
        images.append(dict(phase=phase,view=view,path=target.name,sha256=sha(target),viewed=True,camera=receipt['view_definition']))
for view in ('detail','flank','wide','join'):
    cameras=[x['camera'] for x in images if x['view']==view];assert cameras[0]==cameras[1]
frames=sorted((B/'aaa03-relief14-motion-1').glob('native-*.png'));selected=[]
for i in decision['motion_frames_viewed']:
    p=frames[i];target=O/f'motion-{i:03d}.png';shutil.copy2(p,target)
    selected.append(dict(frame=i,sha256=sha(target),viewed=True,metadata=read(p.with_suffix('.json'))))
assert len(selected)==3
review=dict(**decision,source_sha256=read(S/'manifest.json')['source_sha256'],images=images,
    native_checks={k:check[k] for k in ('shore_contacts','maximum_shore_contact_error_cm','route_sweeps','plant_changes','preservation')},
    jetty_scope='Static contacts and exact scene preservation only; editor water_valid=false is not a dynamic water/bobbing acceptance pass.',
    motion=dict(captured=len(frames),viewed=selected,scope=motion['scope'],elapsed_seconds=motion['elapsed_seconds'],restoration='Camera, CVars, world, dirty set and packages exactly restored'),
    restoration=restored)
write(O/'visual-review.json',review);write(S/'visual-review.json',review)
table='| Canonical V35 | V14 candidate |\n|---|---|\n'
for name in ('detail','flank','wide','join'):
    table+=f'| ![Before {name}]({(O/("before-"+name+".png")).as_posix()}) | ![V14 {name}]({(O/("after-"+name+".png")).as_posix()}) |\n'
notes=f'''Source and native geometry agree. All {check['shore_contacts']} first-hit terrain contacts
pass (maximum error {check['maximum_shore_contact_error_cm']:.6f} cm), as do seven route
sweeps, 822 plants, static jetty contacts, 529 home actors and 1,697 protected packages.
The motion review uses three selected frames from {len(frames)} sparse native captures
along a 26 m camera path; it is not continuous video, stereo or gameplay evidence.

Six saved trial packages were archived outside Content, checked for external references,
then removed through Unreal MCP after exact canonical world restoration. All
{restored['all_previous_packages_exact']} preexisting Content packages are byte-exact.
No full-wall rollout, current package startup, performance acceptance or user approval
is claimed. The full NI-AAA goal remains active.
'''
(O/'README.md').write_text('# Physical-depth cliff comparison\n\n'+decision['summary']+'\n\n'+table+'\n## Findings\n\n'+'\n'.join('- '+x for x in decision['findings'])+'\n\n'+decision['motion_review']+'\n\n## Evidence and limits\n\n'+notes+'\n'+decision['performance']+'\n\n## Next action\n\n'+decision['next_action']+'\n')
print(json.dumps(dict(result='PHYSICAL_CLIFF_REVIEW_RECORDED',audit=str(O),images=8,motion_captured=len(frames),motion_viewed=len(selected))))
