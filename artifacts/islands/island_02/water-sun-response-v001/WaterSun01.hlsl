[branch] if(M<=0) return E;
float3 V=normalize(Eye-P),n=normalize(N),R=reflect(-V,n);
float3 centre=float3(243669.6,324892.8,100);
float3 d=P-centre;
float3 localP=float3(.8*d.x-.6*d.y,.6*d.x+.8*d.y,d.z);
float3 localR=float3(.8*R.x-.6*R.y,.6*R.x+.8*R.y,R.z);
float3 radii=float3(7500,9500,8000);
float3 q=localP/radii,v=localR/radii;
float a=dot(v,v),b=dot(q,v),c=dot(q,q)-1;
float t=(-b+sqrt(max(b*b-a*c,0)))/max(a,1e-10);
float3 hit=localP+localR*max(t,0);
float3 direction=normalize(float3(.8*hit.x+.6*hit.y,-.6*hit.x+.8*hit.y,hit.z));
direction=normalize(lerp(R,direction,1-smoothstep(.95,1.25,length(q.xy))));
float rough=clamp(Rough,0,1),NoV=saturate(dot(n,V));
float4 fit=rough*float4(-1,-.0275,-.572,.022)+float4(1,.0425,1.04,-.04);
float a004=min(fit.x*fit.x,exp2(-9.28*NoV))*fit.x+fit.y;
float2 AB=float2(-1.04,1.04)*a004+fit.zw;
float f0=S*.08;
float brdf=max(f0*AB.x+saturate(50*f0)*AB.y,0);
// Filter only the local lagoon cubemap by its actual screen footprint.
uint width,height,levels;Cube.GetDimensions(0,width,height,levels);
float footprint=.5*float(width)*max(length(ddx(direction)),length(ddy(direction)));
float sampleMip=clamp(max(rough*7,log2(max(footprint,1.0))),0,float(levels-1));
float3 reflected=TextureCubeSampleLevel(Cube,CubeSampler,direction,sampleMip).rgb;
// Restore only the direct daylight response suppressed by the lagoon specular mask.
// Existing filtered cubemap, normal, roughness, volume and opacity stay unchanged.
float3 L=normalize(float3(-0.473146789256,0.473146789256,0.743144825477));
float3 Hsun=normalize(V+L);
float NoL=saturate(dot(n,L)),NoH=saturate(dot(n,Hsun)),VoH=saturate(dot(V,Hsun));
float3 nx=ddx(n),ny=ddy(n);
float normalVariance=.25*(dot(nx,nx)+dot(ny,ny));
float a2=max(pow(rough,4),2.30370471674e-05+normalVariance);
float denom=NoH*NoH*(a2-1)+1;
float distribution=a2/(3.14159265359*denom*denom);
float smith=.5/max(NoL*sqrt(NoV*NoV*(1-a2)+a2)+NoV*sqrt(NoL*NoL*(1-a2)+a2),1e-5);
float fresnel=f0+(saturate(50*f0)-f0)*pow(1-VoH,5);
float2 island=P.xy-float2(234000,312000);
float2 sunUV=(float2(.8*island.x-.6*island.y,.6*island.x+.8*island.y)-float2(-12000,4500))/float2(24000,23000);
float uvEdge=min(min(sunUV.x,sunUV.y),min(1-sunUV.x,1-sunUV.y));
float visible=Texture2DSample(SunVisibility,SunVisibilitySampler,sunUV).r*smoothstep(0,.035,uvEdge);
float3 direct=float3(11.1070692539,9.75198984146,9.19530630112)*distribution*smith*fresnel*NoL*visible;
return E+(reflected*brdf+direct)*M;

