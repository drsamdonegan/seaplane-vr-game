// Reflected ripple illumination, receiver-local and smoothly filtered.
// Two vertical projections preserve pattern scale on differently oriented cliffs.
float2 toward=Centre-P.xy;
float distanceToCentre=length(toward);
float facing=smoothstep(0.08,0.7,dot(normalize(N.xy+float2(0.00001,0)),normalize(toward)));
float coverage=facing*(1-smoothstep(0.48,0.83,abs(N.z)));
coverage*=1-smoothstep(Radius.x,Radius.y,distanceToCentre);
coverage*=smoothstep(Rise.x,Rise.y,P.z)*(1-smoothstep(Height.x,Height.y,P.z));
coverage*=1-smoothstep(ViewFade.x,ViewFade.y,length(P-Camera));
float2 qx=float2(P.y/Tile.x,P.z/Tile.y);
float2 qy=float2(P.x/Tile.x,P.z/Tile.y);
// A small, continuous drift sits beneath the cyclic refracted wave deformation.
qx+=float2(Time*0.006,Time*0.003);
qy+=float2(-Time*0.005,Time*0.002);
float2 dx0=ddx(qx)*240.0,dy0=ddy(qx)*240.0;
float2 dx1=ddx(qy)*240.0,dy1=ddy(qy)*240.0;
float footprint=max(max(length(dx0),length(dy0)),max(length(dx1),length(dy1)));
coverage*=1-smoothstep(5.0,16.0,footprint);
dx0*=min(1.0,8.0/max(length(dx0),0.0001))/2048.0;
dy0*=min(1.0,8.0/max(length(dy0),0.0001))/2048.0;
dx1*=min(1.0,8.0/max(length(dx1),0.0001))/2048.0;
dy1*=min(1.0,8.0/max(length(dy1),0.0001))/2048.0;
float phase=frac(Time/Period)*64.0;
float frame0=floor(phase),frame1=fmod(frame0+1.0,64.0);
float2 cell0=float2(fmod(frame0,8.0),floor(frame0/8.0))*256.0;
float2 cell1=float2(fmod(frame1,8.0),floor(frame1/8.0))*256.0;
float2 px=8.0+frac(qx)*240.0,py=8.0+frac(qy)*240.0;
float x0=Texture2DSampleGrad(T,TSampler,(cell0+px)/2048.0,dx0,dy0).r;
float x1=Texture2DSampleGrad(T,TSampler,(cell1+px)/2048.0,dx0,dy0).r;
float y0=Texture2DSampleGrad(T,TSampler,(cell0+py)/2048.0,dx1,dy1).r;
float y1=Texture2DSampleGrad(T,TSampler,(cell1+py)/2048.0,dx1,dy1).r;
float2 weights=pow(abs(N.xy),4.0);weights/=max(weights.x+weights.y,0.0001);
float density=dot(float2(lerp(x0,x1,frac(phase)),lerp(y0,y1,frac(phase))),weights);
float ribbon=pow(smoothstep(0.25,0.88,density),2.0);
return Base*Colour*Strength*ribbon*coverage;
