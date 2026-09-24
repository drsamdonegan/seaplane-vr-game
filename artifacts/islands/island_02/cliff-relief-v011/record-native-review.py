"""Record the eight stills and three sparse-motion frames actually inspected."""
from pathlib import Path
import hashlib,json,subprocess,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');O=R/'docs/audits/new-island/2026-09-16-joined-cliff-review';D=Path('D:/SeaplaneVR-Authoring/new-island/audits/2026-09-16-joined-cliff-review')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
assert not O.exists() and not D.exists();D.mkdir(parents=True)
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{O}' -Target '{D}' | Out-Null"],check=True)
decision=read(H/'art-decision.json');assert decision['reviewed_all_images'] and not decision['retained']
check=read(B/'aaa03-relief11-check-1/result.json');assert check['result']=='CLIFF_RELIEF_CHECK_PASS_UNSAVED'
assert read(B/'aaa03-relief11-restore-1/result.json')['result']=='CLIFF_RELIEF_EXACT_WORLD_RESTORED'
removed=read(B/'aaa03-relief11-archive-remove-1/result.json');assert removed['result']=='TRIAL_ARCHIVED_COMPLETE_PACKAGE_SET_RESTORED'
images=[]
for phase in ('before','after'):
    for name,filename in [('detail','relief_detail'),('flank','shore_flank'),('wide','whole_lagoon'),('join','shared_join')]:
        run=f'aaa03-relief11-{phase}-{name}-1';p=B/run/(filename+'.png');receipt=read(p.parent/'result.json')
        assert receipt['result']=='CAPTURE_REQUESTED' and p.read_bytes()[-12:]==b'\x00\x00\x00\x00IEND\xaeB`\x82'
        target=O/(phase+'-'+name+'.png');shutil.copy2(p,target)
        images.append(dict(phase=phase,view=name,path=target.name,sha256=sha(target),camera=receipt['view_definition'],viewed=True))
for view in ('detail','flank','wide','join'):
    cameras=[x['camera'] for x in images if x['view']==view];assert len(cameras)==2 and cameras[0]==cameras[1]
diagnostics={}
for suffix in ('cost-flank','cost-wide','motion'):
    p=B/f'aaa03-relief11-{suffix}-1/result.json';v=read(p);assert v['result']=='CLIFF_DIAGNOSTIC_PASS' and v['error'] is None and not v['restore_errors']
    diagnostics[suffix]=dict(result=v['result'],receipt_sha256=sha(p),elapsed_seconds=v['elapsed_seconds'],camera=v['camera_definition'],scope=v['scope'],samples=len(v['samples']),exact_camera_cvars_world_packages_restored=True)
motion_dir=B/'aaa03-relief11-motion-1';frames=sorted(motion_dir.glob('native-*.png'));assert len(frames)==54;motion=[]
for i in (0,27,53):
    p=motion_dir/f'native-{i:03d}.png';target=O/f'motion-{i:03d}.png';shutil.copy2(p,target)
    motion.append(dict(frame=i,sha256=sha(target),viewed=True,metadata=read(p.with_suffix('.json'))))
cost={}
for view in ('flank','wide'):
    v=read(H/f'cost-analysis-{view}.json');cost[view]={k:v[k] for k in ('scope','candidate_minus_baseline','candidate_gpu_medians_ms')}
decision['motion_review']='54 sparse captures along the 26m native camera path; frames000/027/053 inspected. No obvious opening appears in the viewed wall region, but smooth faces, narrow dark pockets and old low-band fragments remain. This is not continuous-video, stereo or gameplay evidence.'
decision['limits']='Eight matched mono Unreal stills and three selected sparse-motion frames inspected. Two finite paired desktop GPU diagnostics completed. Canonical world and complete package set restored; trial assets archived outside Content. No final visual approval, played arrival, current-package startup or headset acceptance is claimed.'
write(H/'art-decision.json',decision)
review=dict(**decision,source_sha256=read(H/'manifest.json')['source_sha256'],images=images,native_checks={k:check[k] for k in ('shore_contacts','maximum_shore_contact_error_cm','route_sweeps','plant_changes','preservation')},jetty_scope='Static contact and exact scene preservation; editor water_valid=false is not a dynamic water/jetty acceptance pass.',diagnostics=diagnostics,cost=cost,motion=dict(captured=54,viewed=motion),restoration=removed)
write(O/'visual-review.json',review);write(H/'visual-review.json',review)
table='| Canonical V35 | Joined V11 candidate |\n|---|---|\n'
for name in ('detail','flank','wide','join'):table+=f'| ![Before {name}]({(O/("before-"+name+".png")).as_posix()}) | ![V11 {name}]({(O/("after-"+name+".png")).as_posix()}) |\n'
notes='''
The temporary native review used a new V11 folder. Its six saved packages were checked,
archived under the source's native-packages directory, verified as having no external
package references, and removed through Unreal MCP after exact world restoration.
All 2,778 prior packages are byte-exact. The existing playable build can therefore remain
current while its separate foreground startup check awaits user readiness.

V11 contains 228,458 triangles across two closed solids. Source boundary/cap identity,
save/reopen, roots and UV refinement checks are recorded beside the source. Native checks
pass 48 terrain contacts, seven route sweeps, all 822 approved plants, static jetty contacts,
529 home actors and 1,697 protected packages. No new gameplay traversal is claimed.

Paired candidate-minus-baseline GPU medians are -0.0545/+0.0454/+0.05885ms at the shore
flank and +0.11115/+0.16795/+0.2129ms at the wide view. Both mesh sets remain loaded;
zero/small memory counter differences do not measure the candidate's added resident
memory. These are mono D3D11 SM5 editor measurements, not stereo or native90 acceptance.
'''
assert removed['all_previous_packages_exact']==2778
(O/'README.md').write_text('# Joined cliff surface review\n\n'+decision['summary']+'\n\n'+table+'\n## Findings\n\n'+'\n'.join('- '+x for x in decision['findings'])+'\n\n'+decision['motion_review']+'\n\n## Evidence and limits\n'+notes+'\n## Next action\n\n'+decision['next_action']+'\n\nThe full NI-AAA goal remains active.\n')
print(json.dumps(dict(result='NATIVE_JOIN_REVIEW_RECORDED',images=8,motion_viewed=3,audit=str(O))))
