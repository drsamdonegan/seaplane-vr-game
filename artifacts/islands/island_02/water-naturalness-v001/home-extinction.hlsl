float edge=min(min(UV.x,UV.y),min(1-UV.x,1-UV.y));float region=smoothstep(0,0.12,edge)*(1-smoothstep(1800,3200,D.x));
float2 lagoonLocal=UV*float2(50000,50000)+float2(-25000,-8000);float lagoonRadius=length((lagoonLocal-float2(0,16116))/float2(9500,10500));region*=1-smoothstep(0.7,1.15,lagoonRadius);
float absorption=1-exp(-D.y/6000);
float opacity=0.055+0.88*absorption;
opacity=lerp(opacity,min(opacity+0.12,0.98),F);
opacity=lerp(opacity,1,smoothstep(1800,3200,D.x));
float2 coord=UV*float2(50000,50000)+float2(-25000,-8000);float2 hp=float2(.8*coord.x+.6*coord.y,-.6*coord.x+.8*coord.y)+float2(234000,312000);float home=1-smoothstep(.8,1.12,length((hp-float2(0,-9500))/float2(14000,24000)));float before=lerp(Old,saturate(opacity)*smoothstep(0,12,D.x),region);float homeOpacity=(.035+.965*(1-exp(-max(D.y,0)/1600)))*smoothstep(0,12,D.x);// Clear shelf water grades into an opaque deep-water volume before mesh joins
// can reveal a different far seabed. This mask excludes the enclosed lagoon.
float homeRadius=length((hp-float2(0,-9500))/float2(14000,24000));
float exterior=smoothstep(.82,1.04,homeRadius)*(1-smoothstep(45000,65000,length(hp-float2(0,-9500))));
float extinction=exterior*smoothstep(650,1000,D.x);
return lerp(lerp(before,homeOpacity,home),1,extinction);