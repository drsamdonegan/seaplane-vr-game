"""Archive a still-rejected candidate without claiming unperformed motion or costs."""
from pathlib import Path
import hashlib,json,subprocess,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');S=Path(__file__).parent;B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
O=R/'docs/audits/new-island/2026-09-16-finite-ledge-review';D=Path('D:/SeaplaneVR-Authoring/new-island/audits/2026-09-16-finite-ledge-review')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
decision=read(S/'art-decision.json');assert decision['reviewed_all_images'] and not decision['retained']
check=read(B/'aaa03-relief15-check-1/result.json');assert check['result']=='CLIFF_RELIEF_CHECK_PASS_UNSAVED'
restored=read(B/'aaa03-relief15-archive-remove-1/result.json');assert restored['result']=='TRIAL_ARCHIVED_COMPLETE_PACKAGE_SET_RESTORED'
assert not O.exists() and not D.exists();D.mkdir()
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{O}' -Target '{D}' | Out-Null"],check=True)
images=[]
for phase in ('before','after'):
    for view,filename in [('detail','relief_detail'),('flank','shore_flank'),('wide','whole_lagoon'),('join','shared_join')]:
        p=B/f'aaa03-relief15-{phase}-{view}-1'/(filename+'.png');r=read(p.parent/'result.json')
        assert r['result']=='CAPTURE_REQUESTED' and p.read_bytes()[-12:]==b'\x00\x00\x00\x00IEND\xaeB`\x82'
        target=O/(phase+'-'+view+'.png');shutil.copy2(p,target)
        images.append(dict(phase=phase,view=view,path=target.name,sha256=sha(target),viewed=True,camera=r['view_definition']))
for view in ('detail','flank','wide','join'):
    cameras=[x['camera'] for x in images if x['view']==view];assert cameras[0]==cameras[1]
review=dict(**decision,source_sha256=read(S/'manifest.json')['source_sha256'],images=images,
    native_checks={k:check[k] for k in ('shore_contacts','maximum_shore_contact_error_cm','route_sweeps','plant_changes','preservation')},
    jetty_scope='Static contacts and scene preservation; editor water_valid=false is not dynamic water/bobbing acceptance.',restoration=restored)
write(O/'visual-review.json',review);write(S/'visual-review.json',review)
table='| Canonical V35 | V15 candidate |\n|---|---|\n'
for name in ('detail','flank','wide','join'):
    table+=f'| ![Before {name}]({(O/("before-"+name+".png")).as_posix()}) | ![V15 {name}]({(O/("after-"+name+".png")).as_posix()}) |\n'
notes=f'''Source/native geometry matches exactly. All {check['shore_contacts']} first-hit contacts
pass (maximum error {check['maximum_shore_contact_error_cm']:.6f} cm), seven route sweeps,
822 plants, static jetty, 529 home actors and 1697 protected packages pass.

Six explicitly saved trial packages were archived outside Content, checked for external
referencers, then removed through Unreal MCP after exact world restoration. All
{restored['all_previous_packages_exact']} preexisting Content packages are byte-exact.
No current package startup, final AAA or user visual approval is claimed.
'''
(O/'README.md').write_text('# Finite ledge comparison\n\n'+decision['summary']+'\n\n'+table+'\n## Findings\n\n'+'\n'.join('- '+x for x in decision['findings'])+'\n\n## Evidence and limits\n\n'+notes+'\n'+decision['motion']+'\n\n'+decision['performance']+'\n\n## Next action\n\n'+decision['next_action']+'\n')
print(json.dumps(dict(result='FINITE_LEDGE_REVIEW_RECORDED',audit=str(O),images=8,motion_run=False,performance_run=False)))
