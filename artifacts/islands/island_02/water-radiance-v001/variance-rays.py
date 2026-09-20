"""Five-direction quadrature of unresolved ripple slopes, retaining the original lookup."""
def patch(original):
 prefix='[branch] if(M<=0) return E;\n'
 assert original.startswith(prefix) and original.endswith('return E+reflected*brdf*M;')
 sample=original[len(prefix):].replace('return E+reflected*brdf*M;','return reflected*brdf;')
 return '''struct ReflectedSlope {
float3 lookup(TextureCube Cube,SamplerState CubeSampler,float3 P,float3 Eye,float3 N,float Rough,float S){
'''+sample+'''
}
};ReflectedSlope reflectedSlope;
[branch] if(M<=0) return E;
// Same six wave amplitudes and footprint filter as Custom14. Their lost slope
// distribution is sampled directionally, rather than widening only a cube mip.
float2 dx=ddx(P.xy),dy=ddy(P.xy);
float2 d0=float2(.8,-.6),d1=float2(.342,.9397),d2=float2(.9397,.342);
float2 d3=float2(-.7071,.7071),d4=float2(.2588,.9659),d5=float2(.7071,-.7071);
float3 fA=float3(length(float2(dot(dx,d0),dot(dy,d0)))/190,length(float2(dot(dx,d1),dot(dy,d1)))/137,length(float2(dot(dx,d2),dot(dy,d2)))/91)*6.28318530718;
float3 fB=float3(length(float2(dot(dx,d3),dot(dy,d3)))/64,length(float2(dot(dx,d4),dot(dy,d4)))/43,length(float2(dot(dx,d5),dot(dy,d5)))/29)*6.28318530718;
float3 filterA=1-smoothstep(.8,2.8,fA),filterB=1-smoothstep(.8,2.8,fB);
float lost=dot(1-filterA*filterA,float3(.075*.075,.060*.060,.055*.055))+dot(1-filterB*filterB,float3(.045*.045,.035*.035,.025*.025));
float variance=lost*(1.5*.72*.625)*(1.5*.72*.625)*.5;
float spread=sqrt(max(variance*1.5,0));
float3 normal=normalize(N),view=normalize(Eye-P);
float3 n0=normal,n1=normalize(normal+float3(spread,0,0)),n2=normalize(normal-float3(spread,0,0));
float3 n3=normalize(normal+float3(0,spread,0)),n4=normalize(normal-float3(0,spread,0));
// Visible projected area weights avoid treating away-facing facets as mirrors.
float w0=max(dot(n0,view),0)/3;
float4 w=max(float4(dot(n1,view),dot(n2,view),dot(n3,view),dot(n4,view)),0)/6;
float total=max(w0+dot(w,1),1e-5);
float3 light=reflectedSlope.lookup(Cube,CubeSampler,P,Eye,n0,Rough,S)*w0;
light+=reflectedSlope.lookup(Cube,CubeSampler,P,Eye,n1,Rough,S)*w.x;
light+=reflectedSlope.lookup(Cube,CubeSampler,P,Eye,n2,Rough,S)*w.y;
light+=reflectedSlope.lookup(Cube,CubeSampler,P,Eye,n3,Rough,S)*w.z;
light+=reflectedSlope.lookup(Cube,CubeSampler,P,Eye,n4,Rough,S)*w.w;
return E+light/total*M;'''
