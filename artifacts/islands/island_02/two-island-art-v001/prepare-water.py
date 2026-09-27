"""Adapt the smaller lagoon's accepted optics to actual home-island data."""
from pathlib import Path
import json,struct,zlib
H=Path(__file__).parent
d=json.loads((H/'materials-before.json').read_text());w=next(v for k,v in d.items() if 'Water01' in k)
nodes={n['node'].split(':')[-1]:n for n in w['graph']['nodes']}
get=lambda i:nodes['MaterialExpressionCustom_'+str(i)]['properties']['code']
home='(1-smoothstep(.75,1.12,length((P.xy-float2(0,-12000))/float2(11000,15500))))'
c={}
c[23]=get(23).replace('float water=region',f'region=max(region,{home});float water=region')
c[24]=get(24).replace('return lerp(original,optical,sharedWeight);',f'''float3 prior=lerp(original,optical,sharedWeight);
float home={home};
float homeVolume=smoothstep(10,110,D.x)*(1-exp(-max(D.y,0)/2000));
return prior+C*.62*homeVolume*home*(1-saturate(F));''')
c[25]=get(25).replace('return (1-smoothstep(.7,1.15,radius))',f'return max((1-smoothstep(.7,1.15,radius)),{home})')
c[27]=get(27)
c[27]=c[27].replace('float3 centre=float3(243669.6,324892.8,100);','float home='+home+';\nfloat3 centre=home>0?float3(0,-12000,100):float3(243669.6,324892.8,100);')
c[27]=c[27].replace('float3 radii=float3(7500,9500,8000);','if(home>0){localP=d;localR=R;}\nfloat3 radii=home>0?float3(10000,13000,8000):float3(7500,9500,8000);')
c[27]=c[27].replace('direction=normalize(lerp(R,direction', 'if(home>0)direction=normalize(hit);\ndirection=normalize(lerp(R,direction')
c[27]=c[27].replace('float3 reflected=TextureCubeSampleLevel(Cube,CubeSampler,direction,sampleMip).rgb;', '''float3 reflected;
// Share the existing sampler: both HDR cubes use the same filtered wrap state.
if(home>0)reflected=TextureCubeSampleLevel(HomeCube,CubeSampler,direction,sampleMip).rgb;
else reflected=TextureCubeSampleLevel(Cube,CubeSampler,direction,sampleMip).rgb;''')
c[27]=c[27].replace('float3 direct=float3(','''if(home>0){float2 homeUV=(P.xy-float2(-15000,-27000))/float2(30000,33000);visible=Texture2DSample(HomeSun,SunVisibilitySampler,homeUV).r;}
float3 direct=float3(''')
(H/'water-plan.json').write_text(json.dumps(dict(source_signature=w['signature'],changes={'MaterialExpressionCustom_'+str(k):v for k,v in c.items()}),indent=2))
# Linear scalar mask from measured scene rays, not an artistic painted texture.
a=json.loads((H/'home-sun-field.json').read_text());width=a['width'];height=a['height'];values=a['values']
def chunk(k,v):return struct.pack('>I',len(v))+k+v+struct.pack('>I',zlib.crc32(k+v)&0xffffffff)
raw=b''.join(b'\0'+bytes(values[i*width:(i+1)*width]) for i in range(height))
png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',width,height,8,0,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b'')
(H/'home-sun-field.png').write_bytes(png)
print('Home optics prepared; daylight rays blocked:',values.count(0),'/',len(values))
