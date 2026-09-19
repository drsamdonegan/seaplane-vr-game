from pathlib import Path
import json
H=Path(__file__).parent;materials=json.loads((H/'materials.json').read_text());changes={}
field='''
// Irregular sediment pockets at three spatial scales, in destination-local centimetres.
float2 bedW=P.xy-float2(234000,312000);
float2 bedLocal=float2(.8*bedW.x-.6*bedW.y,.6*bedW.x+.8*bedW.y);
float2 bedWarp=float2(field.n(bedLocal/1500+float2(17,3)),field.n(bedLocal/1100+float2(5,41)))-.5;
float2 bedQ=bedLocal+bedWarp*560;
float bedField=.62*field.n(bedQ/780)+.28*field.n(bedQ/245)+.10*field.n(bedQ/80);
float exposed=smoothstep(.40,.62,bedField);
float influence=smoothstep(.62,.88,N.z)*smoothstep(35,110,-P.z)*(1-smoothstep(700,1050,-P.z));
float rockWeight=lerp(1,lerp(.04,1,exposed),influence);
'''
for src,m in materials.items():
 nodes=m['graph']['nodes'];targets=[]
 for n in nodes:
  if n['class']!='MaterialExpressionCustom':continue
  code=n['properties']['code'];tail=None
  if n['properties'].get('description')=='Irregular submerged mineral beds':tail='return float2(smoothstep(.15,.85,patch)*wet*0.55,smoothstep(.2,.8,field.n(P.xy/530)));';newtail='return float2(smoothstep(.15,.85,patch)*wet*0.55*rockWeight,smoothstep(.2,.8,field.n(P.xy/530)));'
  elif n['properties'].get('description')=='Local submerged rock sediment transition' and n['input_pin_names']==['P']:tail='return area*upper*lower;';newtail='return area*upper*lower*rockWeight;'
  if tail:
   assert code.count(tail)==1;targets.append(dict(node=n['node'].split(':')[-1],before=code,after=code.replace(tail,field+newtail)))
 assert len(targets)==2
 changes[src]=dict(parent=m['parent'],signature=m['signature'],nodes=targets)
(H/'config.json').write_text(json.dumps(dict(name='Pattern01',purpose='Reveal coherent pale sand pockets between existing mineral beds; depth/slope preserve the dry shore and steep rock.',field=field,materials=changes),indent=2)+'\n')
