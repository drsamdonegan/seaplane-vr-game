"""Master parametric definition of the island. Single source of truth for all phases.

World convention (Blender, metres):
  +X = right (island's east)      +Y = rear / inland (north)      +Z = up
  Z = 0 is the normal ocean waterline.
  The sea entrance / arch faces -Y.  The tall rear ridge is +Y and +X.

Every downstream script imports P from here. Change geometry HERE, never inline.
"""
SEED = 74219

P = dict(
    plan_scale = 0.904,
    height_scale = 1.219,
    island_width = 218.0,
    island_depth = 196.0,
    sea_floor_z = -34.0,
    grid_pad = 16.0,
    outer_centre = (0.0, 8.0),
    outer_radii = [82.67, 84.89, 90.45, 108.62, 115.28, 118.62, 119.95, 115.51, 109.95, 101.84, 99.62, 100.74, 88.19, 90.41, 89.29, 113.82, 111.59, 113.82, 111.07, 117.73, 119.95, 120.29, 111.41, 102.52],
    outer_noise_amp = 7.5,
    outer_noise_freq = 0.055,
    top_points = [   (0.0, -78.0, 23.0, 52.0),
                     (-48.0, -32.0, 30.5, 38.0),
                     (36.0, -44.0, 24.0, 34.0),
                     (-62.0, -52.0, 25.5, 54.0),
                     (62.0, -52.0, 25.0, 52.0),
                     (-88.0, 6.0, 26.0, 58.0),
                     (90.0, 4.0, 28.5, 58.0),
                     (-66.0, 62.0, 32.5, 54.0),
                     (6.0, 82.0, 34.0, 52.0),
                     (44.4, 64.0, 60.0, 30.0),
                     (62.0, 46.0, 36.0, 40.0),
                     (4.0, 34.0, 38.0, 36.0),
                     (-40.0, 36.0, 33.0, 42.0)],
    top_base_height = 27.89171452009844,
    top_noise_amp = 7.6,
    top_noise_freq = 0.03,
    rim_round = 4.5,
    lagoon_centre = (0.0, 20.0),
    lagoon_radii = (52.0, 47.0),
    lagoon_rot_deg = -8.0,
    lagoon_noise_amp = 5.0,
    bowl_expand = [   (-30.0, -3.0),
                      (0.0, 0.0),
                      (6.0, 1.2),
                      (14.0, 4.0),
                      (24.0, 8.0),
                      (34.0, 12.0),
                      (44.0, 15.0),
                      (54.0, 16.0),
                      (64.0, 15.0),
                      (76.0, 11.0),
                      (95.0, 5.0)],
    channel_axis_x = -1.0,
    channel_y_inner = -8.0,
    channel_y_mouth = -104.0,
    channel_half_w = 12.36,
    channel_throat_w = 9.402654867256636,
    channel_throat_y = -34.0,
    channel_bend = 4.0,
    channel_expand_k = 0.3,
    arch_y = -63.199999999999996,
    arch_anchor = 15.0,
    arch_half_depth = 12.168141592920353,
    arch_apex_x = -4.0,
    arch_span = 35.39823008849557,
    arch_clear_height = 13.557512715340442,
    arch_roof_apex = 25.04233634126333,
    arch_roof_haunch = 34.88647087776866,
    arch_haunch_bias = 0.33519999999999994,
    peak_centre = (44.4, 71.44),
    peak_radius = 30.0,
    peak_height = 60.0,
    peak_sharpness = 1.9,
    strata_period = 5.1,
    strata_amp = 1.05,
    strata_tilt = (0.018, -0.011),
    strata_jitter = 0.85,
    strata_warp_amp = 4.6,
    strata_warp_freq = 0.0085,
    fracture_amp = 3.2,
    fracture_freq = 0.055,
    meso_amp = 5.2,
    meso_freq = 0.042,
    macro_warp_amp = 9.0,
    macro_warp_freq = 0.013,
    micro_amp = 0.55,
    micro_freq = 0.32,
    undercut_z = 1.6,
    undercut_depth = 1.9,
    beach_centre = (16.0, 44.0),
    beach_arc_deg = 46.0,
    beach_radius = 41.0,
    beach_width = 16.0,
    beach_back_z = 3.8,
    lagoon_floor_z = -8.2,
    lagoon_floor_tilt = (-0.9, -1.0),
    channel_floor_z = -6.4,
    shelf_radius = 148.0,
    shelf_z = -9.0,
    deep_radius = 230.0,
    deep_z = -34.0,
    voxel_blockout = 1.6,
    voxel_working = 0.95,
    voxel_final = 0.62,
)

# ------------------------------------------------------------------ cameras
# Fixed reference cameras. Locations in metres, rotations in degrees (XYZ Euler).
# `lens` is on a 36 mm sensor.
CAMERAS = {
    # NOTE ON PITCH: rot[0] = 90 is horizontal; values ABOVE 90 tilt the camera UP,
    # below 90 tilt it DOWN. Getting this backwards puts the horizon on the wrong
    # side of frame centre.
    # Locations derived from reports/REFERENCE_ANALYSIS.md, then held. Only small
    # refinements are allowed once macro modelling starts (see CHANGELOG.md).
    "CAM_REF_01_EXTERIOR_WIDE": dict(
        loc=(-4.48, -1028.23, 9.27), rot=(91.34, 0.00, -0.35), lens=153.05,
        res=(1448, 1086), ref="REF_01_EXTERIOR_WIDE"),
    "CAM_REF_02_ARCH_APPROACH": dict(
        loc=(1.90, -109.10, 6.00), rot=(93.01, 0.00, -2.26), lens=30.36,
        res=(1672, 941), ref="REF_02_ARCH_APPROACH"),
    "CAM_REF_03_INTERIOR_UPWARD": dict(
        loc=(6.00, 4.00, 1.80), rot=(116.00, 0.00, 8.00), lens=14.00,
        res=(640, 1064), ref="REF_03_INTERIOR_UPWARD"),
    # REF_04 is internally inconsistent with the other references on scale: read
    # against the seaplane its lagoon is only ~30 m across, yet it shows no ocean
    # at any frame edge, which is impossible for a 222 m island. 196 m altitude is
    # the compromise - the cove reads at the right proportion and only a little
    # ocean shows at the corners. See reports/REFERENCE_ANALYSIS.md.
    "CAM_REF_04_LAGOON_TOPDOWN": dict(
        loc=(2.00, 16.00, 196.0), rot=(9.00, 0.00, 2.00), lens=28.00,
        res=(1920, 1038), ref="REF_04_LAGOON_TOPDOWN"),
    "CAM_REF_05_CAVE_PASSAGE": dict(
        loc=(2.71, -50.0, 1.60), rot=(91.50, 0.00, 0.00), lens=35.00,
        res=(1102, 620), ref="REF_05_CAVE_PASSAGE"),
    "CAM_REF_06_ISLAND_AERIAL": dict(
        loc=(-17.52, -247.00, 202.00), rot=(51.40, 0.00, -3.00), lens=41.04,
        res=(1448, 1086), ref="REF_06_ISLAND_AERIAL"),
}

DIAG_CAMERAS = {
    "CAM_DIAG_TOP":   dict(loc=(0, 10, 320), rot=(0, 0, 0), ortho=290.0, res=(1024, 1024)),
    "CAM_DIAG_FRONT": dict(loc=(0, -360, 40), rot=(90, 0, 0), ortho=290.0, res=(1024, 1024)),
    "CAM_DIAG_SIDE":  dict(loc=(360, 10, 40), rot=(90, 0, 90), ortho=290.0, res=(1024, 1024)),
    "CAM_DIAG_PLAYER_ENTRANCE": dict(loc=(0.0, -110.0, 1.7), rot=(88, 0, 0), lens=24.0, res=(1024, 640)),
    "CAM_DIAG_PLAYER_BEACH":    dict(loc=(14.5, 39.8, 5.5), rot=(82, 0, 160), lens=24.0, res=(1024, 640)),
    "CAM_DIAG_CLIFF_CLOSE":     dict(loc=(0.0, -9.9, 9.0), rot=(80, 0, 178), lens=50.0, res=(1024, 640)),
    "CAM_DIAG_WATERLINE":       dict(loc=(-92, -92, 2.2), rot=(88, 0, -36), lens=35.0, res=(1024, 640)),
}

SEAPLANE_WINGSPAN = 11.5
