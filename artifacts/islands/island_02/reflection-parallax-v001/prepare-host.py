"""Prepare the bounded parallax diagnostic from the previously verified native harness."""
from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('arch-delivery-v001');Q=H.with_name('shore-edge-diagnosis-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(P/'baseline.json');s=read(P/'production-manifest.json');assert s['package_pending'] is False
pins={**b['unrelated'],**s['packages']}
pins.update({q['path']:q['sha256'] for q in b['external_files']})
pins.update({'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap':s['map_sha256'],'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset':s['built_data_sha256']})
for p,d in pins.items():assert sha(R/p)==d,p
selectors=read(P/'launcher-selection.json')['selectors']
for row in selectors:assert sha(Path(row['config']))==row['after_sha256']
assert sha(Path(s['package']))==s['package_sha256'];assert sha(Path(s['source']['source']))==s['source']['sha256']
(H/'baseline.json').write_text(json.dumps(dict(parent=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip(),pins=pins,selectors=selectors,saved=s,prior_turn='progress'),indent=2)+'\n')
code=(Q/'native-pilot.py').read_text()
for old,new in [('water-facet-delivery-v001','arch-delivery-v001'),('_island02_shore_edge_diag1','_island02_reflection_parallax1'),('ShoreEdgeDiagnosis_V1Trial','ReflectionParallax_V1Trial'),('aaa163-shore-edge-native-1','aaa171-reflection-parallax-native-1'),('NoLocalRadiance01','NoLagoonReflection01'),('NoRefraction01','Unprojected01')]:code=code.replace(old,new)
old="changes={'MaterialExpressionCustom_27':'return E;','MaterialExpressionCustom_30':'return E;'} if name=='NoLagoonReflection01' else {'MaterialExpressionCustom_10':'return 1.0;'}"
new="""before=nodes['MaterialExpressionCustom_27'].get_editor_property('code')
    needle='return E+(reflected*brdf+direct)*M;' if name=='NoLagoonReflection01' else 'direction=normalize(lerp(R,direction,1-smoothstep(.95,1.25,length(q.xy))));'
    replacement='return E+direct*M;' if name=='NoLagoonReflection01' else 'direction=R;'
    assert before.count(needle)==1
    changes={'MaterialExpressionCustom_27':before.replace(needle,replacement)}"""
assert old in code;code=code.replace(old,new)
code=code.replace('NoLagoonReflection01 removes local lagoon and exterior cubemap additions plus the local direct sun lobe; underlying water volume colour remains. Unprojected01 sets neutral PNO refraction1. Neither is an art candidate.','NoLagoonReflection01 removes only the lagoon cubemap term while preserving direct sunlight, exterior reflection, depth, opacity and normals. Unprojected01 uses the raw reflected ray instead of the ellipsoid parallax direction. Both are diagnostic controls, not accepted art.')
# The original text uses names without the01 suffix in its scope; replace it explicitly.
code=code.replace('NoLocalRadiance removes local lagoon and exterior cubemap additions plus the local direct sun lobe; underlying water volume colour remains. NoRefraction sets neutral PNO refraction1. Neither is an art candidate.','NoLagoonReflection01 removes only lagoon cubemap radiance. Unprojected01 changes only its sample direction to the raw reflected ray. Both preserve direct sunlight, exterior reflection, depth, opacity, normals and all other graph inputs. Diagnostic controls, not accepted art.')
(H/'native-pilot.py').write_text(code)
capture=(Q/'capture.py').read_text().replace('aaa163-edge','aaa171-parallax').replace('SHORE_EDGE_DIAG1_','REFLECTION_PARALLAX1_').replace('NoLocalRadiance01','NoLagoonReflection01').replace('NoRefraction01','Unprojected01')
capture=capture.replace("['Original','NoLagoonReflection01','Unprojected01','WaterHidden']","['Original','NoLagoonReflection01','Unprojected01']").replace("['arch_mouth','arch_passage','beach_to_water']","['inside','frame20','down']").replace('TWELVE_SETTLED_DIAGNOSTIC_COMPARISONS','NINE_SETTLED_PARALLAX_DIAGNOSTIC_COMPARISONS')
(H/'capture.py').write_text(capture)
(H/'views.json').write_bytes((P/'views.json').read_bytes())
router=R/'scripts/game/new_island_rock_patch_native.py';raw=router.read_bytes();old=b"    if mode.startswith('ARCH_DELIVERY1_'):";assert raw.count(old)==1
router.write_bytes(raw.replace(old,b"    if mode.startswith('REFLECTION_PARALLAX1_'):\n        sub='reflection-parallax-v001';mode=mode.removeprefix('REFLECTION_PARALLAX1_')\n    elif mode.startswith('ARCH_DELIVERY1_'):"))
for p in (H/'native-pilot.py',H/'capture.py'):compile(p.read_text(),str(p),'exec')
print('H171 prepared; current source, map, packages, unrelated files and selectors verified.')
