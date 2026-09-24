// Static authored daylight: visibility is measured against the actual cliff collision mesh.
float2 d=P.xy-float2(234000,312000);
float2 local=float2(.8*d.x-.6*d.y,.6*d.x+.8*d.y);
float2 uv=(local-float2(-12000,4500))/float2(24000,23000);
float edge=min(min(uv.x,uv.y),min(1-uv.x,1-uv.y));
float mask=saturate(M)*smoothstep(0,.035,edge);
[branch] if(mask<=0)return Old;
float visibility=Texture2DSample(T,TSampler,uv).r;
// Preserve diffuse sky contribution in shade; retain all pre-existing reflected radiance.
return Old*lerp(1,lerp(.28,1,visibility),mask);
