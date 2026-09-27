float depth=max(B.r*B.r*5000,0);
float cosine=max(abs(normalize(Eye-P).z),.12);
float2 stable=float2(min(D.x,depth),min(D.y,depth/cosine));
float edge=min(min(UV.x,UV.y),min(1-UV.x,1-UV.y));
// The offshore column is continuous across overlapping seabed partitions.
// Retain actual intersections for rocks, hulls and the shallow shoreline.
float homeRadius=length((P.xy-float2(0,-9500))/float2(14000,24000));
float exterior=smoothstep(.82,1.04,homeRadius);
float continuous=exterior*smoothstep(550,850,depth)*smoothstep(80,160,D.x);
stable=lerp(stable,float2(depth,depth/cosine),continuous);
return lerp(D,stable,smoothstep(0,.02,edge));