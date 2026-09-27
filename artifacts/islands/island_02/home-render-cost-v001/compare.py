"""Interpret diagnostic marginal costs only after verifying native settings and poses."""
from pathlib import Path
import json,re,hashlib
H=Path(__file__).parent;R=H.parents[3];run=R/'gates/journey-package/runtime-aaa183-home-cost-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
metrics=read(run/'metrics.json');assert metrics['result']=='PACKAGED_FIXED_CAMERA_METRICS_VERIFIED'
plan=read(run/'review-plan.json');log=(run/'game.log').read_text(errors='replace')
defaults={'foliage.ForceLOD':-1,'r.ForceLOD':-1,'ShowFlag.InstancedStaticMeshes':2,'ShowFlag.DynamicShadows':2}
verified={}
for key,default in defaults.items():
 values=[int(x) for x in re.findall(re.escape(key)+r' = "(-?\d+)"',log)]
 expected=[default]+[v['diagnostic_settings'][key] for v in plan['views']]
 assert values==expected,(key,values,expected);verified[key]=values
assert plan['views'][-1]['diagnostic_settings']==defaults
actual={v['view']['name']:v['statistics'] for v in metrics['views']}
base_a=actual['baseline_a']['GPUTime']['median'];base_b=actual['baseline_b']['GPUTime']['median'];baseline=(base_a+base_b)/2
rows=[]
for name,stats in actual.items():
 median=lambda k:stats[k]['median'] if stats[k] is not None else None
 rows.append(dict(phase=name,gpu_ms=median('GPUTime'),basepass_ms=median('GPU/Basepass'),shadow_depth_ms=median('GPU/ShadowDepths'),shadow_projection_ms=median('GPU/ShadowProjection'),translucency_ms=median('GPU/Translucency'),delta_from_bracket_gpu_ms=baseline-median('GPUTime')))
before=read(H/'baseline.json');assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==before['map_sha256']
for row in before['selectors']['selectors']:assert sha(Path(row['config']))==row['after_sha256']
proof=dict(result='PACKAGED_HOME_COST_DIAGNOSIS_PASS',camera='home_water',frames_per_phase=600,phases=rows,baseline_gpu_ms=baseline,baseline_drift_percent=abs(base_a-base_b)/baseline*100,native_console_values=verified,settings_restored_in_final_phase=True,production_map_and_launchers_unchanged=True,scope='Marginal costs from temporary broad rendering switches. Hiding instanced meshes affects canopy AND instanced seabed/detail; hiding shadows affects all dynamic shadows. Costs are not additive or attainable quality-preserving gains. One bracketed mono desktop run, not stereo performance acceptance.')
(H/'comparison.json').write_text(json.dumps(proof,indent=2)+'\n');print(json.dumps(proof,indent=2))
