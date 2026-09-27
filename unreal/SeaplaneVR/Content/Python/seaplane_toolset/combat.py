"""Fixed serial combat asset and runtime review operations."""
import importlib.util
import json
from pathlib import Path
import unreal
import toolset_registry
from . import _STATE


@unreal.uclass()
class SeaplaneCombatTools(unreal.ToolsetDefinition):
    @toolset_registry.tool_call
    @staticmethod
    def review_combat(mode: str) -> str:
        """Inspect aircraft; build combat-only assets; inspect PIE; or close the clean editor."""
        assert mode in ('INSPECT', 'ASSETS', 'PIE_REPORT', 'REVIEW_PLAYER', 'REVIEW_RIVAL', 'CLOSE')
        assert not _STATE['busy']
        _STATE['busy'] = True
        try:
            root = Path(__file__).resolve().parents[5]
            spec = importlib.util.spec_from_file_location('_combat_editor', root / 'scripts/game/combat_editor.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return json.dumps(module.main(mode))
        finally:
            _STATE['busy'] = False
