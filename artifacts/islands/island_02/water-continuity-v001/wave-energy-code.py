"""Approximate filtered-out destination wave-slope variance for the offline cube lookup."""
def patch(original):
 old='float3 reflected=TextureCubeSampleLevel(Cube,CubeSampler,direction,rough*7).rgb;'
 assert original.count(old)==1
 return original.replace(old,'''// The normal shader removes waves whose phase cannot be resolved by this pixel.
// Their mean slope is zero, but their variance still broadens reflected light.
float2 dx=ddx(P.xy),dy=ddy(P.xy);
float2 d0=float2(.8,-.6),d1=float2(.342,.9397),d2=float2(.9397,.342);
float2 d3=float2(-.7071,.7071),d4=float2(.2588,.9659),d5=float2(.7071,-.7071);
float f0p=length(float2(dot(dx,d0),dot(dy,d0)))*(6.28318530718/190);
float f1p=length(float2(dot(dx,d1),dot(dy,d1)))*(6.28318530718/137);
float f2p=length(float2(dot(dx,d2),dot(dy,d2)))*(6.28318530718/91);
float f3p=length(float2(dot(dx,d3),dot(dy,d3)))*(6.28318530718/64);
float f4p=length(float2(dot(dx,d4),dot(dy,d4)))*(6.28318530718/43);
float f5p=length(float2(dot(dx,d5),dot(dy,d5)))*(6.28318530718/29);
float3 filterA=1-smoothstep(.8,2.8,float3(f0p,f1p,f2p));
float3 filterB=1-smoothstep(.8,2.8,float3(f3p,f4p,f5p));
float lost=dot(1-filterA*filterA,float3(.075*.075,.060*.060,.055*.055))
          +dot(1-filterB*filterB,float3(.045*.045,.035*.035,.025*.025));
// 1.5 wave scale, .72 final normal scale, .625 mean packet amplitude, half cosine energy.
float variance=lost*(1.5*.72*.625)*(1.5*.72*.625)*.5;
float angularWidth=2*sqrt(max(variance,0));
float waveMip=log2(max(angularWidth*(1024.0/1.57079632679),1.0));
float mip=clamp(max(rough*7,waveMip),0,10);
float3 reflected=TextureCubeSampleLevel(Cube,CubeSampler,direction,mip).rgb;''')
