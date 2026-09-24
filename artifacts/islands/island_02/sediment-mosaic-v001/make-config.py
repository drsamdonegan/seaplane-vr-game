from pathlib import Path
import json
H=Path(__file__).parent;materials=json.loads((H/'materials.json').read_text())
code='''struct Field {
float h(float2 p){return frac(sin(dot(p,float2(127.1,311.7)))*43758.5453);}
float n(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+1),f.x),f.y);}
};Field field;
float2 bedW=P.xy-float2(234000,312000);
float2 bedLocal=float2(.8*bedW.x-.6*bedW.y,.6*bedW.x+.8*bedW.y);
float2 bedWarp=float2(field.n(bedLocal/1500+float2(17,3)),field.n(bedLocal/1100+float2(5,41)))-.5;
float2 bedQ=bedLocal+bedWarp*560;
// Broad deposits contain a finer broken mosaic of gravel, with washed sand between.
float deposit=.58*field.n(bedQ/1100)+.28*field.n(bedQ/320)+.14*field.n(bedQ/65);
float gravel=smoothstep(.43,.68,deposit);
float fragments=smoothstep(.24,.70,.7*field.n(bedQ/95)+.3*field.n(bedQ/27));
float mixWeight=.025+.94*gravel*(.23+.77*fragments);
// Preserve dry and steep surfaces and the established deep-water return.
float influence=smoothstep(.62,.88,N.z)*smoothstep(12,80,-P.z)*(1-smoothstep(700,1050,-P.z));
return lerp(1,mixWeight,influence);
'''
rows={}
for src,m in materials.items():
 nodes=[n for n in m['graph']['nodes'] if 'bedField' in n.get('properties',{}).get('code','')];assert len(nodes)==1
 n=nodes[0];rows[src]=dict(parent=m['parent'],signature=m['signature'],nodes=[dict(node=n['node'].split(':')[-1],before=n['properties']['code'],after=code)])
config=dict(name='Sediment01',purpose='Coherent fine-sand and broken gravel deposits on the gentle submerged shelf; dry/steep/deep and cliff branches preserved.',materials=rows)
(H/'config.json').write_text(json.dumps(config,indent=2)+'\n');print('Two inspected weight-node changes prepared')
