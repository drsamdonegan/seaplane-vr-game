"""Prepared Blender MCP adapter for the diagnosed ridge lighting UV correction."""
from pathlib import Path
import importlib.util
ROOT=Path(__file__).resolve().parents[2]


def main(mode):
    assert mode in ['inspect','author','fresh','export']
    file='export_cliff01_lighting.py' if mode=='export' else 'author_cliff01_lighting.py'
    spec=importlib.util.spec_from_file_location('_ridge_uv_author',ROOT/'scripts/game'/file);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    folder=ROOT/'artifacts/environment/ridge-lighting-v1'
    if mode=='export':return module.main(folder,ROOT/'artifacts/environment/lagoon-reshape-v1/SM_NAV_RearRidge.fbx',folder/'RidgeLighting.blend')
    module.PLAN=ROOT/'gates/lightmap-allocation/rear-ridge-isolated-uv-1';module.OUT=folder;module.NAME='SM_NAV_RearRidge';module.BLEND_NAME='RidgeLighting.blend'
    return getattr(module,mode)()
