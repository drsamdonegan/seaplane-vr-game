"""Fixed, inspectable operations for the separate island_02 destination."""
from pathlib import Path
import importlib.util
import re

import unreal
import toolset_registry
from . import _STATE


@unreal.uclass()
class NewIslandTools(unreal.ToolsetDefinition):
    @toolset_registry.tool_call
    @staticmethod
    def operate(mode: str, run_id: str) -> str:
        """Bounded island_02 survey, import, placement, collision checks, captures, explicit save, fresh audit and clean editor close."""
        if not re.fullmatch(r"[a-z0-9-]{1,70}", run_id):
            raise ValueError("Fresh bounded run ID required")
        if _STATE["busy"]:
            raise RuntimeError("Another project operation is active")
        _STATE["busy"] = True
        try:
            root = Path(__file__).resolve().parents[5]
            spec = importlib.util.spec_from_file_location("_new_island_native", root / "scripts/game/new_island_native.py")
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module.main(mode, run_id)
        finally:
            _STATE["busy"] = False
