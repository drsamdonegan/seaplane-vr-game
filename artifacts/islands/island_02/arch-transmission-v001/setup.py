"""Prepare bounded entrance transmission controls from the preserved water graph."""
from pathlib import Path
import json,subprocess,hashlib
H=Path(__file__).parent;R=H.parents[3];OLD=H.with_name('reflection-parallax-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(OLD/'baseline.json');b['parent']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();b['previous_turn']='AAA171 progress; preserved cubemap/parallax diagnostic result'
for name in ('NoLagoonReflection01','Unprojected01'):b['pins'].update(read(OLD/(name+'.json'))['packages'])
for path,digest in b['pins'].items():assert sha(R/path)==digest,path
write(H/'baseline.json',b)
(H/'views.json').write_bytes((OLD/'views.json').read_bytes())
q=read(H.with_name('water-normal-diagnosis-v001')/'WaterFacet01.json')
codes={n['node'].split(':')[-1]:n['properties']['code'] for n in q['graph']['nodes'] if 'code' in n['properties']}
mask='float test=(1-smoothstep(4500,6500,abs(local.x)))*smoothstep(-2000,0,local.y)*(1-smoothstep(15500,18500,local.y));'
c22=codes['MaterialExpressionCustom_22'];needle='return lerp(original,optical,sharedWeight);';assert c22.count(needle)==1
c34=codes['MaterialExpressionCustom_34'];needle34='return lerp(Old,Volume*lerp(.28,1,visibility),entrance);';assert c34.count(needle34)==1
opaque=c22.replace(needle,mask+'return lerp(lerp(original,optical,sharedWeight),1,test);')
no_volume=c34.replace('float entrance=',mask+'\nfloat entrance=').replace('if(entrance<=0)return Old;','if(entrance<=0)return Old*(1-test);').replace(needle34,'return lerp(Old,Volume*lerp(.28,1,visibility),entrance)*(1-test);')
cases={
 'OpaqueLocal01':dict(changes={'MaterialExpressionCustom_22':opaque},scope='Diagnostic only: opacity forced to one inside entrance-local mask. All other code, graph inputs, textures and parameters exact.'),
 'NoVolumeLocal01':dict(changes={'MaterialExpressionCustom_34':no_volume},scope='Diagnostic only: Custom34 volume radiance zero inside entrance-local mask. Downstream reflection/direct sunlight, opacity, normals and graph inputs exact.')}
write(H/'cases.json',cases)
t=(OLD/'native-pilot.py').read_text()
t=t.replace('_island02_reflection_parallax1','_island02_arch_transmission1').replace('ReflectionParallax_V1Trial','ArchTransmission_V1Trial').replace('aaa171-reflection-parallax-native-','aaa172-arch-transmission-native-')
t=t.replace("original=read(Q/'WaterFacet01.json')","original=read(Q/'WaterFacet01.json');cases=read(H/'cases.json')")
t=t.replace("assert name in ('NoLagoonReflection01','Unprojected01')","assert name in cases")
start=t.index("    before=nodes['MaterialExpressionCustom_27']")
end=t.index('    expected=',start)
t=t[:start]+"    changes=cases[name]['changes']\n"+t[end:]
start=t.index("scope='NoLagoonReflection01 removes")
end=t.index("\n    N.write",start)
t=t[:start]+"scope=cases[name]['scope'])"+t[end:]
t=t.replace("assert name in ('NoLagoonReflection01','Unprojected01','WaterHidden','ApronHidden')","assert name in cases")
(H/'native-pilot.py').write_text(t)
t=(OLD/'capture.py').read_text().replace('aaa171-parallax','aaa172-transmission').replace('REFLECTION_PARALLAX1_','ARCH_TRANSMISSION1_').replace("['NoLagoonReflection01','Unprojected01']","['OpaqueLocal01','NoVolumeLocal01']").replace("['Original','NoLagoonReflection01','Unprojected01']","['Original','OpaqueLocal01','NoVolumeLocal01']").replace('NINE_SETTLED_PARALLAX_DIAGNOSTIC_COMPARISONS','NINE_SETTLED_TRANSMISSION_DIAGNOSTIC_COMPARISONS')
(H/'capture.py').write_text(t)
p=R/'scripts/game/new_island_rock_patch_native.py';raw=p.read_bytes();needle=b"    if mode.startswith('REFLECTION_PARALLAX1_'):";assert raw.count(needle)==1
raw=raw.replace(needle,b"    if mode.startswith('ARCH_TRANSMISSION1_'):\n        sub='arch-transmission-v001';mode=mode.removeprefix('ARCH_TRANSMISSION1_')\n    elif mode.startswith('REFLECTION_PARALLAX1_'):")
p.write_bytes(raw)
p=R/'.gitattributes';t=p.read_text();t+='\nartifacts/islands/island_02/arch-transmission-v001/** -text whitespace=cr-at-eol\nartifacts/islands/island_02/arch-transmission-v001/*.png filter=lfs diff=lfs merge=lfs -text\nartifacts/islands/island_02/arch-transmission-v001/*.zip filter=lfs diff=lfs merge=lfs -text\n';p.write_text(t)
state=dict(stage='AAA172 transmission isolation prepared; no editor owner yet',previous_goal_turn='progress',this_goal_turn='in_progress',canonical='arch-delivery-v001',goal_status='active',whole_goal_accepted=False,next='Open fresh native canonical world; compile two unassigned controls; inspect all nine originals and preserve source.')
write(H/'STATE.json',state)
p=R/'docs/goals/GAME-STATE.md';t=p.read_text(encoding='utf-8');a=t.index('**AAA171 -');t=t[:a]+'''**AAA172 WIP - bounded entrance transmission isolation.**
H172=artifacts/islands/island_02/arch-transmission-v001; parent44b073eb.
Current canonical H170 and playable unchanged. Fresh native inspection, then
local full-opacity versus zero-volume controls; never promote these controls.
Preserve flowing cliff light, accepted geometry, clear shallows and home water.
Read H171 REVIEW and H172 STATE before continuing. No owner yet.
Storage: ShoreGrade_V1Trial moved byte-identically to D junction (receipt in H172).

'''+t[a:];p.write_text(t,encoding='utf-8')
print('Prepared two local controls; original water graph and production packages preserved.')
