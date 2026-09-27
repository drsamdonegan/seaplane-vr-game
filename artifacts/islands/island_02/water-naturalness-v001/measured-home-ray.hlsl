float depth=max(B.r*B.r*5000,0);
float cosine=max(abs(normalize(Eye-P).z),.12);
// Retain measured underwater ray length; the atlas supplies column depth only.
float2 stable=float2(min(D.x,depth),D.y);
float edge=min(min(UV.x,UV.y),min(1-UV.x,1-UV.y));
return lerp(D,stable,smoothstep(0,.02,edge));