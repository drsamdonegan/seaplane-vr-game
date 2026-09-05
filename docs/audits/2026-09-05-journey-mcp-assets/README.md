# Journey input and visual assets — Unreal MCP, 2026-09-05

Twenty input actions, six contexts and `DA_JourneyInput` were created and saved in
PID 10540, run `p1i-input-create-2`. Fresh PID 37056 passed `p1i-input-fresh-verify`:
all serialized keys, modifiers, types, triggers and references matched the recipe;
all 27 saved package hashes were unchanged. Physical Sense bindings and gameplay
remain unverified. The first run allocated an unsaved partial set before failing
the Python library name; editor shutdown discarded it. Correction `dc85d6d` uses
the installed `InputLibrary` ScriptName and preflights every key before allocation.

`BP_S21_Journey` was created through MCP in PID 34904, run `p1g-visual-create-4`.
Its 28 visual components and one native presentation component compile and save;
the recipe verifies source mesh references, pivots, parent objects, unit scale,
movability, disabled simulation/welding/collision/overlap and hidden PropDisc.
Package SHA256: `f3a38e371339b2172ce26ce3d02581be3da6b85a7360145a83e36516d6e785eb`.
Fresh-process Blueprint verification remains pending at this checkpoint.

There were three actual Blueprint creation cycles. Run 1 compiled but failed the
parent-class property lookup; the installed API is `get_blueprint_parent_class`.
Run 2 was refused by the clean-editor precondition before execution. Run 3 compiled
but the validator counted repeated SDS handles as duplicate components. Native
ActorTools/ObjectTools readback showed 36 unique component objects with 28 unique
visual tags. Correction `43d10ef` deduplicates exact object paths, retains rejection
of distinct objects with duplicate tags, and compares resolved parent objects.
Run 4 is the third actual creation cycle and passed. No failed partial package
was saved; editor restarts discarded those unsaved objects.

The root inspected `journey-visual-editor-image.png` and the subsequent framed
capture in the Unreal Blueprint editor. The visible red assembly and cockpit are
present, but the view is cropped and materials/detail remain prototype quality.
The F framing attempt did not change the view. This is not full visual, animation,
cockpit-clearance or boarding acceptance. Blueprint asset-thumbnail capture was
unsupported, so the actual editor viewport was used.

The island map retained 300 actors, empty selection, no dirty packages and its
existing bytes. No scene aircraft replacement or runtime-ready flags were applied.
Traversal collision, seat/exit anchors, data, bow socket and fixture/map integration
remain separate. `manifest.json` binds every archived payload and the 28 packages.
