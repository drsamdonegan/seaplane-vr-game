// Restore only the direct daylight response suppressed by the lagoon specular mask.
// Existing filtered cubemap, normal, roughness, volume and opacity stay unchanged.
float3 L=normalize(float3(SUN_DIRECTION));
float3 Hsun=normalize(V+L);
float NoL=saturate(dot(n,L)),NoH=saturate(dot(n,Hsun)),VoH=saturate(dot(V,Hsun));
float3 nx=ddx(n),ny=ddy(n);
float normalVariance=.25*(dot(nx,nx)+dot(ny,ny));
float a2=max(pow(rough,4),SUN_RADIUS_SQUARED+normalVariance);
float denom=NoH*NoH*(a2-1)+1;
float distribution=a2/(3.14159265359*denom*denom);
float smith=.5/max(NoL*sqrt(NoV*NoV*(1-a2)+a2)+NoV*sqrt(NoL*NoL*(1-a2)+a2),1e-5);
float fresnel=f0+(saturate(50*f0)-f0)*pow(1-VoH,5);
float2 island=P.xy-float2(234000,312000);
float2 sunUV=(float2(.8*island.x-.6*island.y,.6*island.x+.8*island.y)-float2(-12000,4500))/float2(24000,23000);
float uvEdge=min(min(sunUV.x,sunUV.y),min(1-sunUV.x,1-sunUV.y));
float visible=Texture2DSample(SunVisibility,SunVisibilitySampler,sunUV).r*smoothstep(0,.035,uvEdge);
float3 direct=float3(SUN_RADIANCE)*distribution*smith*fresnel*NoL*visible;
return E+(reflected*brdf+direct)*M;
