float2 d=P.xy-float2(234000,312000);
float2 q=float2(.8*d.x-.6*d.y,.6*d.x+.8*d.y)*.01;
float region=smoothstep(5,11,q.x)*(1-smoothstep(39,48,q.x))*smoothstep(58,68,q.y)*(1-smoothstep(125,138,q.y));
float depth=max(-P.z,0);region*=smoothstep(25,30,depth)*(1-smoothstep(1600,2100,depth));
region*=saturate(Mask);
float variation=sin(q.x*.43+sin(q.y*.31))*.035+sin(q.y*.83-q.x*.24)*.02;
float sediment=smoothstep(0.3,0.82,N.z+variation)*smoothstep(100,380,depth);
return lerp(saturate(Original),sediment,region);
