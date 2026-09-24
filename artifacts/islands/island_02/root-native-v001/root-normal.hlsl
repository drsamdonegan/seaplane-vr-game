// Correct the original normal map by the inverse transpose of the root Jacobian.
// A/B/C are the actual instance-to-world basis, including non-uniform scale.
if (P.z >= 65.0 || (WidthDelta == 0.0 && Depth == 0.0)) return Original;
float t = saturate((P.z - 3.0) / 62.0);
float w = 1.0 - t*t*(3.0 - 2.0*t);
float dw = -6.0*t*(1.0-t) / 62.0;
float scale = 1.0 + WidthDelta*w;
float ds = WidthDelta*dw;
float3 n = float3(dot(WorldNormal,A),dot(WorldNormal,B),dot(WorldNormal,C));
n.xy /= scale;
n.z = (n.z - ds*dot(P.xy,n.xy)) / (1.0-Depth*dw);
float3 corrected = normalize(n.x*cross(B,C)+n.y*cross(C,A)+n.z*cross(A,B));
// Dot with the original orthonormal tangent frame to preserve tangent-space output.
return float3(dot(corrected,TangentX),dot(corrected,TangentY),dot(corrected,TangentZ));
