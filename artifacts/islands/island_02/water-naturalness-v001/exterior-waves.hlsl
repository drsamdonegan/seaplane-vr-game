// Exterior-only wave groups: each spatial frequency is filtered independently.
float2 seaQ=P.xy-float2(243669.6,324892.8);
float2 seaLocal=float2(.8*seaQ.x-.6*seaQ.y,.6*seaQ.x+.8*seaQ.y);
float2 homeQ=P.xy-float2(0,-9500);
float homeSea=smoothstep(1.05,1.35,length(homeQ/float2(14000,24000)));
float seaMask=homeSea*smoothstep(1.12,1.45,length(seaLocal/float2(9500,10500)));
struct Waves {
float h(float2 p){float3 q=frac(float3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return frac((q.x+q.y)*q.z);}
float3 noise(float2 p){
 float2 i=floor(p),f=frac(p),u=f*f*(3-2*f),du=6*f*(1-f);
 float a=h(i),b=h(i+float2(1,0)),c=h(i+float2(0,1)),d=h(i+1);
 return float3(lerp(lerp(a,b,u.x),lerp(c,d,u.x),u.y),du.x*lerp(b-a,d-c,u.y),du.y*lerp(c-a,d-b,u.x));
}
float2 gradient(float2 P,float T,float2 d,float wavelength,float slope,float speed,float offset){
 float k=6.28318530718/wavelength;
 float3 warp=noise(P/(wavelength*0.85)+float2(offset*3.7,offset*8.1)+T*.008);
 float3 warp2=noise(P/(wavelength*2.7)+float2(offset*9.3,offset*2.7)-T*.005);
 float phase=dot(P,d)*k-T*speed*k+5.2*(warp.x-.5)+2.7*(warp2.x-.5)+offset;
 float envelope=smoothstep(0.12,0.86,noise(P/(wavelength*2.8)+float2(offset*8.9,offset*5.1)+T*.011).x);
 float packet=0.15+(1-0.15)*envelope;
 float footprint=length(float2(ddx(phase),ddy(phase)));
 float filter=1-smoothstep(.8,2.8,footprint);
 return (d+warp.yz*(5.2/(6.28318530718*0.85))+warp2.yz*(2.7/(6.28318530718*2.7)))*cos(phase)*slope*packet*filter;
}
};Waves waves;
float2 macroSlope=float2(0,0);
[branch] if(seaMask>0) {
 macroSlope+=waves.gradient(seaQ,T,float2(0.939692620786,0.342020143326),180,0.035,48,1.3);
 macroSlope+=waves.gradient(seaQ,T,float2(0.743144825477,-0.669130606359),330,0.075,66,4.7);
 macroSlope+=waves.gradient(seaQ,T,float2(-0.342020143326,0.939692620786),570,0.06,82,2.1);
 macroSlope+=waves.gradient(seaQ,T,float2(0.422618261741,0.906307787037),950,0.045,110,5.8);
 macroSlope+=waves.gradient(seaQ,T,float2(0.965925826289,-0.258819045103),1550,0.027,143,3.4);
 macroSlope+=waves.gradient(seaQ,T,float2(-0.848048096156,0.529919264233),2600,0.014,181,7.2);
 macroSlope*=seaMask*smoothstep(100,500,D.x)*(1-saturate(F));
}
// Filter normal detail when its world footprint exceeds resolved wave scales.
float footprint=max(length(ddx(P.xy)),length(ddy(P.xy)));
float horizonDetail=1-smoothstep(150.0,600.0,footprint);
[branch] if(horizonDetail<=0)return normalize(float3(macroSlope,1));
float phase=D.x/65.0+T/6.5+0.13*sin(P.x/230+sin(P.y/310));
float shore=smoothstep(0,3,D.x)*(1-smoothstep(25,100,D.x));

// Reconstruct the local shore direction from screen derivatives of world position.
float2 x=ddx(P.xy),y=ddy(P.xy);float det=x.x*y.y-x.y*y.x;
float safeDet=abs(det)>1e-7?det:(det<0?-1e-7:1e-7);
float2 slope=float2(ddx(D.x)*y.y-ddy(D.x)*x.y,ddy(D.x)*x.x-ddx(D.x)*y.x)/safeDet;
float2 direction=slope/max(length(slope),.0001);
float filter=1-smoothstep(.15,.45,length(float2(ddx(phase),ddy(phase))));
float rolling=sin(phase*6.28318530718)*0.075*shore*filter;
float region=1-smoothstep(24000,32000,length(P.xy-float2(243669.6,324892.8)));return normalize(float3((N.xy/max(N.z,.1)+direction*rolling*(1-saturate(F)))*lerp(1,.72,region)*horizonDetail+macroSlope,1));
