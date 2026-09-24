struct Noise {float h(float3 p){return frac(sin(dot(p,float3(127.1,311.7,74.7)))*43758.5453);} float n(float3 p){float3 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(lerp(h(i),h(i+float3(1,0,0)),f.x),lerp(h(i+float3(0,1,0)),h(i+float3(1,1,0)),f.x),f.y),lerp(lerp(h(i+float3(0,0,1)),h(i+float3(1,0,1)),f.x),lerp(h(i+float3(0,1,1)),h(i+1),f.x),f.y),f.z);}};Noise v;
// P is existing tent-local centimetres. Metre-scale bleaching, rain tracks and
// dirt at the hem are distinct from the separately filtered fibre normal.
float cloud=v.n(P/46+float3(2,7,3));
float grain=v.n(P/5.5+float3(17,1,8));
float streak=v.n(float3(P.y*.12,P.z*.007,abs(P.x)*.006));
float edgeNoise=v.n(float3(P.x*.07,P.y*.07,3));
float hem=1-smoothstep(1+edgeNoise*7,19+edgeNoise*12,P.z);
float bleach=smoothstep(.22,.82,cloud)*.48;
float3 cloth=lerp(float3(.42,.335,.215),float3(.54,.465,.325),bleach*.45);
cloth*=.94+.10*grain-.15*pow(saturate(streak),3);
cloth=lerp(cloth,float3(.235,.169,.088),hem*.53);
return cloth;
