"""Read-only allocation scenarios; not a prediction of cooked formats or residency."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import math

ROOT = Path(__file__).resolve().parents[2]


def block_mips(width, height, block_bytes):
    total = 0
    while True:
        total += math.ceil(width / 4) * math.ceil(height / 4) * block_bytes
        if width == height == 1:
            return total
        width, height = max(1, width // 2), max(1, height // 2)


def scenario(resolutions):
    # Non-VT LightMap.cpp stores each coefficient pair in a top/bottom atlas.
    # Actual platform compression and optional layers must be read after baking.
    return {
        'resolutions': resolutions,
        'nominal_grid_texels': sum(r * r for r in resolutions),
        'one_coefficient_pair_full_mips_MiB': {
            '8_byte_4x4_blocks': sum(block_mips(r, 2*r, 8) for r in resolutions) / 2**20,
            '16_byte_4x4_blocks': sum(block_mips(r, 2*r, 16) for r in resolutions) / 2**20,
        },
    }


def main():
    inputs = [ROOT/'gates/lightmap-preflight/density.json',
              ROOT/'gates/lighting-readiness/affected.json',
              ROOT/'docs/audits/2026-09-08-lightmap-memory/native-result.json']
    density, affected, native = [json.loads(p.read_text()) for p in inputs]
    assert native['result'] == 'LIGHTMAP_BUDGET_READ_PASS' and not native['dirty']
    counts = Counter(r['mesh'] for r in affected)
    rows = []
    for d in density['meshes']:
        count = counts[d['mesh']]
        assert count > 0
        resolution = d['resolution_for_area_weighted_p05_4texels']
        rows.append({
            'mesh': d['mesh'], 'affected_components': count,
            'conservative_area_m2_per_component': d['area_m2'],
            'original_layout_p05_resolution_not_accepted': resolution,
            'ideal_area_texels_at_4_per_m': math.ceil(16*d['area_m2']),
            'ideal_min_1024_sections_LOD0': math.ceil(16*d['area_m2']/1024**2),
            # At LOD3, a 1024-base authored mesh receives a 128-square mapping.
            # Assumes comparable area at LOD3; diagnostic only until readback.
            'ideal_min_1024_sections_if_LOD3_same_area': math.ceil(16*d['area_m2']/128**2),
            'invalid_wrapping_or_collapsed': bool(d['out_of_unit_corners'] or d['degenerate_uv_faces']),
        })
    assert len(rows) == 41 and sum(counts.values()) == 92
    naive = [r['original_layout_p05_resolution_not_accepted']
             for r in rows for _ in range(r['affected_components'])
             if r['original_layout_p05_resolution_not_accepted']]
    result = {
        'status': 'ALLOCATION_SCENARIOS_COMPLETE_NOT_PRODUCTION_ACCEPTANCE',
        'scope': 'Full-resident coefficient-pair scenarios only; excludes atlas slack, extra coefficient pairs, sky occlusion, AO, shadowmaps, volumetric lighting and all non-lighting resources. Streaming changes residency. No cooked format assumed.',
        'inputs': [{'path': str(p.relative_to(ROOT)), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()} for p in inputs],
        'native_pool_MB': native['cvars']['r.Streaming.PoolSize'],
        'pilot': scenario([8192, 4096, 2048, 1024]),
        'original_P05_rollout_LOD0_only_REJECTED': scenario(naive),
        'meshes': rows,
        'decision': 'Do not bind the 8192 pilot or roll out original-layout P05 sizes. Inspect spatial/lightmap partition feasibility and actual lower-LOD area first; preserve the minimum density gate. Record any >1024 exception with evidence before adoption. Prepare importance-volume coverage and remaining invalid UVs before the one remaining bake.',
    }
    out = ROOT/'gates/lightmap-allocation/report.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    assert not out.exists(), 'Retain earlier evidence'
    out.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ['meshes', 'inputs']}))


if __name__ == '__main__':
    main()
