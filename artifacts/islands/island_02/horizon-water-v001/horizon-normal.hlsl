// Filter normal detail when its world footprint exceeds resolved wave scales.
float footprint=max(length(ddx(P.xy)),length(ddy(P.xy)));
float horizonDetail=1-smoothstep(150.0,600.0,footprint);
[branch] if(horizonDetail<=0)return float3(0,0,1);
float phase=D.x/65.0+T/6.5+0.13*sin(P.x/230+sin(P.y/310));
float shore=smoothstep(0,3,D.x)*(1-smoothstep(25,100,D.x));

// Reconstruct the local shore direction from screen derivatives of world position.
float2 x=ddx(P.xy),y=ddy(P.xy);float det=x.x*y.y-x.y*y.x;
float safeDet=abs(det)>1e-7?det:(det<0?-1e-7:1e-7);
float2 slope=float2(ddx(D.x)*y.y-ddy(D.x)*x.y,ddy(D.x)*x.x-ddx(D.x)*y.x)/safeDet;
float2 direction=slope/max(length(slope),.0001);
float filter=1-smoothstep(.15,.45,length(float2(ddx(phase),ddy(phase))));
float rolling=sin(phase*6.28318530718)*0.075*shore*filter;
float region=1-smoothstep(24000,32000,length(P.xy-float2(243669.6,324892.8)));return normalize(float3((N.xy/max(N.z,.1)+direction*rolling*(1-saturate(F)))*lerp(1,.72,region)*horizonDetail,1));
