"""Record the eight actually inspected native images; copy original PNG bytes to audit."""
from pathlib import Path
import hashlib,json,shutil
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
HERE=Path(__file__).parent
NATIVE=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
OUT=ROOT/'docs/audits/new-island/2026-09-16-lagoon-buttresses'

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    images=[]
    definitions=[
      ('before-wide','whole_lagoon','09710e44230ceb8e3b0010618a553d8bbd9e6be9feaab009223ddad08f6ac5dc','Dense repetitive relief across the wall; smooth rim and continuous pale beach.'),
      ('before-flank','shore_flank','a8fbdc7f8b02a8433b62347c37b2991a6b2c6fe5d19ad28d7835ee393815fc37','Jagged repeated projections on the right; smoother interrupted bedding on the left.'),
      ('before-plain-wide','whole_lagoon','6286a3c0c77952ebda90ae8198baf7c8d16eb6e58be7a13b5b0fadc6aa233aee','Plain rock material retains the repetitive geometry; the busy appearance is not just texture.'),
      ('after-wide','whole_lagoon','1f1b884aa5b857e0e282a37c47b1f9dd1dff443b28899f62c4ef40bb6b6fd393','Less repeated relief and broader shoulders, but long dark ledge lips and overly smooth areas dominate.'),
      ('after-flank','shore_flank','675fc9326c4f9706ef36793cc3edd4f19de0436471c9d21307daeab340c3edfa','A suspended-looking wedge lip over a smooth bulge is not natural layered limestone; large feature remains too isolated.'),
      ('after-plain-wide','whole_lagoon','a4b66a60b456061ad4b0284474b8d6b52a1f5cb026ba59f8e75265a614989244','Large faces and asymmetric shoulders are clearer, but triangular ledges and broad sheet-like faces remain visible without texture.'),
      ('before-aerial','whole_island','62fc447c5d96ee176d3cd717dae5ed0e3b7dd6209d65ee62fa53bd38d4206f33','Regular bowl, pale slopes, uniform beach band and sparse canopy composition differ substantially from the references.'),
      ('after-aerial','whole_island','bbfb7640d952c11e31bae99a93c2114976165cb2b6f3de2b615ba860a1f9fc64','Wall texture is quieter, but the overall regular bowl and pale rim/beach are essentially unchanged.')
    ]
    for name,view,digest,finding in definitions:
        run='aaa02-buttress-'+name+'-1';p=NATIVE/run/(view+'.png')
        assert sha(p)==digest
        target=OUT/(name+'.png')
        if target.exists():assert sha(target)==digest
        else:shutil.copy2(p,target)
        receipt=json.loads((p.parent/'result.json').read_text())
        images.append(dict(run=run,path=str(p),audit=target.name,sha256=digest,viewed=True,view_definition=receipt['view_definition'],finding=finding))
    r=dict(decision='UNRETAINED_LARGE_FORM_STUDY_REQUIRES_COMPOSITION_AND_LEDGE_REVISION',
       source_sha256=sha(HERE/'DriftwoodCove_LagoonButtress.blend'),images=images,
       useful_findings=['Named masses reduce the previous repeated geometric noise and avoid closed polygon fracture outlines.',
                       'Plain material separates geometry problems from material detail.',
                       'Fine detail is intentionally deferred, but projecting triangular lips and the unchanged bowl are larger-form defects, not missing fine polish.'],
       next_action='Prioritize asymmetric lagoon/rim/shore composition from canonical V33/c24, using the later aerial and interior references. Author a coherent broad landform change that can move affected approved plant instances with their supporting surface. Keep the arch, jetty, entry/taxi corridor and accepted plant models. Review plain/lit aerial and whole-lagoon views before distributing new strata. Replace triangular ledge ridges with short, broken ledge volumes with irregular exposed faces and returns; do not repeat uniform fragment cells or merely reduce current ledge amplitude.',
       candidate_retained=False,full_AAA_complete=False,
       helper_failure='First candidate LIT mistook an unmarked mesh preview for a baseline because it consulted dirty packages. It reloaded the saved canonical map. RECOVER_RELOAD verified the complete canonical world and packages before clearing stale helper state. The corrected helper tracks an active owned geometry preview explicitly; a fresh real APPLY/NEUTRAL/LIT cycle passed without map reload.',
       protected=dict(plants=822,home_actors=529,home_packages=1697,route_sweeps=7,jetty_contacts=16,cliff_contacts=288,maximum_cliff_contact_error_cm=0.001702799689597619),
       limits=['Source/native physics checks are separate from visual acceptance.','No new playable package, moving performance or headset claim.'])
    (HERE/'visual-review.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(dict(decision=r['decision'],images=len(images),source_sha256=r['source_sha256'])))

if __name__=='__main__':main()
