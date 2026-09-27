from pathlib import Path
import json,hashlib,datetime
root=Path('C:/Users/User/Desktop/seaplane-vr-game')
out=Path('D:/SeaplaneVR-Assets/aircraft/warbird-v001')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
assemblies=[]
for kind,rev,count,tri,pairs,expected in [('accessory','02',111,276544,40,'56047b9d10dccb6f078b1835e2f6d70919978c8759d5501b1b546dab923e897a'),('generator','02',188,154768,439,'4ea0f5907677f0d81c982e6f2a38ad087f562716896de1c291929e8a6cfdf14d')]:
    folder=out/f'{kind}-review-{rev}';source=folder/f'Warbird-{kind}.blend'
    audit=read(folder/'reopen-solid-audit.json');surface=read(folder/'reopen-surface-clearance.json')
    assert audit['status']=='PASS' and audit['part_count']==count
    assert surface['status']=='PASS' and len(surface['pairs'])==pairs and sha(source)==expected
    images=[folder/f'{kind}_{v}.png' for v in (('assembled','gears','exploded') if kind=='accessory' else ('assembled','internals','armature'))]
    assert all(p.is_file() for p in images)
    assemblies.append({'assembly':kind,'source':str(source),'sha256':sha(source),'parts':count,'evaluated_triangles':tri,'reopen_audit':'PASS','selected_surface_pairs':pairs,'surface_status':'PASS','images_visually_reviewed':[{'path':str(p),'sha256':sha(p)} for p in images]})
journey=root/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
workshop=root/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_EngineWorkshop_Prototype.umap'
assert sha(journey)=='ef0b3dd952579566bd59efd38532f7b1238fc22dbedf2783c87b14290ee0fd1c'
assert sha(workshop)=='5dbefe8e97e357e8ae561046beff163e375298bf3e55140df87b599baca32a9b'
selections=[read(p)['packaged_build'] for p in [root/'tools/psvr2/.local/machine.json',root.parent/'seaplane-vr-playtest/tools/psvr2/.local/machine.json']]
assert selections==['D:\\SeaplaneVR-Builds\\home-bank-ledges-1\\archive\\Windows']*2
source_files=['author.py','geometry.py','accessory.py','accessory.json','accessory_layout.py','generator.py','generator.json','generator_layout.py','review.py']
record={'schema':'aircraft-accessory-generator-native-review-v1','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'result':'CONSTRUCTION_CHECKPOINT','whole_aircraft_complete':False,'assemblies':assemblies,'source_hashes':{f:sha(root/'scripts/aircraft/warbird'/f) for f in source_files},'corrections':['Lowered small-module review lighting and fixed clipped exploded frame.','Shortened generator coupling rear edge by 0.5 mm to clear round shaft shoulder; added analytic regression check.'],'limits':['Selected assembled-pose surface tests only; no full containment, removal-path or motion proof.','Generator winding fill/bindings, complete electrical and cooling installation unfinished.','Accessory induction/crank connection, real accessory mounting and whole-engine integration unfinished.','Full aircraft exterior/interiors, final materials/UVs and Unreal integration unfinished.'],'preserved':{'journey_map_sha256':sha(journey),'workshop_map_sha256':sha(workshop),'normal_main_and_playtest':selections,'repair_build':'D:/SeaplaneVR-Builds/repair-prototype-2/archive/Windows'}}
(out/'accessory-generator-native-review.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
state=root/'docs/goals/AIRCRAFT-AAA-STATE.md'
old=state.read_text(encoding='utf-8')
tail=old[old.index('## Latest user direction — rough repair first'):]
head='''# Aircraft AAA — current state

PROGRESS, 25 September 2026. Finite accessory/generator Blender review batch
finished; full aircraft objective remains unmet. Native ownership explicitly
RELEASED after saved/reopened source checks and closure of owned Blender15896.
Fresh native/build process survey is empty. No Unreal/package mutations occurred.
Environment H223 map and workshop map hashes are unchanged. Normal main and
playtest launchers remain on home-bank-ledges-1; separate repair launchers still
select repair-prototype-2. Receipt: accessory-generator-native-release.json under
artifacts/aircraft/warbird-v001. Prior blocked/handoff entries are historical.

## Reviewed construction additions

- Accessory02: 111 separate parts, 276,544 evaluated triangles. Generic solids,
  identities, service graph and assembled transforms PASS after reopening; all
  40 selected surface pairs PASS. Assembled/gears/exploded images inspected.
  Lowered overbright review lighting and fixed the clipped exploded-view framing.
  Separate rear casting/cover, gears, keyed shafts, bushes and fasteners are built.
  Four transit covers explicitly protect unfinished accessory installations.
- Generator02: 188 separate parts, 154,768 evaluated triangles. Generic audit and
  all 439 selected surface pairs PASS after reopening. Assembled/internals/armature
  images inspected. Native01 found coupling/round-shaft shoulder interference;
  shortening the coupling rear edge 0.5 mm fixes it, leaving 0.3 mm nominal room.
  Layout07 includes a new shoulder check and passes. Winding route07 also passes.
  Separate yoke/end frames, field packs, 24 continuous two-turn lap coils, insulated
  slots, commutator, brushes, bearings and coupling are present.

Sources, source hashes, image hashes and exact review limits:
`artifacts/aircraft/warbird-v001/accessory-generator-native-review.json`.
Construction notes: docs/reference/aircraft-warbird/ACCESSORY-CONSTRUCTION.md and
GENERATOR-CONSTRUCTION.md. These supersede the prior offline-only checkpoints.

## Next unfinished work

The source modules remain standalone. Generator end turns are sparse construction
routes; production winding fill/bindings, field interconnects, brush/output bus,
cooling duct and regulator are unfinished. Accessory induction chamber, crank/input
connection, starter, oil equipment, seals and integrated accessory mounting remain
unfinished. Selected assembled surface tests do not prove containment or complete
removal/motion clearance. Full-aircraft exterior/interior, finishing and Unreal
integration are still required by AIRCRAFT-AAA-GOAL.md.

Next native batch, after reacquiring ownership: complete/install the accessory
connections and induction/oil equipment, then integrate these reviewed sources with
engine03/magneto02 in a fresh engine candidate. Preserve earlier sources and the
playable repair prototype. Do not repeatedly polish a small finished module while
leaving required engine/aircraft systems unbuilt. Physical repair-playtest feedback
can guide the next gameplay iteration; it does not block independent source work.

'''
state.write_text(head+tail,encoding='utf-8')
print(json.dumps({'review_receipt':str(out/'accessory-generator-native-review.json'),'sources_verified':len(assemblies),'maps_and_launchers_preserved':True}))
