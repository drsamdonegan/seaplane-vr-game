// Exterior island02 only. All original foam preserved elsewhere.
float2 d=P.xy-float2(234000,312000);
float2 q=float2(.8*d.x-.6*d.y,.6*d.x+.8*d.y);
float radius=length((q-float2(0,16116))/float2(9000,8500));
float outer=smoothstep(1.22,1.42,radius)*(1-smoothstep(24000,32000,length(q-float2(0,16116))));
float channel=(1-smoothstep(1800,2600,abs(q.x)))*(1-smoothstep(9500,11500,q.y));
outer*=1-channel;
// Approximate distance from screen-space intersection depth and world derivatives.
float2 dx=ddx(P.xy),dy=ddy(P.xy);
float determinant=dx.x*dy.y-dx.y*dy.x;
float safeDet=abs(determinant)>1e-7?determinant:(determinant<0?-1e-7:1e-7);
float2 grad=float2(ddx(Raw.x)*dy.y-ddy(Raw.x)*dx.y,ddy(Raw.x)*dx.x-ddx(Raw.x)*dy.x)/safeDet;
float shoreDistance=max(Raw.x,0)/max(length(grad),.25);
float footprint=max(length(dx),length(dy));
float aa=clamp(footprint,2,35);
[branch] if(outer<=0 || Raw.x>5000)return Old;
struct Field {
 float hash(float2 p){float3 q=frac(float3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return frac((q.x+q.y)*q.z);}
 float noise(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(hash(i),hash(i+float2(1,0)),f.x),lerp(hash(i+float2(0,1)),hash(i+1),f.x),f.y);}
};Field field;
float phase=T/7.5+field.noise(P.xy/580)*.55;
float surge=.5+.5*sin(phase*6.28318530718);
float front=35+surge*125;
float crest=1-smoothstep(16,38+aa,abs(shoreDistance-front));
float trail=(1-smoothstep(front+35,front+130,shoreDistance))*.11;
float contact=smoothstep(0,8,shoreDistance)*(1-smoothstep(210,320,shoreDistance));
float patches=smoothstep(.24,.62,field.noise(P.xy/260+float2(T*.012,-T*.007)));
float2 uv=P.xy/180+float2(T*.018,T*.009);
float lace=Texture2DSampleGrad(Froth,FrothSampler,uv,ddx(uv),ddy(uv)).r;
lace=lerp(lace,.38,smoothstep(25,90,footprint));
float foam=outer*contact*patches*(crest*.68+trail)*(.38+.62*lace);
return max(Old,saturate(foam));
