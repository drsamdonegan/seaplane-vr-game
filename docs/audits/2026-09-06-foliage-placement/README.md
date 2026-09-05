# Canopy placement — 6 September 2026

All **18,367 tree instances in 21 HISM groups** are now saved in the production Unreal
map and verified in a fresh editor. Apply PID31024 and fresh audit PID32808 pass exact
instance transforms, original asset hashes, materials, collision settings, culling
settings and completed native tree bounds. Map SHA is
`466e7f6de1dbe01187c04c4d546ed13b16f31c13d4928cc766255ca051d6e2c5`.

[The 266-payload evidence archive](verified/manifest.json) retains the current21-mesh
native recollection and independent source correspondence, fresh scene checkpoint,
placement/fresh receipts and exact scripts. The runtime C++ collector was unchanged.
The earlier packaged shore build predates this canopy and must be rebuilt for current
scene acceptance.

The first Pass2 placement retained1,241 first-group instances but failed the immediate
cached component-bounds check. Unreal's public `SetBoundsScale(1.0)` unconditionally calls
`UpdateBounds` and marks the render transform dirty; applying it after population fixes
that check without enlarging bounds or changing the0.1cm tolerance. The failed unsaved
scene was discarded; the second placement passes and saves all21 groups.

First fresh audit failed because Blueprint reload renames its inert editor-only
BillboardComponent. All fields of that decoration were equal. The comparison now
allows only its name to change after rechecking that it is editor-only, noncolliding,
hidden in game and non-simulating. Every runtime identity and the full remaining scene
remain exact. Fresh audit2 passes all18,367 poses with21 recorded sprite aliases.
Five controls on these actual scenes reject runtime movement, missing HISM, non-editor
and colliding decorations.30 construction and25 primitive-policy controls pass.

Current surface renewal explicitly uses the retained full-semantic water rollback to
bridge the changed map serialization; it does not rewrite historical evidence. Current
mesh renewal re-collects all native streams after the editor DLL rebuild. The old partial
recovery selftest refuses its now-changed historical test DLL; that historical failure
is separate from the current all21 native correspondence PASS.

Matched views: [pier](views/pier.png), [exterior](views/exterior.png), [aerial](views/aerial.png).
Root inspected all three. Canopy is visibly present, but too sparse and uniform for the
reference target, with large bare slopes. Water, cliffs, dock and aircraft remain
unfinished. LOD transitions, root contacts in motion and device frame budget remain
unverified. This is a saved placement result, not AAA or PSVR2 gameplay acceptance.
