# Placement cycle1: editor decoration counted as runtime geometry

PREFLIGHT1 passed. APPLY1 spawned the first fixed actor and filled its HISM, then stopped before saving because inspect_actor counted every PrimitiveComponent as runtime geometry. Native MCP inspection finds exactly HISM plus BillboardComponent_3. The billboard is bIsEditorOnly=true, bHiddenInGame=true, castShadow=false, no overlaps, NoCollision, no simulation and no weld. Its visible/editor main-pass flags do not make it a game render component.

The failed operation remains FAIL. Native inventory was267 editable actors, only the production map dirty, no selection. PID15664 then closed cleanly and discarded the unsaved candidate. Saved map39b and all protected Content bytes are unchanged. The partial dock image is diagnostic only and shows no meaningful canopy from this one-prototype/view combination.

Cycle2 changes only placement classification and its focused host controls: one actual runtime HISM; tolerate only explicitly verified editor-only hidden noncolliding billboard decoration. Extra runtime or unrecognized primitives remain failures. All21 mesh/native/fresh evidence producers remain unchanged; no asset reimport is needed. A fresh placement preflight/apply is required.
