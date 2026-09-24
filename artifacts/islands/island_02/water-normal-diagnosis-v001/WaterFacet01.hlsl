struct Waves {
float h(float2 p){float3 q=frac(float3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return frac((q.x+q.y)*q.z);}
float3 noise(float2 p){
 float2 i=floor(p),f=frac(p),u=f*f*(3-2*f),du=6*f*(1-f);
 float a=h(i),b=h(i+float2(1,0)),c=h(i+float2(0,1)),d=h(i+1);
 return float3(lerp(lerp(a,b,u.x),lerp(c,d,u.x),u.y),du.x*lerp(b-a,d-c,u.y),du.y*lerp(c-a,d-b,u.x));
}
float2 gradient(float2 P,float T,float2 d,float wavelength,float slope,float speed,float offset){
 float k=6.28318530718/wavelength;
 float3 warp=noise(P/(wavelength*1.25)+float2(offset*3.7,offset*8.1)+T*.008);
 float phase=dot(P,d)*k-T*speed*k+3.2*(warp.x-.5)+offset;
 float packet=.25+.75*noise(P/(wavelength*3.6)+float2(offset*8.9,offset*5.1)+T*.011).x;
 float footprint=length(float2(ddx(phase),ddy(phase)));
 float filter=1-smoothstep(.8,2.8,footprint);
 return (d+warp.yz*(3.2/(6.28318530718*1.25)))*cos(phase)*slope*packet*filter;
}
};Waves waves;
float region=1-smoothstep(24000,32000,length(P.xy-float2(243669.6,324892.8)));
float3 localN=float3(0,0,1);
[branch] if(region>0) {
 float2 q=P.xy-float2(243669.6,324892.8);
 float2 local=float2(.8*q.x-.6*q.y,.6*q.x+.8*q.y);
 float shelter=1-smoothstep(.75,1.15,length(local/float2(9500,10500)));
 float2 g=float2(0,0);
 g+=waves.gradient(q,T,float2(.8,-.6),lerp(190,360,shelter),lerp(0.075,0.035,shelter),lerp(38,35,shelter),1.3);
 g+=waves.gradient(q,T,float2(.342,.9397),lerp(137,190,shelter),lerp(0.06,0.026,shelter),lerp(32,28,shelter),4.7);
 g+=waves.gradient(q,T,float2(.9397,.342),lerp(91,110,shelter),lerp(0.055,0.019,shelter),lerp(26,23,shelter),2.1);
 g+=waves.gradient(q,T,float2(-.7071,.7071),lerp(64,70,shelter),lerp(0.045,0.012,shelter),lerp(22,19,shelter),5.8);
 g+=waves.gradient(q,T,float2(.2588,.9659),lerp(43,43,shelter),lerp(0.035,0.006,shelter),lerp(18,17,shelter),3.4);
 g+=waves.gradient(q,T,float2(.7071,-.7071),lerp(29,29,shelter),lerp(0.025,0.003,shelter),lerp(15,15,shelter),7.2);
 // Resolved fine lagoon facets share the surface/reflection/sun normal.
 g+=waves.gradient(q,T,float2(0.927183854567,0.374606593416),9,0.032,18,1.1)*shelter;
 g+=waves.gradient(q,T,float2(0.224951054344,0.974370064785),14,0.0256,23,5.2)*shelter;
 g+=waves.gradient(q,T,float2(-0.754709580223,0.656059028991),21,0.0192,28,8.6)*shelter;
 localN=normalize(float3(N.xy/max(N.z,.1)*lerp(.08,.035,shelter)+g*lerp(1.5,1.4,shelter)*smoothstep(12,lerp(90,180,shelter),D.x)*(1-saturate(F)),1));
 [branch] if(region>=1) return localN;
}
float2 gradient=float2(0,0);
gradient+=waves.gradient(P.xy,T,float2(0.9396926207859084,0.3420201433256687),88,0.085,39.36,0);
gradient+=waves.gradient(P.xy,T,float2(0.25881904510252074,0.9659258262890683),67,0.075,31.98,1.7);
gradient+=waves.gradient(P.xy,T,float2(-0.7071067811865475,0.7071067811865476),51,0.06,25.42,4.1);
gradient+=waves.gradient(P.xy,T,float2(0.7071067811865476,-0.7071067811865476),39,0.045,22.96,2.3);
gradient+=waves.gradient(P.xy,T,float2(0.984807753012208,0.17364817766693033),27,0.032,19.68,5.7);
gradient+=waves.gradient(P.xy,T,float2(-0.1736481776669303,0.984807753012208),21,0.022,15.58,7.9);
float shallow=smoothstep(12,90,D.x);
float3 originalN=normalize(float3(N.xy/max(N.z,.1)*0.55+gradient*shallow*(1-saturate(F)),1));
[branch] if(region<=0) return originalN;
return normalize(lerp(originalN,localN,region));
