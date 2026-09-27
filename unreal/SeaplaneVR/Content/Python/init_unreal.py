"""Register reviewed project tools only in an interactive Unreal editor."""
import re
import unreal


def _register_seaplane_tools():
    try:
        command = unreal.SystemLibrary.get_command_line()
        if not unreal.is_editor() or re.search(r"(?i)(?:^|\s)-(?:game(?:\s|$)|run(?:=|\s))", command):
            return
        registry = getattr(unreal, "ToolsetRegistry", None)
        if registry is None or not registry.is_available():
            unreal.log("Seaplane tools skipped: ToolsetRegistry unavailable")
            return
        from seaplane_toolset.builders import SeaplaneBuilderTools
        if not registry.is_toolset_class_registered(SeaplaneBuilderTools):
            registry.register_toolset_class(SeaplaneBuilderTools)
        unreal.log("SeaplaneBuilderTools registered")
        from seaplane_toolset.new_island import NewIslandTools
        if not registry.is_toolset_class_registered(NewIslandTools):
            registry.register_toolset_class(NewIslandTools)
        unreal.log("NewIslandTools registered")
        from seaplane_toolset.combat import SeaplaneCombatTools
        if not registry.is_toolset_class_registered(SeaplaneCombatTools):
            registry.register_toolset_class(SeaplaneCombatTools)
        unreal.log("SeaplaneCombatTools registered")
    except Exception as error:
        unreal.log_warning("Seaplane tools unavailable: " + str(error))


_register_seaplane_tools()
