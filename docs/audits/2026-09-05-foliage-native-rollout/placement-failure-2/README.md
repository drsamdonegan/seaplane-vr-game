# Placement cycle2: constructed component replaced during property edits

PREFLIGHT2 passed. APPLY2 failed before save with `HISM silently dropped or added instances`. Native MCP readback of the current first actor finds the correct mesh and seed42173, but zero instances and end cull0 instead of150000cm. This is a failed placement, not a completed forest.

The strict editor-decoration classification passed. Installed Unreal source shows editor property notifications can rerun actor construction and replace its constructed HISM while the Python builder still holds the former wrapper. Cycle3 will configure editor properties first, reacquire the live component after each sensitive edit, apply public setters and add instances last. It must preserve all existing checks and record stage identities/counts/settings.

PID35968 closed cleanly at23:20 Sydney and discarded the unsaved candidate. Hash verification here confirms saved map39b and every protected Content package unchanged. These fifteen raw/source payloads retain the failure, native readback, close evidence and exact builder. Cycle3 is the final placement attempt permitted this pass; mesh proof producers remain unchanged.
