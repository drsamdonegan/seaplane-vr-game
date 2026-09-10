# TRAPS

### 2026-09-06 — a square water-colour break can be the seabed, not the sea edge

The production exterior's obvious square projects onto the2.4km rendered seabed patch:
its far corner is(0.41217,0.27777) in the native viewport; the20km sea corner is nearer
the horizon at(0.35240,0.11384). Hiding only `NavRuntime_SM_NAV_DeepSeabed` removes the
square, and restoring it reproduces it. Grey pier shallows remain. The native water
per-pixel fog fix is still enabled. **Rule:** project the candidate geometry and perform
a reversible component null before extending an ocean mesh. This control identifies the
seabed contribution; sparse opaque backing fog versus material response still needs a
separate test. No permanent water change was saved. See
`../seaplane-vr-game/docs/audits/2026-09-06-water-boundary/README.md`.

Everything already paid for. Read it twice before touching the world.

Two sections. **Inherited** carried over from the `porco-rosso` project and was the only thing
seeded into this from-scratch rebuild; every one of those cost at least one full build cycle to
find the first time, and reading them first is why none of them recurred here. **Paid for in
this run** are new, found between the first render and the last on 2026-08-22.

---

## Inherited

### D1 — Aperiodic spacing is not sufficient. Equal-weight beds still read as corduroy.

The original failure: bedding was `floor(y / t)` with `t` modulated by a sine, so every bed came
out 4.8 m — a sawtooth at a fixed frequency. Modulating the teeth of a grating leaves a grating.

**But the fix is bigger than "vary the spacing".** This project drew bed thicknesses log-uniform
from the start, measured a thickness CV of 0.643, passed its own gate, and the wall *still* read
as corduroy — because every bed carried the same visual weight. The eye reads a regular rib
whether the ribs are evenly spaced or not.

**Rule.** Vary the SPACING *and* the EXPRESSION. Draw both from a log-uniform distribution and
store them in a table. Most beds should be barely findable and a few emphatic. Gate on both
`ThicknessCv() >= 0.45` and `ExpressionCv() >= 0.55`, and on the FFT banding check in
`shot_stats.py`, which measures the picture rather than the table.

### D2 — Ambient is position-blind.

`SampleSH(normal)` is a function of the normal ONLY, so a point twenty metres under the overhang
receives identical fill to the crown a hundred metres above it in open sun. Real-time shadows do
not help: the underside is not in the sun's shadow, it simply cannot see the sky.

**Rule.** Bake sky visibility per vertex and multiply ambient by it. Do not reach for lightmaps —
a bake is slow and not reproducible from config. For a shaft with one hole in its roof this is
analytic: the visible sky from an interior point is the form factor to the aperture.
See `SkyVisibility.cs`.

### Materials are a build artifact, not a menu item.

An earlier `IslandSceneBuilder` never called `MaterialBuilder`. Materials only updated when a
human clicked a menu item, so geometry and material drifted apart silently: the bedding table
was never uploaded, the shader saw a bed count of zero, its search degenerated, and the entire
wall was painted with the dark parting colour. It read as a lighting fault.

**Rule.** Build materials FIRST in the scene builder. Scene-as-code includes materials.

### Detail under mesh resolution.

`bedThicknessMin` at 1.1 m against 0.58 m ring spacing: thin beds could not resolve their own lip
and aliased into vertical speckle, which then let the fluting take over the whole wall.

**Rule.** Three samples minimum per feature. Assert it in the builder and warn loudly.

### Shadow distance.

110 m on a cove 139 m tall. Most of the amphitheatre was beyond shadow range: no self-shadowing,
no plant casting, and the overhang stopped reading as an overhang.

**Rule.** Shadow distance must exceed the largest interior sightline. 280 m here, asserted in
`ShippedConfigTests`.

### Two implementations of one formula.

The bedding lived in C# for geometry and HLSL for albedo. When they disagreed the dark parting
landed somewhere other than the recess it should shade — which reads as muddy rather than broken,
and is therefore worse.

**Rule.** Bake the table into a LUT and have the shader *look up* rather than recompute. Where a
formula genuinely must exist twice (here, only `BeddingSpace.EffectiveY`, which is three lines of
affine maths), port the HLSL into an EditMode test as a second implementation and compare — never
pin magic numbers.

### Uniform-grid proxies.

Ledge plants snapped to `Round(y / bedThickness)`, and a test asserted it. Both were correct only
while every bed was the same height; once the stack was aperiodic a plant could pass the test
standing on open rock.

**Rule.** Snap to the real table. When a test checks a proxy, say so in the test.

### Uniform draws.

`rng.Range(0.55, 1.7)` piles up in the middle, so every clump came out the same size and the wall
lost its only scale cue. Independent uniform draws in bearing and radius gave evenly spaced dots.

**Rule.** Log-uniform for sizes. Colonies for placement. Jittered grids, not polar draws. Nothing
in nature is uniformly distributed.

### Serialized asset versus class default.

Changing a C# field default does nothing to an already-serialized ScriptableObject. New fields
pick up defaults; existing ones keep their stored value. Half of one tuning pass silently did
nothing.

**Rule.** To change an existing tunable, edit the `.asset` — or delete it and let the bootstrap
regenerate it, which is what this project does while the config is still code-authored. Log the
value actually used, not the one you set. `ShippedConfigTests` reads the asset, never the defaults.

### Stale lockfile.

A batchmode run that dies leaves `Temp/UnityLockfile` with no process attached, and every later
task fails a precondition reading "the editor is open". Unattended, that wedges the whole run.

**Rule.** Tell stale from real by whether a Unity process exists. Clear it and continue.
`harness.ps1` does this.

### Stale screenshots.

The vantage list changed twice; PNGs from an older framing sat in the folder looking exactly like
current evidence. One run reported 14 captures from a 9-vantage screenshotter.

**Rule.** Clear the folder before every capture. Count what you expect. `harness.ps1` does both.

### Gates that measure the wrong thing.

Every numeric criterion passed while the wall looked like corduroy. They all measured the
landform, because the landform was the risk when they were written. The risk moved; the gates
did not.

**Rule.** When you fix a class of defect, add the gate that would have caught it, in the same
commit. And re-read your gates: two of them in this run were themselves wrong (below).

### Documented decisions that never propagate.

`ProjectAudit.cs` recorded that an editor version move was deliberate. No document was told, so
for two weeks every chapter named a version the project had never used.

**Rule.** One source of truth, read by the harness at runtime. `harness.ps1` reads
`ProjectVersion.txt` and nothing else.

### Light starved to hide a flaw.

Ambient sat at 0.62 and post exposure at −0.25 purely because unoccluded ambient clipped the pale
beds flat. That left the wall at luma 48–57 of 255, a fifth of the references. The workaround
outlived the problem.

**Rule.** When you remove a constraint, revisit every value that was tuned around it.

---

## Paid for in this run — 2026-08-22

### A helper that silently misbehaves on reversed arguments.

```csharp
float t = Mathf.Clamp01((x - a) / Mathf.Max(1e-6f, b - a));   // WRONG
```

`Mathf.Max(1e-6f, b - a)` looks like a divide-by-zero guard. For a **reversed** range (`b < a`)
it substitutes `1e-6` for a negative denominator, and the function returns 0 everywhere.
`IslandField` called it as `Smoothstep(1f, 0.62f, t)` to shelve the pool floor, so the floor sat
at sea level right across the basin. The aerial rendered as a white pinwheel of seabed standing
out of the water — a spectacular, instantly visible failure from a one-line guard.

**Rule.** Guard the magnitude, not the value: `if (Mathf.Abs(d) < 1e-6f) ...`. Covered by
`SmoothstepTests.ReversedRange_*`.

### A detector that measured the thing it was meant to ignore.

The FFT banding gate subtracted only the mean before transforming. A wall gets steadily darker
toward the bottom of frame, and that ramp carries far more power than any banding does — so the
reported "peak" was always the lowest bin the search considered. It flagged corduroy at a
suspiciously constant 71 px in every frame, at every resolution, which was the giveaway.

**Rule.** Detrend with a polynomial, not a mean, and restrict the search to the band where the
defect actually lives (6–60 px here). If a detector reports the same number everywhere, it is
measuring your method, not your scene.

### Unlit water in a lit scene.

Every surface renders as albedo × (sun + ambient), which is well above 1 before tonemapping.
Water shaded as raw albedo therefore comes out roughly a stop and a half darker than everything
around it. The pool read as dark slate through three separate retunings of its depth colours,
because the colours were never the problem.

**Rule.** If one object is stubbornly the wrong brightness while its albedo looks right, check
whether it is being lit at all.

### Alpha-blended water cannot be both transparent and coloured.

With alpha low enough to show the sand you get sand; with alpha high enough to be turquoise you
lose the bottom. `bedVisibility` at 0.88 meant shallow water contributed 12% of its own colour
and the shelf rendered as wet sand.

**Rule.** Composite properly. Sample the opaque texture and apply Beer-Lambert transmission —
down to the bottom and back up, with red absorbed about six times harder than blue. Bright sand
under three metres comes back cyan and under fifteen comes back deep teal, which is the reference
gradient, and the aircraft shadow lands on the SEABED for free.

### Two things that must share a number, holding two numbers.

The slot corridor test (which tells the radial sweeps where to leave a hole) and the slot mesh
(which fills it) each computed their own start distance. They disagreed, so the channel began out
in the pool and left a free-standing column of rock standing in the water.

**Rule.** When two pieces of geometry must meet, they read the same field. `SlotCorridor.AlongStart`
is now the single number, and `GeneratedMeshTests` asserts no slot vertex is inside it.

### A gate that forced bad art.

The wall-brightness criterion names one region. It was implemented as "every region whose name
starts with `wall`", which forced the sunlit face and the shaded face into one narrow band — a
ratio of at most 1.38. The only way to satisfy that is to collapse the key light, and the build
that passed it hardest rendered the cove as a flat, sunless grey clay model.

**Rule.** A gate that gets harder to pass as the picture gets better is a broken gate. Fix it in
the open, in `DECISIONS.md`, in a separate commit from the art. See the two criterion changes
recorded there.

### A probe that inverted when the thing it measured got stronger.

`crown:underside` sampled "crown" at a fixed height near the rim. Steepening the overhang put
that fixed height *on* the overhang, so the gate fell from 3.66 to 1.79 and looked like a
regression at the exact moment the overhang improved.

**Rule.** Measure extrema by scanning, not by guessing where they will be.

## Paid for in the signed-distance rebuild

**Surf saturates at zero depth, so the sheet paints dry land white.** `foam = 1 - depth/width`
is 1 for *every* width when depth is 0. The water sheet covers the whole world including the
land, so every part of it lying over dry ground painted itself pure white. This produced a
blown white ring round the island that survived — and defeated — a dozen theories in turn: the
seabed shelf, the shelf depth, the shelf colour, the seabed albedo, the exposure, the sun
glitter, the grazing sky tint, the fog, the ambient, and two different attempts to clip the
water sheet (one of which stepped the shoreline, the other of which opened windows onto bare
seabed). Narrowing the surf band can never fix it, because at zero depth the term does not
depend on the width at all. Surf needs water: multiply by `smoothstep(0, 0.35, depth)`.

**Offsetting a curve inward by more than its radius of curvature always cusps.** The cliffs are
swept along the shoreline at `contour + normal * offset`. Where the contour curves toward the
normal with a radius smaller than the offset, the swept surface folds through itself and emits a
wedge of triangles — which on a hundred-metre face is a blade of rock standing free in the
lagoon. The lagoon outline carried a thirteen-lobe noise term with a radius of curvature about
21 m against a 22 m overhang; it could not have worked at any amplitude. It survived softening
the flute and buttress gradients, rate-limiting the offset along the shore, smoothing the
contour normals, and deleting every scatter object in the scene. Fix it at the source by
lengthening the shortest wavelength, and clamp the offset to a fraction of the local curvature
radius as a backstop.

**`RenderSettings.ambientIntensity` does nothing under `AmbientMode.Trilight`.** It only applies
to `AmbientMode.Skybox`. The tunable existed, was logged proudly on every build, and controlled
nothing — so cutting it by 37% changed the render by exactly zero and made a real cause look
eliminated. A dead tunable is worse than no tunable. Apply it by hand into the three colours.

**A sign error in a shared accessor moves every consumer at once.** `WallRadius` added the
profile offset where it had to subtract it. Around the lagoon the shoreline normal points
inward, so the rock stands out OVER the water and the pool is narrower than the aperture. Every
caller believed the pool was 17 m wider than it is: the camp was pitched past the waterline, the
aeroplane moored inside the cliff, and the amphitheatre camera was placed inside solid rock,
where it rendered as two enormous blades of stone standing in front of the beach.

**Colour-code the meshes, and colour-code the shader's additive terms.** When a render contains a
shape or a band you cannot identify, hypotheses are worthless: four guesses about the blades
cost four build cycles and all four were wrong. Painting each landform mesh a flat distinct
colour named it in one build. Painting each of the water's additive terms a different primary —
surf red, grazing sky tint green, deep scatter blue, transmitted seabed neutral — named the
white ring in one build, after a dozen cycles of reasoning had failed. Keep both diagnostics.

**A gate calibrated to one composition measures nothing after the composition changes.** The
fixed pixel regions in `shot_stats.py` were calibrated against an older landform; after the
rebuild they sample canopy where they used to sample wall, and their numbers swung wildly while
the picture was improving. Re-derive sample regions when the thing being sampled moves.

**A version guard cannot default to "current".** The config asset carries a `CodeVersion` so the
builder can rebuild it when a C# default changes. The field has to default to 0, not to
`CodeVersion` — Unity gives a newly added serialized field its C# initializer when it loads an
asset saved before that field existed, so initialising it to `CodeVersion` makes every stale
asset claim to be current, and the guard reports success on exactly the case it exists to catch.

**A winding gorge seen from its mouth shows interlocking spurs, and they look like a bug.**
Four tall tapering blades appeared to stand in the inlet in the through-the-arch frame. They
survived softening the cliff gradients, rate-limiting the offset, smoothing the normals,
clamping to the local curvature, clamping to the opposite shore, clamping the rock lip,
switching the normal to the field gradient, deleting every scatter object, sweeping with ZERO
offset, and deleting the arch. They were never a defect: the inlet walls wobble, and from a low
viewpoint looking two hundred and forty metres down the channel each nose is seen end-on with
water visible past it. The proof was one top-down render with the arch disabled -- the channel
is empty. Ten build cycles went into the blades and none into checking whether they were real.
When a suspect shape survives every fix, the next move is to establish whether it is a defect
at all, and a plan view answers that in one build.

---

## Paid for in the Unity to Unreal bridge — 2026-08-30

**A coarse `try/except` around a block of settings imports the DEFAULTS and says nothing.**
The Interchange pipeline was configured inside one `try`. A single deprecated property threw,
the handler swallowed it, `task.options` was never assigned, and the island imported with
default settings: Nanite ON, so `get_num_vertices(0)` reported the decimated fallback — 663
vertices standing in for 299,095 — and the mesh looked catastrophically broken when it was
merely in the wrong representation. **Rule.** Set each property on its own and record the
outcome per property. Engine APIs get renamed between versions; a set that fails has to be
visible, not fatal and not silent.

**A gate that reads a property which does not exist reports the same answer forever.**
`gate_vertex_colors` read `StaticMesh.has_vertex_colors`, which is not a UE 5.8 property. The
read threw, the handler returned `False`, and the gate reported "no vertex colours" through
three runs regardless of the truth — including the runs where the colours were fine. It is
the D1 lesson again in a new place: a gate that cannot distinguish pass from fail is worse
than no gate. **Rule.** A gate must be able to fail *and* pass for the right reason. Verify
vertex data by RENDERING it, not by asking the asset.

**Never carry data in a UV channel across an engine boundary.** Unity carries water depth in
`UV0.x`, in metres. glTF puts the UV origin at top-left and importers flip V and rescale to
suit themselves, so 47.3 m arrives as -46.3 with nothing anywhere to notice. Depth crosses as
a **seabed height texture sampled by world XZ** instead — exact, and needing no convention to
be agreed. Vertex COLOUR is safe because nothing transforms it; positions are safe because the
transform is known. UVs are not.

**Compose two handedness conversions on paper and the world comes out mirrored.**
`GlbWriter` negates Z (Unity is left-handed, glTF is right-handed); Unreal's importer then
applies its own. The composition was assumed rather than measured, so `UE_Y = +Unity_Z` when
it is `UE_Y = -Unity_Z`. Every camera and all 14,204 scatter instances landed on the mirrored
side. On a roughly symmetric island that still looks like trees on land from the air — it only
became visible in the cove framing, where the camera ended up inside the far wall. **Rule.**
Measure the mapping off an imported asset with a known asymmetric bounding box, put it in ONE
function, and have everything import that.

**A tuple of three floats carries no units and no order.** The framings were written
`(x, z, up)` while the conversion expected `(x, up, z)`, which put the cove camera five metres
east instead of five metres above the water — inside the seabed, looking at the underside of
the pool floor. **Rule.** Build coordinates from named locals, and say the order in the
docstring.

**A Python script in the editor holds the game thread, so nothing is ever drawn.**
Move a camera, ask for a capture, and the result is a black frame — delivered as a perfectly
valid 440 KB PNG, because black noise compresses to about the same size as a picture. File
size does not catch it; luma does. **Rule.** Render from a post-tick callback that does one
step per frame, and gate captures on mean luma, never on byte count.

**Placing actors and saving them are different things.** `save_current_level()` returned
without error and wrote a map containing ZERO of the ten actors just placed. The only symptom
was black renders, which reads as a lighting or capture fault and was chased as one for three
rounds. **Rule.** After saving, RELOAD and count what persisted. Saving is not something to
take on trust.

**Exposure compensation is not a brightness knob.** `AEM_MANUAL` derives exposure from the
camera's shutter/ISO/aperture, whose defaults are an indoor exposure; with a +10 EV
compensation on top, the first lit render came back uniform blown white and looked exactly
like a broken material. **Rule.** Lock exposure by pinning min and max brightness to the same
value, then tune the sun against the luma gates the project already grades on.

**The same mesh in two engines needs the same material ROLE, not the same material.**
The plateau was given the ground material, whose sand/seabed blend keys off vertex R. The
plateau's vertex R is 1.0, so it chose sand everywhere and the whole tabletop rendered as a
blown white blob — again looking like an exposure fault. Unity gives the plateau ForestFloor
and only the seabed Ground. **Rule.** Port the ASSIGNMENT table, not just the materials.

**glTF COLOR_0 as float is silently dropped by Unreal's importer.** The spec permits float, and
this writer used it for exactness -- baked sky visibility rides in vertex alpha and the whole
ambient model multiplies by it. Unreal imported the meshes with NO vertex colours and reported
nothing: correct vertex counts, correct bounds, correct materials, `IVCIO_REPLACE` applied "ok".
Every downstream symptom looked like an art problem, and two full days of lighting and material
work went into a scene whose ambient term was reading zero. **Rule.** Write COLOR_0 as
NORMALISED UNSIGNED SHORT. And verify vertex data by RENDERING it: a debug material whose
emissive is the channel, and a measured luma on the result. `M_Debug_VertexAlpha` did in one
render what three rounds of reasoning could not.

**A debug material left switched on is indistinguishable from a broken material.** The script
that swapped the cliffs to the vertex-alpha debug shader took its mode from `sys.argv`, which a
`-run=pythonscript` commandlet does not pass through. "off" silently did nothing, so four
consecutive renders were of the DEBUG shader while its black wall was blamed on the bounce term,
the AO term, the sun angle and the skylight in turn. **Rule.** Drive a debug toggle from a file,
never from argv, and print the material actually assigned in the result.

**Byte-identical statistics across a material change mean the change did not reach the render.**
Two renders with completely different cliff materials produced the same luma to one decimal.
That is not a coincidence to explain away; it is the measurement telling you the loop is broken.
Chase it before interpreting the picture.

**A fill sized to compensate for a bug outlives the bug.** The emissive bounce term was forced
to `max(amount, 1.0)` to rescue a cove wall rendering at rgb(10, 87, 127). That wall was dark
because Unreal was silently dropping float `COLOR_0`, so baked sky visibility arrived as zero.
The import was fixed; the oversized fill stayed. Sky visibility in the pothole is 0.048, so
`0.46 * (1 - skyVis)` added 0.437 linear to every cove surface — against a measured wall of
0.48, i.e. **86% of the wall's entire brightness, applied through Emissive**, which is unlit,
position-blind and direction-blind. The sun contributed the remaining 0.03. The measured result
was a lit:shade ratio of **1.04 on a wall in direct sunlight** — no form at all, a flat cream
shape, which had been read as a framing problem and nearly answered by moving the camera.
**Rule.** Every workaround gets an expiry check when the thing it works around is fixed. Write
down what a compensating constant compensates for, so the fix is findable from the constant.

**Statistics that average cannot see clipping.** Blown highlights passed every gate here. Mean
luma passed, because the patches are a small share of frame. Contrast ratio passed and in fact
*improved*, because p95 rises when highlights blow. Banding passed, because a flat white region
has no periodic signal at all. A clipped pixel has lost both its hue and its form — bedding,
flutes and parting seams collapse into one shape — and nothing that averages will report it.
**Rule.** Count dead pixels directly: all three channels at or above 250, gated at 0.2% of frame
so a genuine sun glint still passes. Test all three channels rather than luma, because a
saturated turquoise may legitimately pin one channel while a surface with all three pinned has
lost its colour.

**Multiplied noise octaves compound into impossible albedo.** Two tonal octaves at 1.12 and 1.06
multiply to 1.187, applied on top of a warmed base of 0.831 — an albedo of 0.987, brighter than
concrete and close to fresh snow. Each octave looks reasonable in isolation and the range is only
visible if you multiply the peaks. **Rule.** Cap the product at a physical ceiling (0.78 for
bleached limestone) rather than trimming each octave, so the noise keeps its full range
underneath and only the peaks that were going to clip are touched.

**A stale to-do outlives its evidence.** "Blown white patches where limestone joint noise clips"
was carried forward as a task across several rounds of work. When it finally got measured it was
`clipped 0.000%` on both renders — an earlier change had fixed it, and the to-do had never been
re-measured. Time was budgeted for it, and a diagnosis was written into a report. **Rule.**
Re-measure a defect at the moment you act on it, not at the moment you noticed it. A to-do list
carrying observations rather than measurements will keep sending you after ghosts.

**A lesson recorded in one file's comment does not protect the next file.** `place_foliage.py`
carries an accurate note that UE 5.8 exposes no `add_component_by_class` to Python, so a
component built and attached from a script never becomes a registered part of the actor. Two new
prop scripts were then written here using exactly that pattern — one actor carrying many
StaticMeshComponents — because the note lived in a file nobody had reason to open. It was caught
only by going to look for a *proven* spawn pattern before trusting an unproven one.
**Rule.** A finding that will bite the next script belongs in TRAPS.md, not only at its
discovery site. And before writing an engine call that has never run in this project, go read how
the working code does the same thing. The working shape here is one `StaticMeshActor` per piece,
with parenting done by arithmetic.

**A gate calibrated on a guess blames the wrong subsystem.** The water-share gate was written
with a brightness floor of 30, and reported the cove frame as 23.4% water against a 30% minimum —
a framing failure. The framing was correct: the water covers 45.3% of that frame, and the floor
was simply excluding a pool dark enough to fall under it. Running the same measure on the
reference image settled it in one step: the reference reads 47.4% at a floor of 16 or 30 alike,
so the threshold was never load-bearing for the reference and was load-bearing for the render.
**Rule.** Calibrate a new gate against the reference before trusting it against the work. A gate
that fires on the wrong subsystem costs more than no gate, because it sends the next hour into
the wrong file.

**The numbers can improve while the picture gets worse.** One change set moved `lit:shade` from
1.04 to 1.64 — passing a gate that had never passed — and moved reference similarity from 23.7%
to 32.0%. The frame it produced was visibly much worse than the one before it: a dark mottled
wall over a posterised sheet, with severe barrel distortion. Every reading was honest about its
own dimension; composition genuinely improved, which is what the similarity score saw. None of
them could see that the result was ugly. **Rule.** The picture is the deliverable and the gates
are instruments, not judges. Open every PNG, every time, including — especially — the ones whose
numbers went up.

**A script that SAVES the level must first LOAD it, or it saves whatever the editor opened with.**
`place_camp.py` spawned 68 actors and saved. It never loaded `L_UnityIsland` first, so it spawned
into the empty default map the editor boots with, and `save_map(world, LEVEL)` then wrote that
empty world *over* the real one. The island, the water, the sun, the sky dome and 14,204 foliage
instances were replaced by 68 planks. Both renders came back pure black, and the 38 KB files sat
comfortably above the `kb >= 20` black-frame gate. **Rule.** Any step that writes the level opens
with `load_level(LEVEL)` against the fixed path. `place_foliage.py` already did this; the pattern
was there to copy and was not copied.

**A step that verifies only what it added cannot notice what it removed.** The same script
reported `ok: True` — it counted 65 jetty pieces and 3 tent pieces, found exactly what it had
spawned, and passed. It was at that moment holding the only 68 actors left in the world. Every
other step in the pipeline had reported success too, because each had run before the damage.
**Rule.** A step that can destroy the scene must prove the scene still exists: check for the
meshes and lights it did NOT create, by name, and fail if they are gone. Self-verification that
only looks at your own output is how a script congratulates itself on an empty world.

**"No black frames: kb >= 20" is not a black-frame gate.** A 1920x1080 frame of pure black
compressed to 38 KB and passed, because PNG noise and the alpha channel keep even an empty frame
well above any plausible byte floor. The luma gates caught it — mean 0.0, p05 0.0, p95 0.0 — but
the gate whose NAME says it catches black frames did not. **Rule.** Gate on the pixels, not on
the file size. Byte count only ever proved the file was written.

**The sun was ninety degrees out from the first render to the fortieth, and a gate watched it the
whole time.** `build_level.py` set the directional light's yaw straight from the configured
compass bearing: `rot.yaw = bearing`. That reads as obviously right and is wrong once the axis
mapping is carried through. A Unity bearing B puts the sun at horizontal `(sin B, cos B)`, so
light TRAVELS along `-(sin B, cos B)`; mapped to Unreal (`X = x`, `Y = -z`) the travel vector is
`(-sin B, cos B)`, whose atan2 is **B + 90**.

Measured from the light's own readback: with the config asking for bearing 200, the sun sat at
bearing **110**. The cove opens on bearing 20, so the wall every cove render points at was lit
edge-on at best and mostly backlit. That is why that frame stayed dark through an exposure
rebuild, a fill-light rebuild and four rounds of material work, and why the cliffs measured
rgb(38.6, 67.2, 85.1) — B > G > R, blue limestone — they were lit by sky because they were barely
lit by sun at all.

There WAS a readback gate on the sun, added earlier and passing every run. It checked
`forward.z < -0.2`. That only ever proved the sun pointed DOWNWARD. Nothing checked which way
round the compass it pointed, and a sun can be perfectly, verifiably descending while shining
from the wrong quarter of the sky.

**Rule.** A readback gate must reconstruct the QUANTITY THAT WAS ASKED FOR, not a property that
merely correlates with it. The gate now converts the forward vector back into a Unity bearing and
fails if it differs from the requested bearing by more than 2 degrees. When a value crosses a
coordinate-system boundary, verify it in the units it was specified in — the round trip is the
only honest check, and "it points down" was never that check.

**A tunables file that `update()`s over the code defaults will silently win, and you will tune the
wrong copy for hours.** `build_level.py` defines its look defaults in a dict and then does
`d.update(json.load(open("look_tunables.json")))`. That is a deliberate and good design — tuning
is a loop, and editing code between renders invites stray changes. But the override is invisible,
and this session edited `sun_intensity` in the code from 3.0 to 10.0 to 18.0 across three full
render cycles while the JSON held **3.2**. The sun never moved. Three sets of conclusions were
drawn about lighting from frames in which the lighting had not changed, and the effort went into
explaining why "raising the sun" had not helped. `fog_density` went the same way: 0.011 in code
against 0.001 in the file.

The tell was present and was read straight past: the result JSON reported `requested_elev: 46.0`
while the code said 64.0. A value echoed back that disagrees with the value you just typed is the
whole ballgame.

**Rule.** When a config layer can override another, make the override REPORT ITSELF: record every
key where the file differs from the code default, and put it in the result. And when a readback
disagrees with what you just set, stop and find out why before interpreting a single pixel —
that disagreement is never noise.

**Exposure set on the PostProcessVolume does not reach a viewport screenshot.** `render_shots.py`
aims with `set_level_viewport_camera_info` and captures the editor viewport, and the editor
viewport applies its own fixed exposure. Three mechanisms were tried across three render cycles:
`auto_exposure_min/max_brightness` on the unbound volume, `auto_exposure_bias` on the same volume
(with the override bits re-asserted, and **read back off the actor as -1.3219**), and the console
variable `r.EyeAdaptation.ExposureOffset`. All three reported applied, one of them verified by
readback, and all three produced byte-identical frames.

**Rule.** A readback proves the value was stored. It does not prove the value is READ by the thing
you are measuring. When a verified write changes no pixels, the next question is not "did it
apply" but "does this control have a path to this renderer at all" — and the answer arrives faster
from asking what the capture actually renders through than from a fourth way of setting the same
field. Per-shot exposure here needs a real CameraActor with its own post-process settings, not a
volume the viewport ignores.

**When two shots want opposite things from one rig, change WHICH light does the work, not how
much light there is.** The cove is a shaded pothole and wants more light; the aerial's contrast
lives in a DARK SEA, so the same sun that lights the cove destroys it — measured as aerial 64.3%
/ cove 30.2% at sun 3.2, against 22.0% / 43.1% at sun 18. The resolution is geometric rather than
numeric: the warm fill points UP, so it illuminates vertical and down-facing surfaces (the cove
wall, the overhang) and barely touches a sea surface whose normal also points up. Raising the
fill and leaving the sun alone moves one shot without moving the other.

**FOV was declared per shot and never applied — every render in this project used the viewport
default.** `render_shots.py` carried a `fov` on each shot, echoed it into the result JSON, and
aimed with `set_level_viewport_camera_info`, which takes only a POSITION and a ROTATION. The
number went nowhere. A change from 106 to 88 degrees was made and reasoned about, and the barrel
distortion blamed on 106 degrees was the untouched default of 90. **Rule.** A value that appears
in a config and in a result is not thereby applied; find the call that consumes it. If no call
consumes it, the number is documentation, not configuration.

**Auto-exposure never reaches an editor-viewport capture; the colour grade does.** Five separate
routes were tried across five render cycles — `auto_exposure_min/max_brightness` and
`auto_exposure_bias` on the PostProcessVolume, the `r.EyeAdaptation.ExposureOffset` console
variable, then bias on the camera component, then the multiplier moved into the camera's own
min/max clamp. Several were confirmed by reading the value back off the actor. Every one rendered
byte-identical, because the editor viewport supplies its own exposure.
`color_gain` — a plain multiply in the grading block — worked on the first attempt, and so did
`color_contrast` and `color_saturation` on the same camera.
**Rule.** When a verified write changes no pixels, stop varying the field and change the CHANNEL.
Find a control that is already demonstrably reaching the frame and use that one; the fourth way of
setting an ignored property is still ignored.

**One rig cannot serve two shots, and a per-shot grade is what dissolves it.** The aerial's
contrast lives in a dark sea and the cove is a shaded pothole that needs light, so for a whole
session every global change traded one shot against the other: means of 48.2 / 41.6 / 37.6 / 32.5
across the sweep, never both. Putting a real CameraActor in the level and giving each shot its own
FOV, contrast, saturation and gain took the mean from 43.7% to **65.4%** in three render cycles —
aerial 69.9%, cove 61.0% — with no change to a single light. **Rule.** When two outputs want
opposite values from one control, the answer is usually another control, not a better compromise.

**Blue rock under a blue sky is not necessarily lit by the sky.** `cliff_lit` measured
rgb(38.6, 72.0, 87.0) — B > G > R on a limestone whose albedo is cream (0.83, 0.76, 0.61) — and
the obvious reading was that a real-time-capture skylight IS the sky, so it is blue, so it was
colouring the rock. A whole cycle went into shifting the balance away from it: skylight 0.85 to
0.45, sun 3.2 to 5.5, zenith desaturated. The mean fell from 65.4% to 54.8% **and the cliffs
stayed blue**, at rgb(70.9, 91.7, 102.2).

Setting skylight AND fill to zero and rendering with sun alone settled it in one pass: the cliffs
were still blue, at rgb(68.6, 90.0, 93.4). The sky light was never the cause. The height fog's
`fog_inscattering_luminance` is (0.42, 0.56, 0.70) — blue — starting at 250 m, and the island sits
at 760 m, so every cliff was being viewed through 510 m of blue veil.

**Rule.** Turn the suspect OFF rather than turning it down. A null test costs one render and is
decisive; adjusting a suspect and re-measuring cost two cycles here and never distinguished
"reduced the cause" from "reduced something innocent". When several sources could produce an
effect, the cheap experiment is the one that removes candidates entirely, not the one that
rebalances them.

**Four wrong diagnoses, then one null test.** Hard-edged teal and white patches covered the cove
pool. Each of these was diagnosed, implemented, rendered and measured, and every one left the
patches untouched:

1. **The ripple roughness field.** Its 4.5 m wavelength matched the patch size on screen almost
   exactly. Narrowing the range from 0.055–0.170 to 0.078–0.118 changed nothing. A coincidence
   of scale is not evidence.
2. **The depth texture's mip chain.** A 20 km water sheet at a grazing angle does select a coarse
   mip, and mip 4 is 6.25 m per texel — again close to the patch size. Disabling mips: no change.
3. **Foliage shadows**, dismissed early because the patches are BRIGHTER than their surround and
   shadows darken.
4. **The seabed seen through clear water.** Its sand/rock albedo step is 4.5:1 across an
   effectively binary per-vertex mask, which really does produce triangular gradients. Softening
   it to 1.9:1 changed nothing and cost 4 points of score.

The null test took one render: a flat, fully opaque, single-colour water material. **The patches
were still there.** That eliminated the water, everything beneath the water, and the depth chain
in one step — and corrected the polarity that had ruled out the true cause. The DARK navy was the
shadowed majority; the lighter patches were where sun reached the pool through gaps in the canopy
on the rim. It was hypothesis 3, discarded because the sign was read backwards.

**Rule.** After the SECOND failed fix, stop proposing causes and start removing them. A null test
that flattens a whole subsystem is worth more than any number of plausible adjustments, and it is
usually cheaper than the fixes already attempted. And when an explanation is rejected on a
qualitative argument — "shadows darken, these are bright" — check which region is the exception
and which is the rule before discarding it.

**A shoreline effect sized for a shoreline the terrain does not have.** The surf term is
`saturate(1 - depth/width)^2`, which assumes water reaching zero depth against the rock. This
island's water never does: the shelf fix set the inner shelf to 3.5 m and `shelfMinCover` holds
the whole fringe at 0.8 m or deeper, so the shallowest water anywhere is 0.8 m and the shoreline
proper is 3.5 m. At a width of 2.6 m the term evaluated to **0.13 of full strength exactly where
surf should be strongest**, and no amount of brightening the foam colour or widening the band to
5.5 m made a visible collar — the multiplier in front of it was the problem, not the colour
behind it. At 12 m it reads 0.87 at the fringe and 0.50 at the shoreline, and the collar appears.
**Rule.** Before tuning an effect's strength, check the RANGE OF THE INPUT it is actually fed.
A falloff calibrated against an assumed 0-to-N metres does nothing useful when the real data
occupies 0.8-to-11. The three-line arithmetic that catches this is cheaper than one render.

**Two self-consistent conventions, one of them wrong — and only a render can tell them apart.**
After the sun was found to be 90 degrees out, a compass gate was added that reconstructs the Unity
bearing from the light's forward vector and fails above 2 degrees of error. It passed, reporting
`actual_bearing 200.0, error 0.0`, every run.

The cliffs kept measuring B > G > R. The skylight was ruled out by a sun-only render; the fog was
found and fixed; they were still not cream. Then the camera was swung to bearing 20 to chase
glitter, and the cliffs turned **cream and plainly sunlit in one frame** — meaning the faces
pointing toward bearing 20 were the lit ones, while the config and the gate both said 200.

The gate is not broken. It is internally consistent and it verifies a real round trip. It simply
agrees with the convention where the bearing names the direction light TRAVELS, while the config
means the direction the sun SITS IN. Both are defensible; they differ by 180 degrees; and no
amount of checking the maths against itself distinguishes them, because the maths was never
wrong.

**Rule.** A round-trip gate proves a value survives a transformation. It cannot prove the value
means what you think it means. For any quantity with a sign or direction convention, the
acceptance test has to be a rendered consequence — which face is lit — and not another
calculation. Once the convention was known, moving the SUN rather than the camera lifted the cove
from 60.1% to 64.0% in a single change, its largest jump of the project.

**Water lit only by its albedo will never match a reference, and a reflection capture will not
fix it in forward shading.** The open sea sat at rgb(9, 29, 50) -- dark and saturated -- against
a reference of rgb(62, 71, 78) and rgb(35, 46, 54), pale and nearly neutral. Four deep-water
constants were measured across the whole range (darker, lighter, neutral, bracketed) and none
moved the palette score by more than a point, which ruled out the albedo. A SphereReflectionCapture
was then added and measured: the sea came back at rgb(9.4, 28.8, 49.9) against rgb(9.3, 28.7,
50.0) without it — identical to a tenth of a level — because this project renders forward for
PSVR2, so there is no SSR and the capture never reached the material.

**The fix needs no capture at all.** The sky here is a known analytic gradient, so the water can
evaluate the SAME gradient along its reflected view vector and blend by Fresnel. That took the
aerial's palette match from 43.6% to **58.7%** and the frame from 76.1% to **80.1%** — the single
largest gain of the project, and larger than every lighting change combined.

**Rule.** When a surface's colour is dominated by what it reflects, reproduce the reflection
rather than the surface. And when the engine's reflection path is unavailable, check whether the
environment is something you can evaluate directly: a procedural sky is a function, and a function
can be called from the water as easily as from the dome.

**Contrast and palette are not independent, and the two shots disagree about it.** Pushing the
aerial's grade contrast from 1.638 to 1.836 raised its palette match from 50.6% to 58.7% as a
side effect — expanding the tonal range spreads pixels across more Lab cells. Applying the same
move to the cove did the opposite: at contrast 0.870 its ratio blew to 11.88:1 and colour FELL
from 36.8% to 32.0%. The aerial has a wide subject range to spread; the cove is one wall and one
pool, so expanding it just drives both toward the ends. **Rule.** Do not carry a grade insight
between shots without re-measuring; "more contrast helps colour" is a property of a histogram,
not of a grade.

**The obvious structural blocker was not the blocker, and only building it proved that.** The
cove frame sat at ~64% for an entire session, and the standing explanation was its enclosure
ratio: a 112 m wall around a 53.6 m pool, ratio 2.09, from inside which no camera and no normal
lens gets water, wall and sky into one frame. That geometry is real and was verified three
separate ways. It was quoted as the reason the frame could not improve, and it was very nearly
accepted as permanent.

Lowering the rim to 76 m — ratio 1.50 — was built, exported, imported, rendered and graded with
both shots retuned. **It made the cove worse: 64.0% to 56.1%, with its palette match falling from
36.8% to 28.0%.** A lower rim lets more sky into the frame and less water, and the reference cove
is water-dominated: its six most-occupied colour cells are all teals and blues. The tall wall was
never what held that frame back.

**Rule.** A constraint you have proved geometrically is still only a constraint on ONE thing. It
does not follow that relieving it improves the outcome, because the metric may be dominated by
something else entirely. Before accepting a structural limit as the reason for a plateau, change
it once and measure — the experiment costs a cycle and either removes the excuse or converts it
into evidence. Criterion #1 now stands at 2.09 on evidence rather than on default.

**Two honest instruments can disagree, and you have to say which one governs.** A practical point
light rigged inside the cove put all three long-standing wall gates into band for the first time
in the project — `wall_lit` 138.0 against a 130-180 band, `wall_shade` 108.1 against 95-150, and
`lit:shade` 1.28 against 1.25-2.10, a gate that had failed every single run. By `shot_stats.py`,
the absolute instrument, that frame was finally correct.

By `compare_to_ideal.py` it got worse: 64.0% to 51.2%. Both readings are right. Brightening the
wall makes the frame MORE wall-dominant in Lab terms, and the reference cove is water-dominated —
its six most-occupied colour cells are all teals and blues, and none of them is rock.

**Rule.** When two instruments disagree, do not average them and do not quietly pick the
flattering one. Name which one answers the question actually being asked — here the brief is
stated in "% of reference", so similarity governs and the absolute gates lose — and record the
disagreement, because the other instrument is not wrong and the next brief may be phrased the
other way. The light stays in the level at intensity 0, so switching it back on is one number.

**A sampler type that disagrees with the texture's compression is a COMPILE error, and an unlit
material that fails to compile renders black.** `T_Cloud_Mask` is imported as `TC_MASKS` (right —
it is data, not colour) and the material sampled it with `SAMPLERTYPE_LINEAR_COLOR`. The sky dome
rendered `rgb(0,0,0)` **exactly**. Because the skylight here is a real-time capture of the scene,
a black dome means near-zero ambient, so the failure did not stay in the sky: every surface in
both frames went dark with it and the frame mean fell 132 → 47.

Every diagnostic said the material was healthy — dome present, visible, correct mesh and
material, two-sided, unlit, **emissive connected**, 65 expressions, gradient endpoints bright,
`ok: True`, zero recorded errors. All of that was true. The graph was fine; it simply never
compiled, and nothing in the Python API surfaces that.

**Rule.** When you add a texture sample, set the sampler type from the texture's actual
compression setting, and treat "material built successfully" as saying nothing about whether it
COMPILED. The tell for a compile failure is a surface at exactly `rgb(0,0,0)` or the checkered
default — not an odd colour. And when an unlit/emissive surface goes black in a scene lit by a
captured skylight, suspect the sky first: it is the one material whose failure darkens
everything else.

---

**A texture that is generated and imported is still not necessarily SAMPLED, and nothing warns
you.** Trap #86 above was one instance; auditing all five authored textures after it found two
more, each failing at a different link in the chain:

| texture | generated | imported | sampled | reaches pixels |
|---|---|---|---|---|
| `T_Limestone_Karst_D/N` | yes | yes | yes | yes |
| `T_Cloud_Mask` | yes | yes | yes | **no** — sampler-type mismatch, silent compile failure (#86) |
| `T_Sand_Grain_D` | yes | yes | **no** | no — no material references it at all |
| `T_Water_Ripple_N` | yes | yes | yes | yes — healthy (see the correction below) |

**Then a fourth trap, one level up: measuring a normal map on ONE channel.**
`T_Water_Ripple_N` was recorded here as "near-blank" on the strength of R having sd 0.0116 with
p5–p95 spanning only 0.478–0.522. That reading was wrong, and the way it was wrong is the lesson.
The ripple bands run nearly horizontally (`WATER_BAND_A = (2, 12)` — 2 cycles across x, 12 across
y), so almost the entire surface gradient lives in **Y**. Measured properly the map is healthy and
matches its design: R sd 0.0116, **G sd 0.0432**, slope median 4.3° / p95 8.8° / max 11.8° against
a designed peak of 11.6°.

**Rule.** A tangent-space normal map is a vector field, not three images. Judge it by the slope
magnitude `hypot(2(R-0.5), 2(G-0.5))`, never by one channel's spread — an anisotropic map (ripple
bands, bedding, brushed metal, anything directional) is *supposed* to be flat in the channel across
its lay, and calling that "blank" sends you to repair a working file.

**Rule.** `gen_textures.py` already measures `mean`, `sd` and `tile_m` for every texture and
writes them to `exports/textures/generated_textures.json`. Nothing reads that file. A material
that hardcodes an assumed amplitude — `LIME_KARST_CONTRAST` was calibrated against an assumed
±0.16 sd when the file actually carries 0.091 — is asserting something about a texture it never
checked. Read the manifest, and assert the statistics you tuned against. Note that the manifest's
own `sd` is a per-texture luma figure and carries the same one-number caveat for normal maps.

---

**A procedural surface with no directional light on it renders FLAT, and it looks like a broken
material, not a broken light.** The cove render showed the wall as a smooth tan expanse — no
bedding courses, no karst, ledge trees standing on it like stickers — while the *same mesh* with
the *same material* (`SM_Cliffs` / `M_Island_Limestone`) showed clean bedding strata in the
aerial. Three cycles were nearly spent on the limestone material.

The material was never the problem. Bedding relief reads through **shading** — relief × direction
— so a wall lit only by a blue sky ambient has nothing to shade with. The one number that said so
was already on the report: `lit:shade ratio 1.09` (band 1.25–2.10). A ratio near 1.0 means there
is no directional light on the subject at all, and every other symptom followed from it: the wall
sat at luma 87 instead of 130–180, `rgb` came out `[78.7, 88.6, 96.7]` (B > G > R — *blue*
limestone), and 0.00% of the frame exceeded V0.90 because there was no sunlight in it to exceed.

The cause was geometric and could have been computed without rendering anything: the cove rim at
r = 62 m and height 112 m subtends **atan(112/62) = 61°** from the pool centre, and the sun sat at
elevation 56. A pothole whose walls subtend 61° is in permanent shadow under any sun below 61°.

**Rule.** Before blaming a material for a flat surface, check `lit:shade` for that region. Near
1.0 means you are looking at an unlit surface and no amount of albedo, normal or texture work
will change it. For an enclosed landform, compute the rim's subtended angle from the viewpoint
and compare it to the sun elevation — that is a one-line calculation that settles it before a
ten-minute rebuild.

---

**Running PART of the material pipeline silently reassigns meshes to the wrong materials.**
`rebuild_and_render.ps1` says "ORDER IS LOAD-BEARING" about the level being recreated; there is a
second, quieter reason. `make_materials.py` owns the mesh→material assignment table, and it
assigns the Water mesh to `M_Island_Water`. `make_water_simple.py` runs later and reassigns it to
`M_Island_WaterSimple`, which is the material the whole water look actually lives in.

Running `make_materials.py` on its own — to pick up an edit to one unrelated material — therefore
leaves the sea on a material nothing has tuned in months. The render came back with the ocean as
flat grey corduroy, gates 8 → 14, and `wall_lit` at luma 9.1, because the sea is most of both
frames and the capture skylight gathers from it. `materials_result.json` recorded `ok: false` with
an **empty** `errors` list and one entry in a separate `failures` key
(`assign.Plateau: material M_Island_ForestFloor was not built` — that one is expected, since
`fix_plateau_material.py` builds it afterwards), so the real damage was not reported at all.

**Rule.** Never run `make_materials.py` alone. Anything downstream of it in
`rebuild_and_render.ps1` that performs an ASSIGNMENT must run after it —
`fix_plateau_material.py`, `add_bounce_and_canopy.py`, `make_two_sided.py`,
`make_water_simple.py`. And read `failures`, not just `errors`, in `materials_result.json`: they
are different keys and `ok: false` can come from either.

---

**The sun's config bearing is the bearing light comes FROM. There is no inversion.**
`breadth-first-state.md` carried a note that "sun 3.2 @ bearing 65 ... actual light comes FROM
~bearing 245", i.e. that the config value was inverted. It is not, and `build_level.py` says so
directly: a Unity bearing B puts the sun at horizontal (sin B, cos B), so light TRAVELS along
-(sin B, cos B) — arriving FROM B. The `yaw = bearing + 90` in that file is the Unity→Unreal axis
mapping (X = x, Y = -z), not a compass inversion, and it is the fix for a real 90° error that is
documented above.

The stale note mattered: it made "bearing 65" read as "light from the south-west", when it meant
light from the north-east, which is the side the cove wall's own rock blocks. Marching a ray from
a visible wall point (17, 47, 20 m) toward bearing 65 at elevation 66 hits cliff at r = 66 m —
that wall was in shadow by geometry, and no exposure or fill change was ever going to light it.

**Rule.** Verify a sun by the geometry, not by a remembered convention: take a point you can see
in the render, march toward the sun, and check whether the ray clears the landform. That is a
dozen lines against `island.glb` and it answers in seconds what four render cycles could not.

---

**A gate that cannot RUN is worse than a gate that is wrong.** Adding a third shot
(`ue03-aerial-into-cove`) revealed that five gates produced *no result at all* on it, because
`shot_stats.REGIONS` had no entry for the new shot and the wall-pair and banding gates iterate
over named boxes. Three more gates — frame contrast, subject framing — were guarded by
hardcoded shot-name lists (`ref02-…`, `ref05-…`, `diag01-…`) that match nothing in the current
shot table, so they had been firing on no rendered frame for an unknown length of time. The
summary line said "N gates failing" and looked healthy while the new frame's rock was never
measured and its tonal range sat at 32:1 against a reference's 6.7:1.

A wrong gate argues with you. A skipped gate agrees with you.

**Rule.** When a shot is added, the question is not "do the gates still pass" but "does every
gate still RUN". Check by counting: a new shot should produce the same NUMBER of gate lines as
an established one. Anything keyed by shot name — `REGIONS`, `BANDING_TARGETS`, paired-threshold
tables, and any `if shot == "..."` — is a place a new shot silently falls through.

---

**A threshold that cites the reference in its message is not the same as one derived from it.**
`rule 9` shipped as `te >= 6.0` with the failure message "needs >= 6 (references measure
18-22)". The message proves the author knew the reference numbers and still chose 6.0 by feel —
and 6.0 then survived several rounds of work as if it meant something. Three sibling gates in
the same file had been converted to per-shot tables derived from the paired frame; this one was
missed because it was already "passing-ish" and nobody re-read it.

**Rule.** Grep the gate file for bare numeric literals in comparisons. Each one is either
traceable to a measurement of a reference frame, or it is a guess wearing a number's clothes.

---

**Two fixed-PIXEL metrics were being compared across images of different sizes.**
`texture_energy` (16 px blocks) and `banding_score` (a 6–60 px period window) were run on
1672x941 reference frames and 1920x1080 renders alike. A 16 px block covers 13% less of the
SCENE in the render, so every texture comparison was biased against us by construction — while
the renders were being tuned to close exactly that gap. The block size now scales with image
height, anchored so the references still measure at 16.

**Rule.** Any metric with a length in pixels needs an explicit answer to "what does this length
mean in the scene?" before it is compared across two image sources.

---

**Read the WHOLE gate list, never `tail -N` of it.** Twice in one session I drew a conclusion
from a truncated gate report — once believing two cove gates had started passing when they were
simply pushed off the top of a `tail -10`, and once crediting a change with a fix it had not
made. The list grows as shots are added (three framings now produce far more lines than two
did), so a fixed tail silently drops the earliest shot's failures first.

**Rule.** `python tools\shot_stats.py --dir ... | sed -n '/--- gates ---/,$p'` — anchored to the
section header, so it cannot truncate as the list grows. A gate you cannot see reads exactly
like a gate that passes, which is the same failure mode as a gate that never runs.

---

**Block texture is an ABSOLUTE luma measure, so it fights three other gates at once.**
`texture_energy` is the std of luma inside a block, in display units. That has consequences that
cost several cycles before they were named:
- **Brighter is higher.** Any change that darkens a surface lowers its texture score even when
  it raises the surface's relative contrast — deepening the baked AO floor 0.55 → 0.30 improved
  occlusion contrast and made every texture number WORSE (cove 9.15 → 9.05, ue03 4.84 → 4.50).
- **Contrast raises it, but contrast is separately gated.** On the aerial, grade contrast 1.360
  took rule 9 to 6.88 of a needed 6.90 while pushing frame contrast to 12.44 past its 12.29
  ceiling. Two gates, opposite directions, one knob.
- **On a water-heavy frame it fights the SUBJECT gate.** Raising ue03's contrast darkens the
  pool, and a darker pool stops satisfying the water classifier (`b > r + 12`), so water share
  fell 45.7% → 33.3% → 23.7% as contrast rose. The texture gate closed by less than the subject
  gate opened.

**Rule.** Before spending a grade cycle on a texture gate, check the shot's tonal-range headroom
and its subject share first. If either is near its limit, the texture has to come from the
surfaces, not the curve — and say so in the state file rather than bracketing into the wall.

## Paid for in planning the game — 2026-09-04

### Two pipelines, five weeks, and a plane that cannot fly.
Both this repo's stills track and the sibling repo's Blender track spent their entire effort on
island appearance. The existing engineering spec put appearance at Phase 12 of 17; the work that
makes a game a game — a pawn, input, a flight model, water physics, a stereo frame time — sat at
53 lines of C++ and "never measured". The breadth-first method existed and was followed *within*
the stills; it was never applied *across* the product. **Rule.** The prime directive spans tracks,
not assets: no track rises above the current pass target while another sits below it, and the
first pass of any product is a walking skeleton the user can hold, before any polish anywhere.

### Look-dev shortcuts compound silently into a picture the game cannot show.
A different sun per shot, a per-shot grade and exposure, an emissive standing in for bounce, a
radial gate that keeps a term out of one framing, a FOV chosen to pass a share gate — each was
justified in its own DECISIONS entry and each was true. Together they produced renders that no
single-sun runtime can reproduce, and eight failing gates that measured a target the game will
never have. **Rule.** Capture through the renderer the product ships with, under the product's
own light, from the first pass. A shortcut that only a still can use is a debt, and the ledger
is `audits/2026-09-04-look-track-digest.md` §7.

### "The references were painted over frames of this island" — a claim added in the commit that made it.
It justified freezing the plan shape. The five images entered the repo in the same commit, with
no provenance, mtimes that predate the geometry they supposedly matched, and a gap list in the
same document saying the silhouettes do not match. **Rule.** A provenance claim needs an artefact
that predates it. Treat references as references (the user said so); measure against them,
never assume from them.

### Another agent in the same checkout.
A concurrent session committed and pushed from this working copy while a 1.4 GB LFS upload was in
flight; the ref update was rejected and the second push carried both sets of commits by accident.
**Rule.** One agent per working tree; claim the ACTIVE line in the state file; use `git worktree`
for a second session. Never resolve a rejected push with force.


### 2026-09-06 — sparse water planes smear vertex fog over nearby pixels

**Inspect `bComputeFogPerPixel` before retuning a washed-out translucent ocean.** The
20 km engine plane had fog enabled but computed only at vertices. WaterSpec0 reduced
reflections without fixing grey shallows; hiding the surface exposed dark seabed. Enabling
per-pixel fog alone darkened the aerial lagoon sample from116.5 to61.4 display luma,
with fresh-editor graph/parameter/MPC/scene equality. Native material851d935f is saved;
GPU cost still needs device measurement. G/scripts/game/water_fog.json and
repair_water_fog_mcp.ps1 own the setting. See G/docs/audits/2026-09-06-water-fog.
`CaptureViewport bShowUI=false` does not switch to Game View: focus the observed viewport
and G through Slate MCP before comparing, or editor collision proxies obscure the plane.
# 2026-09-06 — live instrument verification must include pixels

The six-dial derivative passes native asset summaries, component parenting, completed-data
readings and quaternion checks, but native SIE captures show only the two upper needles.
The three lower needles have enabled visibility, no distance culling, expected materials
and unit transforms. Their visual failure is still unresolved; do not count enabled flags
as rendered instruments. G/docs/audits/2026-09-06-live-instruments retains the evidence.

Unreal's float PI macro is insufficient for a double-precision axis constrained to unit
length. Combining cos(float-PI/6) with exact0.5 made the instrument quaternion slightly
non-unit and failed the strict north-wrap/face-basis checks. Use a consistent double basis
(sqrt0.75,0,-0.5 here); all6 Journey tests pass after that correction, without relaxing
the tolerances.

The first new Panel import expected zero UV channels and refused before saving. Explicit
metric face UVs made the saved seven-mesh import contract pass, but Panel and text-placard
nearly-zero tangent warnings remain. Source triangle areas/UV determinants are nonzero;
native tangent/corner correspondence has not been proved. These flat role materials have
no unique paint/lightmap atlas. Do not report those warnings as fixed.

ObjectTools.set_properties is an editor PostEdit path even for a PIE component. A temporary
Panel RenderInMainPass edit reconstructed the component, caused the instrument presenter to
lose its valid Panel parent, and correctly showed DATA INOP. The black depth silhouette from
that operation cannot isolate ordinary panel occlusion. StopPIE discarded the diagnostic;
map1124 stayed clean. Use a narrow native runtime setter/probe for future transient controls.

# 2026-09-06 — lower needles were falsely hardware-occluded

The later instrument-culling audit resolves the preceding render failure. Actual world
transforms and bounds were finite and correctly attached. Native SetHiddenInGame on Panel
alone kept the presenter valid but did not recover lower needles. Isolating the needles
recovered all five; hiding CockpitWell alone recovered only sideslip. With the full aircraft
restored, `r.AllowOcclusionQueries 0` recovered all five; returning it to1 reproduced the
failure. This establishes a hardware-query culling fault, not ordinary pixel depth occlusion
or bad telemetry. It does not identify an engine-level root cause beyond that path.

The bounded fix shares the Panel bounds across five needles and DATA flag at BeginPlay,
only after full-rotation/static enclosure checks against the Panel's own mesh box. Six
Journey tests pass; a fresh editor shows all five in close, nominal-eye and angled SIE views
with queries enabled. Map1124 and all seven mesh hashes stay unchanged. No global culling
disable, mesh offset, input, physics or Blender edit is involved. Small/broken lettering,
Panel/placard tangent warnings, moving flight readings and actual PSVR2 readability remain
open. See G/docs/audits/2026-09-06-instrument-culling. Never infer full cockpit quality from
this scoped needle-visibility repair.

For an explicit Game View capture, the installed native `LevelEditorSubsystem` exposes
`editor_set_game_view(True)` and `editor_get_game_view()`. Invoke through the fixed Unreal
MCP probe; the paired getter avoids blind G toggles or relying on CaptureViewport's UI flag.
Fresh editor30088 confirmed false→true and retained all five needles. The earlier diagnostic
frames remain SIE with editor decorations; `game-eye`/`game-close` are explicit Game View.

# 2026-09-06 — stronger lettering improves pixels but does not fix tangents

Blender author2 increases Panel legends to1.0cm and numbers to0.90cm in Arial Bold, with
shorter units and less tiny incidental text. All84 other objects and206 stay polygons are
preserved. A native font-bound probe finds no overlapping text boxes, and the matched
Unreal seat-eye image is clearer. Panel triangles drop33220→21896. New Panel e6a42d0c,
map494413d3; fresh editor30672 verifies the full saved world and working gauges.

The import still logs nearly-zero tangents/bi-normals. This rules out treating bigger text
as an automatic tangent repair. Existing flat role materials remain; exact native tangent
readback and actual stereo quality remain open. Use the new fixed instrument_lettering
tool; old instrument-scene guards deliberately expect their older Panel and must not be
weakened to make a current audit appear green. Evidence G/docs/audits/2026-09-06-instrument-lettering.
