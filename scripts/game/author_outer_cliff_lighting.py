"""Blender MCP adapter for the seven remaining calculated outer-cliff surfaces."""
from pathlib import Path
import hashlib,importlib.util,json
ROOT=Path(__file__).resolve().parents[2]
NAMES=['SM_NAV_EntranceCliffs','SM_NAV_OuterCliff_F_L','SM_NAV_OuterCliff_F_R','SM_NAV_OuterCliff_L','SM_NAV_OuterCliff_R','SM_NAV_OuterCliff_Rear_L','SM_NAV_OuterCliff_Rear_R']


def inventory(group):
    assert group in ['nav','rear_l']
    names=[n for n in NAMES if (n=='SM_NAV_OuterCliff_Rear_L')==(group=='rear_l')]
    source=ROOT/('artifacts/environment/lagoon-reshape-v1/LagoonReshape.blend' if group=='rear_l' else 'artifacts/navigation/island-nav-900x30-runtime-v1/Island_Navigable_Runtime.blend')
    expected='ce5d3d8bb1fade00d722bfd34b61cc5261be2aaea8084495796ee2fdf3f0423a' if group=='rear_l' else '2aabed0fb74245bd38cca73bbb3821cd17098b7b9e6f2938d9d299b79124de56'
    assert hashlib.sha256(source.read_bytes()).hexdigest()==expected
    plans=[json.loads((ROOT/'gates/lightmap-allocation/remaining-cliff-partitions-1'/n/'plan.json').read_text()) for n in names]
    for p in plans:assert hashlib.sha256((ROOT/p['source']).read_bytes()).hexdigest()==p['source_sha256']
    assert sum(len(p['sectors']) for p in plans)==(20 if group=='rear_l' else 71)
    return source,names,plans


def main(group,mode):
    assert mode in ['inspect','author','fresh','export']
    spec=importlib.util.spec_from_file_location('_outer_cliff_uv_author',ROOT/'scripts/game/author_cove_lighting.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    source,names,plans=inventory(group)
    m.SOURCE=source;m.NAMES=names;m.OUT=ROOT/'artifacts/environment/outer-cliff-lighting-v1'/group;m.BLEND_NAME='OuterCliffLighting.blend'
    m.INSPECTION_FILE='outer-'+group+'-source-inspection.json'
    if mode=='inspect':assert not (m.PLAN/m.INSPECTION_FILE).exists(),'Preserve previous inspection'
    return getattr(m,mode)()
