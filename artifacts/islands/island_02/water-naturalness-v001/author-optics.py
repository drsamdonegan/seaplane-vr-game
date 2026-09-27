"""Continuous deep-water optical field over the home shelf; clear contact retained."""
from pathlib import Path
import json
H=Path(__file__).parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
g=read(H/'graphs-before.json')['GEN_Sea']['graph']
nodes={n['node'].split(':')[-1]:n for n in g['nodes']}
depth=nodes['MaterialExpressionCustom_16']['properties']['code']
depth=depth.replace('return lerp(D,stable,smoothstep(0,.02,edge));','''// The offshore column is continuous across overlapping seabed partitions.
// Retain actual intersections for rocks, hulls and the shallow shoreline.
float homeRadius=length((P.xy-float2(0,-9500))/float2(14000,24000));
float exterior=smoothstep(.82,1.04,homeRadius);
float continuous=exterior*smoothstep(550,850,depth)*smoothstep(80,160,D.x);
stable=lerp(stable,float2(depth,depth/cosine),continuous);
return lerp(D,stable,smoothstep(0,.02,edge));''')
opacity=nodes['MaterialExpressionCustom_21']['properties']['code']
old='return lerp(before,homeOpacity,home);'
assert old in opacity
opacity=opacity.replace(old,'''// Clear shelf water grades into an opaque deep-water volume before mesh joins
// can reveal a different far seabed. This mask excludes the enclosed lagoon.
float homeRadius=length((hp-float2(0,-9500))/float2(14000,24000));
float exterior=smoothstep(.82,1.04,homeRadius)*(1-smoothstep(45000,65000,length(hp-float2(0,-9500))));
float extinction=exterior*smoothstep(650,1000,D.x);
return lerp(lerp(before,homeOpacity,home),1,extinction);''')
(H/'home-column.hlsl').write_text(depth,encoding='utf-8')
(H/'home-extinction.hlsl').write_text(opacity,encoding='utf-8')
p=H/'trials.json';trials=read(p)
trials['continuous']=dict(purpose='Continuous home exterior column and graded deep-water extinction; original enclosed lagoons and foreground contact retained.',changes={**trials['waves']['changes'],'MaterialExpressionCustom_16':depth,'MaterialExpressionCustom_21':opacity})
p.write_text(json.dumps(trials,indent=2)+'\n')
print('Authored continuous exterior optical candidate.')
