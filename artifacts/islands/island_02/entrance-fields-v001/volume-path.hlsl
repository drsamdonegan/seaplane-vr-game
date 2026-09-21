// Entrance volume radiance only. Preserve original contact/transparency elsewhere.
float2 local=UV*50000+float2(-25000,-8000);
float column=max(Bed.r*Bed.r*5000,0);
float edge=min(min(UV.x,UV.y),min(1-UV.x,1-UV.y));
float regionalWeight=smoothstep(0,.12,edge)*smoothstep(650,1100,column)*(1-smoothstep(1800,3200,column));
float entrance=(1-smoothstep(1800,4500,abs(local.x)))*smoothstep(0,2500,local.y)*(1-smoothstep(10500,14500,local.y));
float mask=regionalWeight*entrance;
[branch] if(mask<=0)return Old;
float3 R=refract(normalize(P-Eye),float3(0,0,1),1.0/1.333);
float2 dUV=float2(.8*R.x-.6*R.y,.6*R.x+.8*R.y)/50000;
float dz=max(-R.z,.1),lo=0,hi=6500;
[loop] for(int i=1;i<=16;i++) {
 float q=(float)i/16,t=6500*q*q;
 float b=Texture2DSampleLevel(BedTex,BedTexSampler,UV+dUV*t,0).r;
 if(t*dz>=b*b*5000) {hi=t;break;}
 lo=t;
}
[unroll] for(int j=0;j<5;j++) {
 float mid=(lo+hi)*.5;
 float b=Texture2DSampleLevel(BedTex,BedTexSampler,UV+dUV*mid,0).r;
 if(mid*dz>=b*b*5000)hi=mid;else lo=mid;
}
float path=(lo+hi)*.5;
return lerp(Old,float2(min(column,path*dz),path),mask);
