"""Build an exterior-wave candidate from the freshly inspected native graph."""
from pathlib import Path
import json,math
H=Path(__file__).parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
c=read(H/'water-config.json');g=read(H/'graphs-before.json')['GEN_Sea']['graph']
nodes={n['node'].split(':')[-1]:n for n in g['nodes']};base=nodes['MaterialExpressionCustom_17']['properties']['code'];code=base
old='float seaMask=smoothstep(1.12,1.45,length(seaLocal/float2(9500,10500)))*(1-smoothstep(180000,300000,length(seaQ)));'
new=('float2 homeQ=P.xy-float2(%s,%s);\n'%tuple(c['home_centre_cm'])+
     'float homeSea=smoothstep(%s,%s,length(homeQ/float2(%s,%s)));\n'%(*c['home_shelter_fade'],*c['home_shelter_radii_cm'])+
     'float seaMask=homeSea*smoothstep(%s,%s,length(seaLocal/float2(9500,10500)));'%tuple(c['small_shelter_fade']))
assert old in code;code=code.replace(old,new)
a=code.index(' float3 warp=noise(');b=code.index('\n float footprint=',a)
code=code[:a]+f''' float3 warp=noise(P/(wavelength*{c['warp_scale']})+float2(offset*3.7,offset*8.1)+T*.008);
 float3 warp2=noise(P/(wavelength*{c['secondary_warp_scale']})+float2(offset*9.3,offset*2.7)-T*.005);
 float phase=dot(P,d)*k-T*speed*k+{c['warp_strength']}*(warp.x-.5)+{c['secondary_warp_strength']}*(warp2.x-.5)+offset;
 float envelope=smoothstep({c['packet_fade'][0]},{c['packet_fade'][1]},noise(P/(wavelength*{c['packet_scale']})+float2(offset*8.9,offset*5.1)+T*.011).x);
 float packet={c['packet_floor']}+(1-{c['packet_floor']})*envelope;'''+code[b:]
old='(d+warp.yz*(3.2/(6.28318530718*1.25)))';new=f"(d+warp.yz*({c['warp_strength']}/(6.28318530718*{c['warp_scale']}))+warp2.yz*({c['secondary_warp_strength']}/(6.28318530718*{c['secondary_warp_scale']})))";assert old in code;code=code.replace(old,new)
a=code.index(' macroSlope+=');b=code.index(' macroSlope*=',a)
families=''
for wave in c['waves']:
 angle=math.radians(wave['direction_degrees']);families+=' macroSlope+=waves.gradient(seaQ,T,float2(%.12f,%.12f),%s,%s,%s,%s);\n'%(math.cos(angle),math.sin(angle),wave['wavelength_cm'],wave['slope'],wave['speed_cm_s'],wave['phase'])
code=code[:a]+families+code[b:]
# The entire sheltered shore/lagoon tail stays byte-identical.
tail='// Filter normal detail when its world footprint exceeds resolved wave scales.'
assert code[code.index(tail):]==base[base.index(tail):]
(H/'exterior-waves.hlsl').write_text(code,encoding='utf-8')
p=H/'trials.json';d=read(p);d['waves']=dict(purpose='Irregular crossing wave packets shared by both exterior seas; original lagoon/shore contribution retained.',changes={'MaterialExpressionCustom_17':code});p.write_text(json.dumps(d,indent=2)+'\n')
print('Authored six exterior wave families with both lagoon shelters retained.')
