// Reduce reflected ripple light separated from the lagoon by dry beach/rock.
// Measured horizontal distance is an artistic transport proxy, not raytraced light.
float2 d=P.xy-float2(234000,312000);
float2 local=float2(.8*d.x-.6*d.y,.6*d.x+.8*d.y)*.01;
float2 uv=(local-float2(-120,45))/float2(240,230);
float separation=Texture2DSampleLevel(T,TSampler,saturate(uv),0).r*32.0;
// Preserve touching-water receivers and gradually permit a broader reach higher up.
float spread=3.0+max(P.z,0.0)*.0055;
float transport=exp(-max(separation-1.5,0.0)/spread);
// The sea arch has an overhanging roof and is outside this top-down beach study.
float backBeach=smoothstep(185.0,210.0,local.y);
return Old*lerp(1.0,transport,backBeach);
