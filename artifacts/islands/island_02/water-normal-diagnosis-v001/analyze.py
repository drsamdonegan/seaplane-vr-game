"""Analytical scale diagnosis grounded in fresh native code; not a GPU pixel measurement."""
from pathlib import Path
import json,math,hashlib
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
i=read(H/'inspection.json');nodes=i['normal_ancestors'];codes={k:v['properties']['code'] for k,v in nodes.items() if v['class']=='MaterialExpressionCustom'}
c14=codes['MaterialExpressionCustom_14'];c17=codes['MaterialExpressionCustom_17'];c8=codes['MaterialExpressionCustom_8']
assert 'N.xy*0.62*(1-.7*F)' in c8
assert 'N.xy/max(N.z,.1)*lerp(.08,.035,shelter)' in c14
assert 'lerp(1,.72,region)*horizonDetail' in c17
assert 'g*lerp(1.5,1.4,shelter)' in c14
assert nodes['MaterialExpressionMultiply_4']['input_nodes_in_native_order'][1].endswith(':MaterialExpressionScalarParameter_6')
assert nodes['MaterialExpressionScalarParameter_6']['properties']['parameter_name']=='WaveStrength'
waves=[]
for wavelength,slope in [(360,.035),(190,.026),(110,.019),(70,.012),(43,.006),(29,.003)]:
 scaled=slope*1.4*.72
 waves.append(dict(wavelength_cm=wavelength,authored_slope=slope,nominal_final_slope_coefficient=scaled,nominal_slope_angle_degrees=math.degrees(math.atan(scaled)),note='Coefficient before packet/cosine/warp/footprint filtering; not a measured maximum or RMS.'))
halfwidth=[]
for rough in [.16,.18,.20]:
 a2=rough**4;cos2=(math.sqrt(2)*a2-1)/(a2-1);angle=math.acos(math.sqrt(cos2))
 halfwidth.append(dict(roughness=rough,ggx_alpha=rough**2,normal_halfwidth_degrees=math.degrees(angle)))
result=dict(result='NORMAL_SCALE_DIAGNOSIS',native_signature=i['signature'],source_code_sha256={k:hashlib.sha256(v.encode()).hexdigest() for k,v in codes.items()},facts=['Both current and rejected materials transform tangent normals to world space.','WaveA/B/C resolve to the1024normal texture, linear/sRGBfalse, normal-map compression, zero LOD bias. These settings do not prove resident mip level during a draw.','Positive WaveStrength multiplies XYZ together immediately before a normalize operation. Its scalar therefore cancels; changing its current1.25 value cannot strengthen this normal path.','Within full lagoon shelter, six authored wavelengths span29..360cm; shortest wavelengths have the weakest slopes.'],texture_slope_retention=dict(minimum=.62*.35*.035*.72,maximum=.62*1*.035*.72,conditions='Full shelter and region; no foam; horizonDetail1; intermediate z guards inactive. Relative to the blended input texture slope, not a single texture sample.'),sheltered_waves=waves,ggx_distribution_normal_halfwidth=halfwidth,diagnosis='Fine texture slope is retained at only0.547..1.5624percent under the stated conditions. The29cm wave nominal coefficient is0.003024 (~0.173deg), much smaller than the~1.20deg distribution halfwidth at roughness.18. This supports insufficient fine-scale slope variation as a cause of the smooth sun lobe.',limits='Analytical shader coefficients, not sampled rendered normals. Native derivative values, exact mip residency, packet phase and per-pixel filtering contribution were not measured. Does not prove antialiasing has no contribution. Reference sunlight/camera differ.',decision='Do not retune the ineffective WaveStrength control or lower global roughness. One copy of rejected WaterSun01 changes only shared Custom14 by adding independently footprint-filtered9/14/21cm facets within shelter. Judge native sun patch/facing/off-axis and float views before any qualification.',whole_goal_accepted=False)
(H/'normal-scale-analysis.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:result[k] for k in ('result','texture_slope_retention','ggx_distribution_normal_halfwidth')}))
