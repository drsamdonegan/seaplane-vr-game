"""Master parametric definition of the island. Single source of truth for all phases.

World convention (Blender, metres):
  +X = right (island's east)      +Y = rear / inland (north)      +Z = up
  Z = 0 is the normal ocean waterline.
  The sea entrance / arch faces -Y.  The tall rear ridge is +Y and +X.

Every downstream script imports P from here. Change geometry HERE, never inline.
"""
SEED = 74219
T3_GEOMETRY_Z_SCALE = 1.25

P = dict(
    plan_scale = 0.904,
    height_scale = 1.219,
    island_width = 218.0,
    island_depth = 196.0,
    sea_floor_z = -34.0,
    grid_pad = 16.0,
    outer_centre = (0.0, 8.0),
    outer_radii = [82.67, 84.89, 90.45, 108.62, 115.28, 118.62, 119.95, 126.0, 145.0, 170.0, 188.0, 190.0, 174.0, 128.0, 89.29, 113.82, 111.59, 113.82, 111.07, 117.73, 119.95, 120.29, 111.41, 102.52],
    outer_noise_amp = 12.0,
    outer_noise_freq = 0.055,
    top_points = [   (0.0, -78.0, 30.1, 44.0),
                     (-48.0, -32.0, 30.5, 38.0),
                     (36.0, -44.0, 24.0, 34.0),
                     (-62.0, -52.0, 25.5, 54.0),
                     (62.0, -52.0, 30.5, 52.0),
                     (38.0, -78.0, 35.5, 22.0),
                     (-88.0, 6.0, 26.0, 58.0),
                     (90.0, 4.0, 28.5, 58.0),
                     (-66.0, 62.0, 32.5, 54.0),
                     (6.0, 82.0, 34.0, 52.0),
                     (44.4, 62.0, 40.0, 30.0),
                     (54.0, 74.0, 38.0, 30.0),
                     (28.0, 76.0, 36.0, 30.0),
                     (12.0, 70.0, 34.0, 28.0),
                     (64.0, 46.0, 40.0, 34.0),
                     (4.0, 34.0, 38.0, 36.0),
                     (-40.0, 36.0, 33.0, 42.0),
                     (84.0, 112.0, 50.0, 48.0),
                     (38.0, 162.0, 41.0, 54.0)],
    top_base_height = 27.89171452009844,
    top_noise_amp = 6.4,
    top_noise_freq = 0.03,
    rim_round = 2.2,
    lagoon_centre = (0.0, 20.0),
    lagoon_radii = (31.0, 26.5),   # enlarged against the 11.5 m aircraft scale bar
    lagoon_rot_deg = -8.0,
    lagoon_noise_amp = 2.2,
    # Interior wall profile. `bowl_expand` is a HORIZONTAL offset applied to the
    # void with height; the sector weight below decides its sign, so the same table
    # produces both shapes the references show:
    #   * rear arc  (small weight) -> a steep, near-vertical BARE wall, which is
    #     what REF_04 and REF_06 actually show: you can see down the face from
    #     above, so it cannot be overhanging along its whole height;
    #   * elsewhere (weight 1.0)   -> a wider funnel, the steep vegetated bank that
    #     runs down to the waterline on every other side.
    # The profile is a CIRQUE: steep at the waterline, curving gently back as it
    # rises. Read against REF_03 the wall is concave-up, not overhanging - the
    # apparent "cave" there is the side walls framing a steeply-angled view. A
    # monotonic table therefore serves REF_03, REF_04 and REF_06 at once, which the
    # earlier reversed-lip version did not.
    # MEASURED off T4 with the seaplane as a scale bar (11.5 m span, 95 px): the
    # water in the cove is a 47 x 45 m near-CIRCLE, 1,160 m2, with a 40 m beach
    # taking another 34%. The reference bowl is not a wide pool - it is a compact
    # pool inside a wall that FLARES. At 12 m of expansion over 95 m of height the
    # void was a near-cylindrical shaft, so the cove read as a slot; the rim
    # opening in T3 is about 100 m against a waterline of 48, which needs ~26 m.
    bowl_expand = [   (-30.0, -2.0),
                      (0.0, 0.0),
                      (8.0, 3.4),
                      (16.0, 7.2),
                      (24.0, 11.0),
                      (32.0, 14.6),
                      (40.0, 18.0),
                      (50.0, 21.6),
                      (60.0, 24.5),
                      (95.0, 29.0)],
    bowl_overhang_dir_deg = 85.0,     # plan bearing about the lagoon centre
    bowl_overhang_width_deg = 112.0,   # angular width of the bare overhanging arc
    bowl_overhang_k = 0.45,           # scale inside that arc: a near-vertical bare wall
    bowl_bank_k = 1.0,                 # sign/scale outside it
    void_flute_amp = 0.55,              # vertical runnels on the interior wall
    void_flute_freq = 0.2,
    void_strata_k = 1.00,              # bedding is weaker inside than on the sea face
    # The cove has a second, smaller bay cut into its rear wall: REF_03 is taken
    # from its mouth, which is why dark rock frames both sides of that frame, and
    # REF_04 shows the beach tucked into a recess rather than lining the open rim.
    # Cutting it into the high ground under the summit is also what makes the wall
    # above the beach a 50 m cliff instead of a bank.
    # The alcove sat 40 m from a lagoon whose radius is 23, so smin never bridged
    # it and the basin rendered as TWO pools with the beach stranded between
    # them. Pulled in so it merges into one bowl with a lobe behind the beach.
    alcove_centre = (20.7, 37.7),
    alcove_radii = (14.2, 10.1),
    alcove_rot_deg = 42.0,
    alcove_blend = 12.8,
    beach_reach = 52.0,
    # Placed so the REF_03 camera looks BETWEEN them: each tip sits about 25 m out
    # at 24 deg off the view axis with a 4.5 m radius, which is 9 deg of angular
    # width - enough to hold the frame edge without closing over the wall behind.
    # --- buttress form -------------------------------------------------------
    # The two masses that frame REF_03 were plan capsules: a cylinder reads as a
    # stack of tyres however it is textured, because its profile never changes with
    # angle or with height. They are faceted prisms now, carrying the wall's own
    # bedding and fluting.
    # 13 facets and more twist: at 7 a single flat face spanned most of the
    # cove frame, which is what made a curving bowl read as a flat wall.
    spur_faces      = 13,
    spur_twist      = 0.055,   # radians of facet rotation per metre of height
    spur_crest_amp  = 3.2,     # jagged arete instead of a rounded dome
    spur_strata_k   = 1.15,
    spur_flute_k    = 1.35,

    # Shorter than the wall behind them. At 58 m they stood level with the rim and
    # threw a hard diagonal shadow right across the back wall, which is the single
    # biggest reason the render's third quartile sat 40 levels under the reference's.
    # The reference's framing masses are foreground silhouette, not shadow casters.
    # Pulled back and thinned: at r=4.3 sitting on the rim they pinched the plan
    # into a heart. They are foreground framing masses, not walls of the bowl.
    spurs = [   dict(a=(-10.0, 80.0), b=(2.0, 55.0), r=4.0, h=44.0, h_tip=34.0),
                dict(a=(44.0, 20.0), b=(42.0, 36.0), r=3.6, h=41.0, h_tip=28.0)],
    channel_axis_x = -1.0,
    channel_y_inner = -27.5,
    channel_y_mouth = -104.0,
    channel_half_w = 7.0,
    channel_throat_w = 6.6,
    channel_throat_y = -34.0,
    channel_bend = 4.0,
    channel_expand_k = 0.48,
    arch_y = -82.0,
    arch_anchor = 15.0,
    arch_half_depth = 12.168141592920353,
    arch_apex_x = -2.0,
    arch_span = 19.0,
    arch_clear_height = 13.557512715340442,
    arch_roof_apex = 25.04233634126333,
    arch_roof_haunch = 31.8,
    arch_haunch_bias = 0.33519999999999994,
    # The key light. Kept here rather than only on 12_lighting's command line so
    # the baked sun-visibility term (IslandField.vertex_sun) and the render agree;
    # if they drift, the painted shadow lands somewhere the sun does not.
    sun_elev = 52.0,
    # SWEPT against T3's rock class (target p50 92/93/89): at -40 the aerial's
    # cliffs render 152, at +15 161, at +70 75, at +125 71. The reference island
    # is lit from behind-left with its seaward faces in shade, and no exposure or
    # albedo change can produce that from a sun that is lighting them.
    sun_azim = 290.0,
    peak_centre = (44.4, 71.44),
    peak_radius = 38.0,
    peak_height = 52.0,
    peak_sharpness = 1.35,
    # Shoulder width in bed units. At voxel_final 0.45 m and a 2.2 m period, 0.20
    # bed = 0.44 m = one voxel, 0.40 bed = two. Below two the step aliases.
    strata_shoulder_lo = 0.16,
    strata_shoulder_hi = 0.20,
    # Lateral bed offset at major joints, in bed units, and the panel size those
    # joints break the wall into. 0.42 bed = 0.9 m of step across an 11 m panel.
    # Per-bed, per-panel edge breakage: how far a bed's outline steps in or out
    # where blocks have fallen away, and the size of those blocks.
    bed_chip = 0.35,
    bed_chip_cell = 3.2,
    bed_jog = 0.55,
    bed_jog_cell = 11.0,
    # Panel dip. A different cell size from the jog so the two never form a common
    # visible grid. 0.085 over a 8.3 m panel is about 0.35 m of relative rise.
    bed_tilt_cell = 8.3,
    bed_tilt_amp = 0.085,
    strata_period = 2.2,
    strata_amp = 0.55,
    outer_strata_k = 0.55,      # T2 edge audit: old facade was 53% too horizontally ruled
    bed_wobble_a = 0.55,       # bed thickness varies: phase remap, in beds
    bed_wobble_k1 = 6.3,
    bed_wobble_b = 0.28,
    bed_wobble_k2 = 2.7,
    # Measured span of the bedding tone chain on the REF_03 wall strip. Re-measure
    # with scripts/24_debug_fac.py after touching _bed_tone.
    # A bed's tone varies along strike, not just from bed to bed: panel size in
    # metres, and how much of the tone comes from the panel rather than the course.
    bed_panel_cell = 13.0,
    bed_panel_mix = 0.45,
    # Painted shadow pass. Multipliers applied to the rock's albedo either side of
    # the baked sun-visibility divide: the shadow side is pushed down and cooled,
    # the lit side lifted and warmed, so the histogram separates the way the
    # reference's does instead of filling in the middle.
    paint_lo = 0.56,
    paint_hi = 0.94,
    paint_lit_gamma    = 0.85,
    paint_lit_gain     = (1.00, 0.88, 0.72, 1.0),
    paint_shadow_gamma = 1.80,
    paint_shadow_gain  = (0.82, 0.77, 0.66, 1.0),
    paint_lit_col      = (0.860, 0.815, 0.640, 1.0),
    paint_lit_flat     = 0.10,
    paint_shadow_col   = (0.048, 0.043, 0.034, 1.0),
    paint_shadow_flat  = 0.14,
    bed_fac_lo = 0.105,
    bed_fac_hi = 0.975,
    strata_line_w = 0.030,
    strata_line_w_var = 5.0,   # a few contacts open into thick marl seams      # contact-line half width, in bed fractions
    strata_line_gain = 0.32,
    strata_line_fine_gain = 0.06,
    # --- high-frequency rock detail (shader only; below the 0.62 m voxel) -----
    # Marching cubes cannot carry anything under ~1.5 m, so the surface character
    # that makes limestone legible at arm's length lives in the normal map.
    # --- beach sand -----------------------------------------------------------
    caustic_scale     = 1.45,   # ~0.7 m cells
    caustic_reach     = 6.0,    # metres of depth over which they fade out
    caustic_gain      = 0.85,
    sand_ripple_scale = 3.10,   # ~0.32 m wind ripples
    sand_ripple_aniso = 0.22,   # squashed on one axis so crests run in lines
    sand_ripple_amp   = 0.45,
    sand_wet_lo       = 0.15,   # metres above the waterline: fully damp below
    sand_wet_hi       = 0.60,   # ...and fully dry above
    sand_bump_str     = 1.00,
    sand_bump_dist    = 0.060,
    rug_scale         = 5.00,   # 0.31 m grain: visible at 30 m, not sub-pixel
    mottle_scale      = 1.30,
    mottle_flatten    = 0.42,   # squash z so blotches lie along the bedding
    mottle_gain       = 0.42,
    lamina_period     = 0.145,   # m, fine ruling within each bed
    lamina_width      = 0.085,   # groove half-width as a fraction of the period
    joint_row_h       = 1.10,    # m, height of one masonry course
    joint_z_squash    = 3.10,    # blocks are wider than they are tall
    joint_det_scale   = 0.42,
    joint_det_width   = 0.040,
    flute_det_scale   = 0.34,
    det_joint_gain    = 0.24,
    det_flute_gain    = 0.34,
    det_lamina_gain   = 0.35,
    det_rug_gain      = 1.00,
    det_pit_gain      = 0.85,
    # True displacement on the limestone. A bump can shade a groove but cannot
    # cast a shadow into it, and the photographs' cliffs are read almost entirely
    # by the hard shadow each bed lip and each flute throws across the face.
    disp_scale        = 0.42,   # metres of real relief (0 disables displacement)
    disp_dicing       = 2.0,    # px, Cycles adaptive subdivision
    # Stacked plates. The SDF's beds are 2.2 m thick because a 0.45 m voxel cannot
    # sample anything thinner, but the reference wall is built of 30-50 cm plates
    # each with a lip that throws a hard shadow line. That band is exactly the gap
    # between what the geometry can carry and what the laminae (14 cm) draw, so it
    # has to come from displacement.
    plate_period      = 1.10,   # = joint_row_h, so the two rulings stay in phase   # m, one bed
    plate_jitter      = 1.1,    # how much the contact height wanders
    disp_plate        = 0.18,  # m, enough shadow without overpowering vertical joints
    bump_coarse_str   = 0.90,
    bump_coarse_dist  = 0.42,
    bump_fine_str     = 1.00,
    bump_fine_dist    = 0.10,
    groove_dirt       = 0.20,
    # Dry limestone scatters almost everything it receives. Anything under ~0.55
    # here reads as wet plastic, which is what the framing buttresses were doing.
    rock_rough_dry    = 0.94,
    rock_rough_wet    = 0.68,
    rock_specular     = 0.14,

    joint_scale = 0.095,       # vertical fracture spacing ~10.5 m
    joint_width = 0.06,
    joint_gain = 0.20,
    strata_fine_div = 5.0,     # laminae per massive bed
    strata_fine_amp = 0.0,
    strata_master_every = 0.50,
    strata_master_gain = 1.30,
    strata_lean = 0.1,
    strata_parting = 0.13,
    strata_parting_w = 0.055,
    strata_tilt = (0.018, -0.011),
    strata_jitter = 0.72,
    strata_warp_amp = 3.9,
    strata_warp_freq = 0.0085,
    strata_warp_amp2 = 1.35,   # beds undulate and pinch at a readable scale
    strata_warp_freq2 = 0.040,
    fracture_amp = 2.2,
    fracture_freq = 0.105,
    meso_amp = 1.0,
    meso_freq = 0.052,
    macro_warp_amp = 6.5,
    macro_warp_freq = 0.013,
    micro_amp = 0.22,
    # Block-scale relief on the cliff face: 2.53 m wide x 1.34 m tall in world
    # after plan_scale/height_scale, i.e. wider than tall, the way a bedded
    # limestone breaks. 0.8 m is 1.8 voxels at voxel_final 0.45.
    block_amp     = 1.00,
    block_cell_xy = 5.50,
    block_cell_z  = 2.60,
    coast_block_amp  = 3.5,
    coast_block_cell = 14.0,
    micro_freq = 0.32,
    undercut_z = 1.4,
    undercut_depth = 2.7,
    # MEASURED: at (44,58) the crescent's gating centre sits under 80 m of cliff -
    # ray-marching the field there returns LAND with a top at 79.6 m - so only the
    # arc that spilled into the void ever rendered, 3-6 m wide on the radials the
    # cameras actually see.
    beach_centre = (25.8, 40.2),
    beach_arc_deg = 30.0,
    beach_radius = 38.0,
    beach_width = 14.0,
    beach_ramp_z = 15.0,      # metres the shelving ramp falls below the waterline
    beach_ramp_u = 2.40,     # vestigial; the ramp is keyed to absolute distance now
    beach_ramp_d0 = 8.00,    # modestly broader dry T4 crescent without widening T1's gate
    beach_ramp_d1 = 16.50,   # ...and a longer shelving transition into the lagoon
    beach_ramp_pow = 2.0,      # ...over this many beach_widths
    beach_back_z = 1.1,
    lagoon_floor_z = -16.0,
    lagoon_floor_tilt = (-0.9, -1.0),
    channel_floor_z = -5.2,
    shelf_radius = 126.0,
    # Depth (m) over which the water stops transmitting. The seabed mesh ends near
    # the island, so past it a transparent lobe shows sky through the sea.
    # Displaced wave geometry on the water mesh (metres).
    # N.fbm2 is NOT unit-normalised: its measured std is 0.197 at four octaves, so
    # every amplitude here was delivering a fifth of its nominal value. At 0.52 the
    # open-sea RMS was 0.11 m on an 18 m wavelength - a steepness of 0.006 against
    # a real sea's 0.02-0.03 - which is why the water rendered as a mirror.
    wave_geo_amp     = 0.35,
    wave_ripple_amp  = 0.060,  # topology-safe geometry; shader chop carries visible detail
    wave_geo_freq    = 0.055,
    wave_geo_shelter = 0.22,   # fraction of the swell that reaches inside the lagoon
    wave_str_open    = 3.00,
    wave_str_lagoon  = 1.20,
    wave_dist_open   = 0.060,
    wave_dist_lagoon = 0.045,
    water_opaque_lo = 26.0,
    water_opaque_hi = 60.0,
    surf_ring_w = 14.5,       # measured against the broad broken breaker belt in the aerials
    surf_ring_gain = 1.50,
    # How much of the beach swash survives INSIDE the lagoon. Both references show
    # a razor-crisp waterline in the cove with no foam at all; a sheltered basin
    # gets no breaking waves, only the ring outside.
    surf_lagoon_k = 1.0,
    surf_reach = 16.0,        # metres offshore that the shallow apron extends
    # The turquoise shelf. Photographs of this coast show a bright band 40-80 m
    # wide hugging the cliff before the drop-off; a 16 m apron falling 12 m puts
    # the whole gradient inside a couple of pixels, which is why the island had a
    # white rim instead of a shelf.
    shelf_reach = 55.0,       # metres offshore that the shelf profile reaches
    shelf_pow   = 1.55,
    shelf_blend = 0.60,       # <1 holds the near-shore terrace out further       # >1 keeps the near-shore end shallow for longer
    surf_shore_z = -1.3,
    shelf_z = -12.0,
    deep_radius = 190.0,
    deep_z = -34.0,
    voxel_blockout = 1.6,
    voxel_working = 0.95,
    voxel_final = 0.45,
)

# REF_06 needs a much broader rear-left lagoon than the near-vertical REF_04
# top-down view.  Keep this lobe out of the shared parameter set: the macro build
# writes a second, camera-only mesh from these parameters and render_camera swaps
# it in for CAM_REF_06_ISLAND_AERIAL.  Coordinates remain in the unscaled design
# space used by every analytic field.
T3_LAGOON_LEFT_LOBE = dict(
    # The new whole-island top-down reference shows one compact central lagoon.
    # The shared channel already blends into it, so an extra connector lobe would
    # enlarge the water body and reproduce the oversized keyhole silhouette.
    lobes=(),
    veg_clearance=4.0,
)


def t3_variant_params():
    """Return an isolated parameter set for the REF_06 geometry variant."""
    out = dict(P)
    out["lagoon_left_lobe"] = dict(T3_LAGOON_LEFT_LOBE)
    # Projection solve against T3: centre maps near screen (.469,.356), while the
    # 72 m X radius supplies the target's compact .26-frame-wide opening.
    # Whole-island top-down solve: the enclosed water is about 30% of the island
    # width and sits close to its plan centre.  The previous 112 m radius occupied
    # most of the island and left only a thin rock ring.
    out["lagoon_centre"] = (-2.0, 27.0)
    out["lagoon_radii"] = (65.0, 57.0)
    out["lagoon_rot_deg"] = -8.0
    # The two shared T1 framing prisms union rock back into this isolated basin
    # and preserve the central pinch; T3 does not need those foreground masses.
    out["spurs"] = []
    # T2's facade correction is deliberately isolated.  REF_06 was solved against
    # the previous arch and bedding, so retain those values in its camera-only mesh.
    out["arch_apex_x"] = -4.0
    out["arch_span"] = 26.0
    out["arch_roof_haunch"] = 34.88647087776866
    out["outer_strata_k"] = 0.82
    # The added rear-left basin is visible from high oblique altitude; at the
    # shared -16 m floor it reads as a black dry pit even with the correct water
    # mesh.  A -10 m carbonate floor retains a dark left half while returning the
    # turquoise water-body radiance present in REF_06.
    out["lagoon_floor_z"] = -12.0
    out["lagoon_floor_tilt"] = (-1.0, 0.65)
    # The whole-island camera sees well beyond the compact coast, especially on
    # the far side of its oblique frustum.  Keep the physical bed under the full
    # frame so the transmissive water cannot reveal a rotated square edge.
    out["seabed_half"] = 500.0
    # Keep the solved front width, but replace the pointed rear summit with the
    # reference's long, low right-rear tail.  Expanding only the rear sectors adds
    # screen-space width high in the frame without moving the matched headlands.
    # A compact rounded-triangle footprint: two broad front lobes divided by the
    # channel, a full western shoulder, and one restrained northeast point.  All
    # 24 sectors are explicit so the silhouette can be compared and iterated as a
    # single shape instead of inheriting the old long-tail profile.
    radii = [157.0, 168.0, 141.0, 143.0, 151.0, 141.0,
             157.0, 252.0, 246.0, 182.0, 142.0, 128.0,
             120.0, 126.0, 184.0, 179.0, 142.0, 174.0,
             166.0, 152.0, 163.0, 149.0, 137.0, 147.0]
    out["outer_radii"] = radii
    # Low, broad rear controls keep the tail forested without producing the two
    # conical spikes visible in the previous render.
    tops = [list(v) for v in P["top_points"]]
    for row in tops:
        if (row[0], row[1]) == (0.0, -78.0):
            row[2] = 32.5
        elif (row[0], row[1]) == (38.0, -78.0):
            row[2] = 38.0
        elif (row[0], row[1]) == (84.0, 112.0):
            row[2] = 44.0
        elif (row[0], row[1]) == (38.0, 162.0):
            row[2] = 42.0
    tops.extend(((90.0, 145.0, 42.0, 70.0),
                 (35.0, 185.0, 40.0, 70.0),
                 (135.0, 145.0, 58.0, 78.0),
                 (100.0, 205.0, 55.0, 85.0),
                 (15.0, 235.0, 50.0, 95.0),
                 (-45.0, 180.0, 46.0, 80.0),
                 (190.0, 170.0, 67.0, 70.0)))
    out["top_points"] = [tuple(v) for v in tops]
    # Open the upper bowl and channel enough for the oblique camera to see the
    # physical water body rather than only the near inner wall.
    out["bowl_expand"] = list(P["bowl_expand"])
    out["channel_y_inner"] = 12.0
    out["channel_y_mouth"] = -190.0
    out["channel_mouth_x"] = -60.0
    out["channel_inner_x"] = -2.0
    out["channel_bend"] = -4.0
    out["channel_throat_y"] = -20.0
    out["channel_half_w"] = 20.0
    out["channel_throat_w"] = 11.5
    out["channel_floor_z"] = -34.0
    out["disable_arch"] = True
    # The aerial reference devotes 3.7% of frame to a clear pale crescent; the old
    # T3 variant exposed only 0.8%.  This strand remains isolated from the shared
    # T1/T2/T4 bathymetry and material masks.
    # REF_06 and the near-vertical whole-island reference both show a long,
    # continuous crescent on the lagoon's right/rear shore.  The previous 56 m
    # gate projected as a tiny white spot because most of it fell below the inner
    # wall.  Moving the gate slightly rearward and widening it exposes the strand
    # along the visible rim while keeping it clear of the entrance channel.
    out["beach_centre"] = (56.0, 13.0)
    out["beach_reach"] = 78.0
    out["beach_reach_y"] = 125.0
    out["beach_width"] = 58.0
    out["beach_ramp_d0"] = 16.0
    out["beach_ramp_d1"] = 39.0
    out["beach_back_z"] = 1.50
    return out

# ------------------------------------------------------------------ cameras
# Fixed reference cameras. Locations in metres, rotations in degrees (XYZ Euler).
# `lens` is on a 36 mm sensor.
CAMERAS = {
    # NOTE ON PITCH: rot[0] = 90 is horizontal; values ABOVE 90 tilt the camera UP,
    # below 90 tilt it DOWN. Getting this backwards puts the horizon on the wrong
    # side of frame centre.
    # NOTE ON YAW: at pitch 90 the view direction is (-sin z, cos z, 0), so yaw 0
    # looks toward +Y and yaw -90 toward +X. For a compass bearing b measured from
    # +X counter-clockwise, use  yaw = b - 90.  Reading this backwards aims the
    # camera at the opposite wall, which is how the first REF_03 solve ended up
    # pointing out to sea.
    # Locations derived from reports/REFERENCE_ANALYSIS.md, then held. Only small
    # refinements are allowed once macro modelling starts (see CHANGELOG.md).
    "CAM_REF_01_EXTERIOR_WIDE": dict(
        loc=(-4.48, -1028.23, 9.27), rot=(91.34, 0.00, -0.35), lens=153.05,
        res=(1448, 1086), ref="REF_01_EXTERIOR_WIDE"),
    "CAM_REF_02_ARCH_APPROACH": dict(
        # Framing solved against T2 (sky 13.7% of frame, water 44.5%) by
        # scripts/37_frame_solve.py: the old camera sat 109 m out at 30 mm, which
        # filled the frame with cliff and showed no sky and no open sea at all.
        # Waterline v=0.752, rock top v=0.145, arch clear top v=0.478 against T2's
        # 0.740 / 0.114-0.20 / 0.476.
        loc=(1.90, -160.00, 6.00), rot=(96.00, 0.00, 0.30), lens=33.62,
        res=(1448, 1086), ref="REF_02_ARCH_APPROACH"),
    # REF_03 looks UP the tallest interior wall from the water at the foot of the
    # beach - in the reference the aircraft is drawn up on that beach with the wall
    # towering behind it. The original solve pointed the camera across the middle of
    # the lagoon at the LOW southern bank, which no amount of geometry work could
    # match. Re-aimed at the rear-north wall under the summit; everything else about
    # the camera set is unchanged.
    "CAM_REF_03_INTERIOR_UPWARD": dict(
        # Pitch solved against the reference's frame composition, not by eye: at 126
        # a quarter of the frame was sky where the reference gives 4%, and the
        # lagoon foreground it devotes 23% to had shrunk to 5%.
        # Framing solved against T1's composition by scripts/37_frame_solve.py:
        # sky 6.1% of frame, water 19.5%, water centroid at 0.875 of frame height.
        # Yaw -24 puts the beach centre at u~0.75, matching T1's sand centroid of
        # 0.748 and leaving dark rock across the left half of the waterline.
        # The pool is 48 m across, so a camera at its CENTRE stands 24 m from the
        # far wall and a 60 m cliff fills the frame - which is why this view kept
        # reading as a wall rather than a bowl however the wall was shaped. Moved
        # to the rim opposite the beach: 54 m of water in front of the lens.
        # PROBED along the view ray: at the rim the bed is only 1-5 m down for the
        # first six metres, so the bottom of the frame was shallow bright water
        # over a pale bed - 87 green against the reference's 52. Ten metres
        # further in the bed is 12-16 m down, which is what T1's foreground is.
        loc=(-8.90, 14.20, 1.40), rot=(109.00, 0.00, -37.00), lens=18.00,
        res=(1448, 1086), ref="REF_03_INTERIOR_UPWARD"),
    # REF_04 is internally inconsistent with the other references on scale: read
    # against the seaplane its lagoon is only ~30 m across, yet it shows no ocean
    # at any frame edge, which is impossible for a 222 m island. 196 m altitude is
    # the compromise - the cove reads at the right proportion and only a little
    # ocean shows at the corners. See reports/REFERENCE_ANALYSIS.md.
    "CAM_REF_04_LAGOON_TOPDOWN": dict(
        # The pool is 48 m across now, so at 158 m it filled 5% of frame against
        # T4's 15%. 70 m puts a 74 m-wide frame round a 48 m pool, which is T4's
        # proportion.
        # Final measured solve: 15.14% water coverage against T4's 15.13%, with
        # the main pool's horizontal bounds within 0.5% of frame.  The shifts
        # align the pool vertically without changing its world-space geometry.
        # Material grading remains pinned to the calibrated top-down endpoint.
        loc=(3.70, -24.00, 120.00), rot=(20.00, 0.00, 2.00), lens=37.50,
        shift_x=0.025, shift_y=0.075,
        res=(1536, 961), ref="REF_04_LAGOON_TOPDOWN"),
    "CAM_REF_05_CAVE_PASSAGE": dict(
        loc=(2.71, -50.0, 1.60), rot=(91.50, 0.00, 0.00), lens=35.00,
        res=(1102, 620), ref="REF_05_CAVE_PASSAGE"),
    "CAM_REF_06_ISLAND_AERIAL": dict(
        # Solved by projection against T3: horizon at v=0.054 (T3 0.055), island
        # 0.816 of frame width (T3 0.821), near shore at v=0.924 (T3 0.923). The
        # old camera cropped the horizon out entirely - 0% sky against T3's 5.5%.
        # Camera-only optimum against T3: preserves horizon=.055, island
        # width=.820 and near shore=.923 while exposing 74% of the physical pool.
        loc=(4.00, -73.00, 90.00), rot=(35.00, 0.00, 12.00), lens=8.50,
        shift_x=0.08,
        res=(1448, 1086), ref="REF_06_ISLAND_AERIAL"),
    "CAM_REF_07_ISLAND_TOPDOWN": dict(
        # Solved against the whole-island top-down reference.  Twenty-eight
        # degrees off vertical exposes the tall limestone faces while preserving
        # the measured rounded-triangle silhouette and central lagoon placement.
        loc=(-91.487, -222.409, 490.0), rot=(28.0, 0.0, -21.5), lens=38.95,
        roll_deg=3.5,
        shift_y=0.020,
        res=(1448, 1086), ref="REF_07_ISLAND_TOPDOWN"),
}

DIAG_CAMERAS = {
    "CAM_DIAG_TOP":   dict(loc=(0, 10, 320), rot=(0, 0, 0), ortho=290.0, res=(1024, 1024)),
    "CAM_DIAG_FRONT": dict(loc=(0, -360, 40), rot=(90, 0, 0), ortho=290.0, res=(1024, 1024)),
    "CAM_DIAG_SIDE":  dict(loc=(360, 10, 40), rot=(90, 0, 90), ortho=290.0, res=(1024, 1024)),
    "CAM_DIAG_PLAYER_ENTRANCE": dict(loc=(0.0, -110.0, 1.7), rot=(88, 0, 0), lens=24.0, res=(1024, 640)),
    # Standing on the strand looking along the waterline: the view that decides
    # whether the water and the sand hold up, which no 200 m aerial can tell you.
    "CAM_DIAG_PLAYER_BEACH":    dict(loc=(44.9, 56.8, 4.0), rot=(96, 0, 129.4), lens=28.0, res=(1280, 720)),
    "CAM_DIAG_WATERLINE_CLOSE": dict(loc=(41.0, 52.0, 3.0), rot=(74, 0, 129.4), lens=45.0, res=(1280, 720)),
    # 45 degrees over the lagoon: the angle where Fresnel is low enough to see the
    # bottom and high enough to still carry a reflection - i.e. where water either
    # looks like water or does not.
    # Nose-down on the strand: 3 m of sand across the frame. Wind ripples and grain
    # are decided here, not from twenty metres away.
    "CAM_DIAG_SAND_MACRO":      dict(loc=(34.6, 58.4, 4.0), rot=(48, 0, 152.0), lens=45.0, res=(1280, 720)),
    "CAM_DIAG_LAGOON_45":       dict(loc=(-6.0, -2.0, 26.0), rot=(50, 0, -22), lens=35.0, res=(1280, 720)),
    "CAM_DIAG_CLIFF_CLOSE":     dict(loc=(0.0, -9.9, 9.0), rot=(80, 0, 178), lens=50.0, res=(1024, 640)),
    "CAM_DIAG_WATERLINE":       dict(loc=(-92, -92, 2.2), rot=(88, 0, -36), lens=35.0, res=(1024, 640)),
}

SEAPLANE_WINGSPAN = 11.5
