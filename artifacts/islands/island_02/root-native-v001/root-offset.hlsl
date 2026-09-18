// Source-local centimetres. Identity custom data leaves the plant exactly unchanged.
float t = saturate((P.z - 3.0) / 62.0);
float w = 1.0 - t*t*(3.0 - 2.0*t);
return float3(P.xy * WidthDelta * w, -Depth * w);
