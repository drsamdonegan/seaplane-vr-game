# The red flying boat

> Current authority (2026-09-05): this is a historical visual study, including an older
> glTF aircraft and Unity-named import paths. The playable runtime is Unreal only. Use
> [GAME-PLAN](../goals/GAME-PLAN.md), [GAME-RUNBOOK](../goals/GAME-RUNBOOK.md) and
> [GAME-STATE](../goals/GAME-STATE.md) for scope, sequence and current evidence, and the
> [seven-photo style brief](../../../seaplane-vr-game/docs/reference/style-2026-09-05/README.md)
> for the user's current reference set. Pixel-derived metre estimates and shot occupancy
> below are diagnostic observations, not required island or aircraft scaling targets.
> Curvature, red paint, plausible water contact and readable cockpit controls remain useful
> art cues. Validate them in the moving Unreal scene and PSVR2; a studio render or a
> shot-specific light/reflection adjustment cannot pass the product visual gate. The
> current S21 source candidate and its collision/integration limits are recorded in STATE.

All reference samples are from `docs/reference/ideal/ideal-02-cove-from-water.png` (1672x941),
3x3-averaged unless marked single-pixel. Plane bounding box in that frame: x 730-952, y 458-540.
Wingspan spans 222 px; at 12 m that calibrates ~18.5 px/m at the plane's distance. Fin tip to
float bottom is 79 px = ~4.3 m. The aircraft occupies ~13.3% of frame width. Current-render
samples are from `renders/unity_bridge/ue01-cove-from-water.png` (1920x1080), plane bbox
x 921-991, y 541-555 (~3.6% of frame width).

## What the reference actually shows

The single most important fact about this aeroplane is that it is not one red — it is a full
tonal instrument from near-white to near-black played on one paint job. Walk the cowl's top
line from nose to tail at y=487: the crown of the cowl blows out to `#fff7f1` (821,487) — an
essentially white, faintly warm specular bloom maybe 40 cm across — then rolls through salmon
`#fed0c3` (830,487) and `#f9a08d` (833,487) into the first honest lit red `#e14c42` (842,487),
and by the time the same surface turns 30 degrees away at y=492 it is a deep crimson `#9c2121`
(851,492) falling to `#6b090b` (848,492). Shaded red is `#370605` (824,510) and the crevices
under the cowl lip go `#0f0202` (822,500) — black with a red bias, never neutral black. This
is glossy painted metal under a hard sun: broad soft bloom on up-facing curvature (not a pin
highlight), fast saturation collapse toward the light, fast value collapse away from it.

The wings barely read as red at all from this angle. Their upper skins catch the sun almost
edge-on and blow toward peach-cream: `#fcdece` (798,500), `#f8c8b1` (852,502), `#fce9de`
(912,502) — only the wingtips fall back to a muted brick `#d4998d` (942,502), `#914f3f`
(954,502). Meaning: the sun-facing planes of this aircraft are within 15% of paper-white, and
if a render shows saturated red wing tops in this shot it is wrong. The undersides do the
opposite and pick up the pool: the fuselage belly in shade samples `#1f4548` (838,512) — a
teal, not a dark red — the water is bouncing cyan up into every down-facing shadow, while
under-wing shadow stays warm `#3c2c31` (870,507) where it faces the beach instead.

Secondary colours are quiet and few. The two floats are warm off-white aluminum — sunlit crown
`#f9f9ef` (866,522), cream flank `#d6ccba` (870,522), falling to blue-grey `#5a6066` (858,528)
and `#2e3032` (802,529) on the shaded float, with a hard dark waterline `#0a4242` (813,536)
where they cut the water. Struts and rigging are subpixel near-black maroon lines (`#110d0f`
at 812,509) with teal water reading straight through the truss gaps. The prop is stopped:
blades grey-olive against the beach `#a39f97` (803,474), near-black low `#110d0f` (812,509),
spinner dark maroon `#380b0a` (817,491). The fin is the darkest red mass on the plane —
`#3c1519` (868,470) — carrying a blue-grey marking patch `#3e3637` (869,474) and a light
leading edge `#96928c` (862,468). The windscreen throws one warm glint `#e6ad9c` (840,482).

The contact with water is understated and completely convincing. There is no white foam collar.
The floats sit ~35 cm deep with that dark teal waterline, a few pale streaks of disturbed water
trail off behind (`#649090` at 870,535, `#42767d` at 885,534), and beneath the whole aircraft
lies a short, broken, heavily desaturated reflection: mostly blue-grey `#364046` (874,545),
`#3b3c42` (856,545), with faint red-brown patches `#745b58` (892,545), `#664f4f` (886,545)
where the hull mass reflects. It extends only ~14 px (~0.8 m visually, foreshortened) below
the floats and is shredded by ripple — a smudge, not a mirror.

## Constituent features

1. **Hull red — fuselage and cowl paint**
   The saturated crimson mass of the aircraft; the only strong red in the whole frame.
   `colour:` `#fff7f1` RGB(255,247,241) bloom (821,487); `#f9a08d` RGB(249,160,141) roll-off
   (833,487); `#e14c42` RGB(225,76,66) lit red (842,487); `#9c2121` RGB(156,33,33) body
   crimson (851,492); `#370605` RGB(55,6,5) shade (824,510); `#0f0202` RGB(15,2,2) crevice
   (822,500).
   `pattern:` continuous painted skin over an ~8.5 m fuselage; tone varies only with surface
   angle to sun — no panel lines, no weathering visible at this distance.
   `pbr:` albedo ~ (0.41, 0.04, 0.035) — matches lit red once sun+grade applied; roughness
   0.25-0.35 (bloom is broad and soft-edged, not a pin star, but bright enough to clip);
   specular dielectric ~0.5-0.6, highlight is white not red (paint over metal, metallic=0);
   opaque, no SSS. Evidence: the 40 cm white bloom with salmon skirt on the cowl, crimson at
   grazing, red-black not grey-black in crevices.
   `edges:` hard silhouette against water; crevice lines under cowl lip and around engine
   opening go near-black red; no rim light or halo.
   `variation:` value range ~25:1 lit-to-crevice across the one material; saturation inversely
   tracks luminance (bright = desaturated toward salmon).

2. **Specular bloom behaviour (the sheen)**
   `colour:` `#fff7f1` (821,487) peak; `#fed0c3` (830,487) skirt; on wings `#fce9de` (912,502).
   `pattern:` one broad bloom per convex up-facing surface — cowl crown ~0.4 m, wing tops
   nearly the whole chord at this glancing angle; oriented to a sun high and left of camera
   (elevation ~45-55, over the camera's left shoulder).
   `pbr:` this is what roughness ~0.3 + strong directional sun + slight over-exposure looks
   like on gloss paint; the bloom is warm-white (sun colour), no visible sky-blue or teal tint
   in the highlight itself.
   `edges:` soft falloff over 0.3-0.8 m into salmon then red; no hard terminator.
   `variation:` bloom size scales with surface curvature — tight on the cowl, huge on the flat
   wing; absent on all down- and side-facing panels.

3. **Wing upper skins (blown to cream)**
   `colour:` `#fcdece` RGB(252,222,206) left wing (798,500); `#f8c8b1` RGB(248,200,177)
   (852,502); `#fce9de` RGB(252,233,222) far right (912,502); `#d4998d` RGB(212,153,141)
   wingtip (942,502); `#3c2c31` RGB(60,44,49) underside shade (870,507).
   `pattern:` 12 m span, ~1.6 m chord; monotone cream field with slight darkening at tips and
   leading-edge warm line `#d99b8a` (900,503).
   `pbr:` same paint as feature 1 — the cream is not a different albedo, it is the same red at
   near-mirror glancing incidence plus exposure; roughness 0.25-0.35.
   `edges:` hard dark trailing-edge line separates blown top from `#3c2c31` underside.
   `variation:` brightness falls ~15% from root to tip; the underside flips warm-dark near the
   beach side and teal-dark over open water.

4. **Floats (two, off-white aluminum)**
   `colour:` `#f9f9ef` RGB(249,249,239) sunlit crown (866,522); `#d6ccba` RGB(214,204,186)
   cream flank (870,522); `#5a6066` RGB(90,96,102) shade grey (858,528); `#2e3032` RGB(46,48,50)
   shaded float (802,529); `#1f1d1c` RGB(31,29,28) bow dark (794,533).
   `pattern:` two pontoons ~4 m long (40-42 px foreshortened), 0.6 m wide, upswept bows; the
   near float is fully shaded by the aircraft, the far one fully sunlit — a strong
   light/dark pairing the eye reads instantly.
   `pbr:` albedo ~0.72,0.70,0.62 warm off-white; roughness ~0.45-0.55 (no bloom clipping —
   crowns brighten but never blow to pure white the way the hull does); metallic 0; opaque.
   `edges:` dark waterline band `#0a4242` (813,536) ~15-20 cm tall where float meets water —
   wet darkening plus water occlusion, no foam collar.
   `variation:` shaded float sits 4x darker than sunlit one with a blue-grey cast (sky fill);
   sunlit one grades cream-to-grey top-to-waterline.

5. **Struts and rigging truss**
   `colour:` `#110d0f` RGB(17,13,15) (812,509 single-px); gaps read water `#257c7d` (806,514),
   `#1b797b` (815,513).
   `pattern:` ~8-10 diagonal members, each 5-8 cm thick (subpixel at this range), forming two
   Vs between hull and floats over a ~1.2 m tall bay.
   `pbr:` effectively silhouette; dark maroon-black, roughness irrelevant at this scale.
   `edges:` critically, water shows THROUGH the truss — the plane must not sit on an opaque
   block; the see-through gap is half the read.
   `variation:` none visible; all members one dark tone.

6. **Prop and spinner**
   `colour:` blade high `#a39f97` RGB(163,159,151) (803,474 single-px); blade low `#110d0f`
   (812,509); spinner `#380b0a` RGB(56,11,10) (817,491).
   `pattern:` stopped 2-3 blade prop ~2.6 m diameter, one blade up-left, one down; dark
   spinner cap ~0.3 m.
   `pbr:` blades read semi-matt (no glint); grey-olive tone suggests laminated wood or dark
   metal catching beach bounce; spinner same maroon-black family as fin.
   `edges:` blades cross the beach behind, hard-edged, slightly lighter than the hull shadow
   side so they separate from the cowl mass.
   `variation:` upper blade lit by beach bounce, lower blade in full shade — 10x value spread
   along one blade.

7. **Tail group (fin, tailplane, markings)**
   `colour:` fin mass `#3c1519` RGB(60,21,25) (868,470); marking patch `#3e3637` RGB(62,54,55)
   (870,468 single-px); fin leading edge `#96928c` RGB(150,146,140) (862,468 single-px);
   tailplane lit `#c29184` RGB(194,145,132) (885,487); tailplane tip `#97937d` (898,487).
   `pattern:` fin ~1.5 m tall, the darkest red mass on the plane (faces away from sun); a
   light grey-blue insignia/registration patch ~0.4 m on the fin side; tailplane top catches
   sun and joins the salmon family of the wings.
   `pbr:` same hull paint; the marking is flat lighter paint, no gloss of its own.
   `edges:` fin leading edge picks up a thin bright line against the cliff; tailplane hard
   silhouette over water.
   `variation:` fin dark / tailplane light is a ~5:1 value split within one metre.

8. **Canopy and windscreen**
   `colour:` glint `#e6ad9c` RGB(230,173,156) (840,482 single-px); headrest fairing `#d2a696`
   RGB(210,166,150) (844,480), falling to `#935853` (843,481).
   `pattern:` tiny open-cockpit windscreen + headrest hump, ~0.6 m total, just aft of the
   cowl bloom.
   `pbr:` glass reads as one warm glint (sun-side), not blue; effectively a 2-3 px bright
   accent. Roughness ~0.05 on glass but at this scale it is a single sparkle.
   `edges:` merges into the fuselage salmon gradient; no frame lines visible.
   `variation:` none — it is an accent, not a surface.

9. **Teal bounce on undersides**
   `colour:` belly `#1f4548` RGB(31,69,72) (838,512); compare warm under-wing `#3c2c31`
   (870,507) and pure-shade red `#370605` (824,510).
   `pattern:` every down-facing shaded panel over open water is tinted toward the pool's
   cyan; panels over/near the beach stay warm dark.
   `pbr:` this is bounced light, not material — implies an upward cyan fill roughly 10-15%
   of key intensity under the aircraft.
   `edges:` blends smoothly into red-shade where surfaces turn from water to beach exposure.
   `variation:` strongest directly above the water between the floats.

10. **Waterline, wake and disturbance**
    `colour:` waterline dark `#0a4242` RGB(10,66,66) (813,536); wake streak `#649090`
    RGB(100,144,144) (870,535); `#42767d` (885,534); ambient water beside plane `#17646c`
    (950,530).
    `pattern:` NO white foam collar and NO concentric ring — just 2-3 pale desaturated
    streaks trailing ~2-4 m aft of the floats, plus the dark wet band on the float skins;
    aperiodic, broken by the ambient ripple.
    `pbr:` streaks are the water surface roughened locally (+~0.15 luma, -saturation), not an
    additive white foam layer.
    `edges:` streaks fade over ~1 m into ambient ripple.
    `variation:` denser immediately behind floats, gone within half a fuselage length.

11. **Reflection smudge**
    `colour:` grey-blue body `#364046` RGB(54,64,70) (874,545); `#3b3c42` (856,545); red-brown
    patches `#745b58` RGB(116,91,88) (892,545), `#664f4f` (886,545); surrounding water
    `#10646e` (904,541).
    `pattern:` one broken horizontal smudge directly beneath the aircraft, ~6 m wide x ~0.8 m
    of screen height (foreshortened), shredded into 3-5 fragments by ripple; the fragments
    darken and desaturate the water, and only two of them carry a red hint.
    `pbr:` reflection is ~70% desaturated vs the hull and 3-4 stops darker than the lit
    plane; softness ~0.3-0.5 m blur. There is no long mirror streak — surface roughness
    kills it within a metre.
    `edges:` no hard boundary anywhere; every fragment feathers into ripple.
    `variation:` red bias only under the fuselage mass; float reflections read as slightly
    dark grey, almost invisible.

12. **Scale and framing presence**
    `pattern:` wingspan 222 px of 1672 = 13.3% frame width; the aircraft midline sits at 53%
    frame height, floats at 57%; the jetty (438 px long) reads about twice the wingspan and
    the plane is moored roughly one jetty-length off the beach. Fin tip 4.3 m above water.
    `variation:` n/a — this is composition, but it is what makes the plane the hero prop
    rather than a marker buoy.

## Signature cues (ranked)

1. **Gloss-red tonal ladder** — one paint from `#fff7f1` bloom through `#e14c42` to `#0f0202`,
   with saturation inverse to brightness. Our render has NONE of this: the plane is a flat
   maroon-black silhouette.
2. **Cream aluminum floats with a dark teal waterline** — the light/dark float pair separates
   the aircraft from the water. Our render's floats are black; cue absent.
3. **Broken desaturated reflection smudge with a faint red heart** — sits the plane IN the
   water. Physically impossible for our water (sky-gradient reflection only); cue absent,
   must be authored.
4. **Blown salmon-cream wing tops** — sun-facing planes near white. Absent (wings dark).
5. **Teal water-bounce in the belly shadows** — the pool participating in the aircraft's
   shading. Absent.

## Delta vs current render (worst first)

Sampled from `ue01-cove-from-water.png`: fuselage `#0f060b` (955,547), `#10070d` (960,545);
wing `#13100d` (930,549); floats `#08070a` (950,557); fin `#605c54` (975,540).

1. **The aircraft is unlit.** Every sample is under luma 20; the reference's lit hull sits at
   luma 90-250. The sun (bearing 65, elev 46 in `look_tunables.json`) leaves the mooring
   (beach bearing 20) inside the wall shadow, and `cove_fill_intensity` is currently 0.0 in
   `look_tunables.json` — the cove point fill that exists in `build_level.py` is switched off.
   Nothing else on this list can even be evaluated until the hero is lit.
2. **It is a quarter of the size it should be.** Red bbox 70 px of 1920 = 3.6% frame width vs
   13.3% in the reference. The ue01 camera in `render_shots.py` is too far from the mooring.
3. **Floats are black** — should be the brightest thing on the aircraft after the bloom
   (`#f9f9ef` sunlit). Partly lighting, but the native glTF float material has never been
   audited; nobody has confirmed its albedo.
4. **No reflection of any kind under the plane.** The water evaluates the analytic sky along
   the reflected view vector, so the plane cannot ever appear in it without an authored term.
   The reference's smudge is the third-ranked cue.
5. **Wake reads wrong way round.** The water material already carries a mooring disc+ring
   (ring r=6.5 m amp 0.45, disc r=4.5 m amp 0.40 folded into surf foam) — the render shows
   blobby white foam patches near the plane, while the reference shows *no* white collar,
   only faint streaks. Our one existing contact feature is stronger than the reference and
   the wrong colour.
6. **No specular story** — no bloom, no windscreen glint, no fin leading-edge light. All
   blocked by (1); listed so it is verified after relight rather than forgotten.
7. **Wake position is a hard-coded literal** — `make_water_simple.py` bakes moor point
   (1390,-3820) uu as a Constant2Vector while `place_seaplane.py` derives the same point from
   config. If the mooring moves, the wake strands. A rules violation waiting to bite.

## Implementation plan (by visual leverage per effort)

1. **Relight the hero** — feature 1/2/3/6. `look_tunables.json`: restore
   `cove_fill_intensity` (build_level.py default 90000.0, currently overridden to 0.0) and
   re-run `build_level.py`; if the point fill alone cannot give a directional bloom, add a
   warm shadowless SpotLight "HeroKey" in `build_level.py` aimed at the mooring point (same
   config maths as `place_seaplane.py`), colour (255,246,230), with intensity as a new
   tunable `hero_key_intensity` in `look_tunables.json`. Effort **S** (tunable) to **M**
   (new light). Verify: crop (880-1060, 500-600) of ue01; mean luma of red-classified pixels
   must rise from <20 to 60-120, and max-channel on the cowl top must exceed 200.
   ONE change per render — do the tunable first, measure, then decide on the spot.
2. **Reframe ue01** — feature 12. `render_shots.py`: move the ue01 camera toward the mooring
   along its existing look direction until the plane spans ~12-14% of frame width (the
   comments in that file show the cove framing was tuned for wall/water balance — keep the
   aim, shorten the distance ~2.5x, or add a dedicated `ue05-hero-plane` shot if ue01's
   balance must not move). Effort **S**. Verify: red-pixel bbox width / 1920 in [0.11, 0.15].
3. **Audit + correct the 22 native materials** — features 1, 4, 7. New script
   `audit_seaplane_materials.py` in `scripts/unity_bridge`: iterate the material instances
   under `/Game/Generated/UnityIsland/Seaplane`, dump base-colour/roughness/metallic per
   part to JSON. Then in `place_seaplane.py`, clamp: hull parts albedo (0.41,0.043,0.035)
   roughness 0.30 metallic 0 specular 0.55 (the existing `build_red()` values are already
   right — extend them to any part whose native albedo is near-black); float parts albedo
   (0.72,0.70,0.62) roughness 0.50; prop blades (0.36,0.35,0.32) roughness 0.6; keep native
   textures where they exist and are plausibly coloured. Effort **M**. Verify: after relight,
   sample float crown in crop — expect >RGB(180,180,165); fuselage lit flank in family of
   #9c2121-#e14c42.
4. **Authored reflection smudge in the water** — feature 11. `make_water_simple.py`, extend
   the existing mooring-wake block: build an oriented ellipse (rotate world XY about the moor
   point by `seaplaneYawDeg`, half-axes 6 m x 1.5 m, offset ~1 m toward the camera-side
   south), multiply by the existing 2-octave ripple noise `fn2` re-used as a breakup mask
   (threshold ~0.5 so the smudge shatters into fragments), and lerp the water BASE COLOUR
   toward (0.05,0.055,0.06) grey-blue at 0.5 strength with an inner 2.5 m core lerped toward
   (0.16,0.10,0.09) red-brown at 0.3 — matching `#364046` / `#745b58`. Take the moor point
   and yaw from `config_echo.json` (fixes delta 7 in the same block). Effort **M**. Verify:
   crop directly below the floats; expect mean luma drop of 25-40% vs adjacent water, 2+
   disconnected fragments, and at least a few pixels with r>g.
5. **Fix the wake to streaks, kill the white collar** — feature 10. Same file, same block:
   drop ring amp 0.45 -> 0.10 and disc amp 0.40 -> 0.15, and route the wake term into
   ROUGHNESS and a desaturation lerp rather than the white foam colour (the reference
   streaks are grey-teal `#649090`, not foam white `#f...`). Effort **S** (two constants) to
   **M** (rerouting). Verify: crop around floats — no white ring; pale streaks within 4 m
   aft of floats at luma 100-150, saturation below ambient water.
6. **Float waterline band** — feature 4 edges. In the float material (identified by the
   audit in step 3): absolute-world-Z mask, smoothstep over sea level -0.05 m to +0.15 m,
   darken albedo x0.3 and tint toward (0.04,0.26,0.26) — the sampled `#0a4242`. Same node
   pattern as the limestone wet band in `make_materials.py`; copy it. Effort **M**. Verify:
   zoomed float crop shows a distinct dark band 2-3 px tall at the water cut.
7. **Teal underside bounce** — feature 9. `build_level.py`: one upward-pointing shadowless
   PointLight "WaterBounce" 1.5 m under the mooring point, colour (60,140,140), intensity a
   new tunable (start 10-15% of hero key). Effort **M**. Verify: belly-shadow sample in crop
   shifts from pure dark red toward RGB(30,65,70) family — g and b channels exceed r.
8. **Verify secondaries after relight** — features 5, 6, 7, 8 (struts, prop, fin marking,
   windscreen glint) most likely already exist in the native glTF materials and geometry.
   After steps 1-3, zoom-crop the cowl (8x) and confirm: water visible through the strut
   truss, stopped prop blades separable from the cowl, a light patch on the fin, 1-3 near-
   white pixels at the windscreen. Only if a check fails does this become work: slot
   overrides in `place_seaplane.py`. Effort **S** (verification pass).

Sequencing note: steps 1 and 2 are the same render cycle only if measured separately is
impossible; otherwise 1, measure, 2, measure — the project's one-change-per-cycle rule
applies, and step 1 gates everything else.
