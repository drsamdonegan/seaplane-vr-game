// Preserve old lagoon illumination outside the entrance; original texture stays exact.
float2 d=P.xy-float2(234000,312000);
float2 local=float2(.8*d.x-.6*d.y,.6*d.x+.8*d.y);
float entrance=(1-smoothstep(1800,4500,abs(local.x)))*smoothstep(0,2500,local.y)*(1-smoothstep(10500,14500,local.y));
[branch] if(entrance<=0)return Old;
float2 uv=(local-float2(-6000,-2000))/float2(12000,16500);
// Both data textures use the same linear/clamp state; reuse it to stay within SM5.
float visibility=Texture2DSample(Arch,ExistingSampler,uv).r;
return lerp(Old,Volume*lerp(.28,1,visibility),entrance);
