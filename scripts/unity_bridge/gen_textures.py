"""
Generate the project's first AUTHORED textures. PIL + numpy only -- no Unreal, no editor.

Run:
    python gen_textures.py

WHAT THIS IS FOR
    Every surface in the island renders from flat procedural nodes today, and all four look
    briefs land on the same verdict: that is the single biggest untapped lever.
        cliffs.md   "Karst grain: luma sd ~50 inside a single sunlit face ... our walls have
                     luma sd ~23 across the ENTIRE wall including shadows; per-face it is
                     essentially zero. Biggest single gap."
        water-pool.md  "Authored ripple-band texture replacing the colour noise -- the single
                     biggest untapped lever (flat-shaded noise -> authored texture)."
        sky.md      "Authored cloud texture -- the untapped lever."
        beach-rocks.md "Sand has zero texture. No speckle, no metre-scale undulation."
    A Noise node cannot make a hard tonal step or a flat-based cumulus. A texture can. This
    script writes five of them; `import_textures.py` carries them into Unreal.

SEAMLESS TILING: THE METHOD, AND THE PROOF
    Every field here is built ON A TORUS, not blended at the edges:
      * noise      -- white noise filtered by a Gaussian in the FREQUENCY domain (FFT). A
                      circular convolution is periodic by construction; there is no edge to
                      hide.
      * cell noise -- jittered-grid Worley whose neighbour lookup wraps with `% cells`, so the
                      cell at u=0.999 sees the same points as the cell at u=0.001.
      * fleck noise-- a coarse random grid nearest-upsampled by an integer factor.
      * derivatives-- np.roll, which wraps.
    None of that is proof, so the script MEASURES it. For each saved image it reports
    `seam_max`  = max |first column - last column| (and row), in normalised 0..1 units, and
    `seam_ratio`= that value divided by the 99.9th percentile of INTERIOR neighbour-pixel
                  differences. A toroidal field scores around or below 1.0: the wrap seam
                  is no worse a discontinuity than any other pixel pair, and a smooth field
                  (T_Water_Ripple_N) scores well below 1 because its steepest interior
                  gradient is steeper than whatever happens to sit on the seam. What is
                  DISQUALIFYING is a ratio well above 1 -- that is a field that escaped the
                  torus, and it draws a line across the cliff in the render. Gate: < 2.5.
    T_Cloud_Mask is equirectangular: it wraps in AZIMUTH only, so its Y seam is reported as
    n/a by design (the horizon and the zenith are not neighbours).

COLOUR SPACE
    Two different jobs, two different rules, and mixing them up is a 2x brightness error:
      * T_Sand_Grain_D is an ALBEDO. It stores the sRGB bytes sampled from the reference and
        is imported with srgb=True, so the sampler decodes it. Worked example for the base
        sand #EFE1CC (241,226,203 is the reference sample at ideal-02 (420,480); we use the
        slightly cooler #EFE1CC the beach brief names as the recipe base):
            R: 239/255 = 0.93725 -> (0.93725+0.055)/1.055 = 0.94053 -> ^2.4 = 0.8632
            G: 225/255 = 0.88235 -> (0.88235+0.055)/1.055 = 0.88848 -> ^2.4 = 0.7529
            B: 204/255 = 0.80000 -> (0.80000+0.055)/1.055 = 0.81043 -> ^2.4 = 0.6039
        i.e. linear (0.863, 0.753, 0.604) reaches the material. `srgb_to_linear` below does
        this arithmetic for every constant and prints it, so it is checkable and not a claim.
      * T_Limestone_Karst_D and T_Cloud_Mask are DATA (a multiplier, a coverage mask). They
        are stored LINEAR and imported with srgb=False. If the karst multiplier were ever
        imported as sRGB the stored 0.5 (= multiplier 1.0, see ENCODING) would decode to
        0.214 instead of 0.5 -- a 2.3x error that still looks like a texture in the browser.

ENCODING
    T_Limestone_Karst_D holds an albedo MULTIPLIER whose range is 0.55-1.35 (cliffs.md plan
    item 1), which does not fit 0..1. It is stored as multiplier / KARST_ENCODE_SCALE (2.0)
    in 16 bits; the material must multiply by 2.0 after sampling. 16 bits because the encode
    halves the resolution of the multiplier and because the same field feeds the normal map.
    The scale is written into the sidecar manifest so make_materials.py reads it rather than
    re-deriving it.

VERIFYING THE OUTPUT
    Pillow reads a 16-bit RGB PNG by truncating it to 8 bits per channel (mode "RGB", max
    255), so a preview script that opens T_*_N.png with PIL and divides by 65535 gets a black
    image and no warning. The 16-bit files here are written by the encoder below and should
    be read back through the IHDR/IDAT path, not through PIL. 16-bit GRAYSCALE opens
    correctly as mode "I;16"; only 16-bit RGB truncates.

DETERMINISM
    One MASTER_SEED at the top; every field draws from `rng_for(name)`, whose stream is keyed
    by a CRC of the texture name, so adding a sixth texture cannot reshuffle the other five.
    A reseed and an art change are indistinguishable in a render, which is why there is no
    wall-clock anywhere in this file.
"""

import json
import math
import os
import struct
import sys
import zlib

import numpy as np
from PIL import Image


# ----------------------------------------------------------------------------------------
# Paths, seed, and every tunable. No literals below this block.
# ----------------------------------------------------------------------------------------

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.abspath(os.path.join(HERE, "..", "..", "exports", "textures"))
RESULT_PATH = os.path.join(HERE, "gen_textures_result.json")
MANIFEST_PATH = os.path.join(OUT_DIR, "generated_textures.json")

MASTER_SEED = 20260901

# --- T_Limestone_Karst_D / _N ------------------------------------------------------------
# 8 m tile at 2048 px = 256 px/m. cliffs.md feature 5 puts the clumps at 0.2-1.5 m, so the
# smallest clump is 51 px across: comfortably resolved, and the tile is big enough that the
# 1.5 m clumps do not read as a grid.
# ----------------------------------------------------------------------------------------
# KARST RETUNE, 2026-09-01 (blocker-plan F5). The previous constants spent 30.1% of the
# map's variance below 0.15 m -- wavelengths that are pure mip-food at both shot distances
# (the cove samples this map at ~mip 5) -- while the >3 m islands carried enough energy to
# pin the material clamp and read as pale splattered blotches. Thirteen constants moved to
# push energy into the 0.3-2.0 m band that survives the mip chain, verified OFFLINE through
# a box-mip + material-transfer + 16-px-block pipeline before any editor time:
#   in-band (0.3-2.0 m) sd  0.0523 -> 0.0626      <0.15 m variance share  30.1% -> 24.7%
#   delivered block-luma std, cove   14.3 -> 18.1 (p10 13.7)   aerial  12.6 -> 15.9
#   +2-mip oblique/streaming stress: 8.7 -> 11.7   clamp-flat texels 1.52% (budget 2%)
# Stored sd moves 0.0907 -> 0.1065; the material's manifest assert (make_materials.py) is
# calibrated to that band and will fail the build loudly if the two drift apart again.
# ----------------------------------------------------------------------------------------
KARST_RES = 2048
KARST_TILE_M = 8.0
KARST_ENCODE_SCALE = 2.0
# "hard tonal steps ... plateaus of near-constant tone for 20-40 px" (cliffs.md, the y=392
# profile). Seven levels over the fBm gives plateaus averaging ~1.1 m across at this feature
# size -- the reference's 4-7 m facets come from the joint texture and the geometry; this one
# carries the sub-metre facet break-up.
KARST_FACET_LEVELS = 6
KARST_FACET_FEATURE_M = 1.2
KARST_BLOCK_CELLS_X = 8          # 1.0 m wide blocks
KARST_BLOCK_CELLS_Y = 5          # 1.6 m tall  -- wider-than-tall, per feature 4
# Nodule octaves, cells across the 8 m tile -> 0.89 / 0.44 / 0.22 / 0.11 m. Four, not three:
# the first pass used three and the preview came out smooth between features, because the
# finest octave was still 0.22 m = 57 texels and nothing lived below it.
KARST_NODULE_CELLS = (7, 13, 27, 51)
KARST_NODULE_WEIGHTS = (0.45, 0.31, 0.16, 0.08)
# Each nodule octave contributes a FLAT per-cell tone, not a smooth F2-F1 ridge. The ridge
# version rendered as a soft mottle -- the second preview showed a haze with no clumps in it
# at all -- and cliffs.md is explicit that this texture is hard: "pits have hard dark centres
# and bright rims, which is what makes the texture read hard rather than mossy", and feature
# 4's steps are "1-2 px tonal cliffs". F2-F1 is kept, but only to cut the thin dark crack
# line that runs between touching nodules (it goes to zero exactly on a cell border).
KARST_CRACK_WIDTH = 0.10         # crack width as a fraction of the octave's cell radius
KARST_CRACK_DEPTH = 0.42         # how far a crack line pulls the tone down, per octave
KARST_GRAIN_PX = 2.5             # texel-scale grain. cliffs.md measures min/max 17/244 INSIDE
KARST_GRAIN_SD = 0.035           # one sunlit face; without this the field is glass between pits
KARST_AMP_CELLS = 4              # 2 m per-cell amplitude law: "some facets nearly smooth,
KARST_AMP_LEVELS = 3             # some riddled" -- feature 5 `variation:`
KARST_AMP_RANGE = (0.60, 1.00)
# Relative weights of the four body layers. These are RELATIVE -- the sum is renormalised to
# KARST_BODY_SD below -- so what they set is which layer you actually see. First balance had
# block at 0.22 against nodule at 0.50 and the 1 m Voronoi blocks swallowed the whole tile:
# a 2 m preview crop showed six flat polygons and nothing else. The nodular clump grain is
# the feature the brief is asking for (feature 5), so it leads; the blocks stay as a hint,
# because the 24 m joint texture of plan item 2 is where the big facets belong.
KARST_W_FACET = 0.22
KARST_W_BLOCK = 0.18
KARST_W_NODULE = 0.68
# Pits at THREE scales (cells across the tile, area coverage each) -> 0.36 / 0.18 / 0.09 m
# pits, 11.5% of area in total. One scale produced a polka-dot field of identical discs in
# the first preview: that is CLAUDE.md grading rule 1, "any procedural feature running at ONE
# frequency", and it is the most reliable tell that something was generated.
KARST_PIT_SCALES = ((15, 0.055), (31, 0.060), (63, 0.055))
# Pit outlines are thresholded on F1 MINUS a noise field, so the boundary is ragged. A plain
# F1 threshold is a circle by definition -- distance from a point -- and karst pits are not
# circles. 0.55 of a cell radius of perturbation is enough to break every outline.
KARST_PIT_RAGGED = 0.55
KARST_PIT_RAGGED_FEATURE_M = 0.10
KARST_PIT_DEPTH_RANGE = (0.35, 1.00)   # per-pit depth: most pits shallow, a few bite
KARST_PIT_CLUSTER_FEATURE_M = 1.8      # "pits cluster along partings ... density higher on old
KARST_PIT_CLUSTER_BIAS = 0.35          # weathered faces, near zero on fresh scars"
# How hard the per-cell amplitude mask suppresses pits on a smooth facet. At 1.0 (the first
# try) the shift is a whole cell radius, which excludes every non-maximal amp cell outright
# and left two thirds of the tile with no pits at all; 0.45 keeps the law without the cliff.
KARST_PIT_AMP_BIAS = 0.45
# 0.55 leaves a full-depth pit at 0.45x its face. cliffs.md samples a pit dark #5c472e
# (luma 72) against #baa186 (luma 163) on the same face: 0.44x. Applied multiplicatively AFTER
# the body is normalised, otherwise the sd normalisation eats it (see build_limestone_karst).
KARST_PIT_DARK = 0.55
KARST_RIM_BRIGHT = 0.14          # bleached rims are what make it read hard, not mossy
# Target statistics of the multiplier. The brief wants luma sd ~50 on a mean of 134 inside one
# sunlit face (sd/mean = 0.37); roughly half of that in the reference is facet SHADING, which
# here comes from the normal map. The smooth body carries sd 0.13 and the pits add the rest --
# the whole field lands near 0.21, reported by the summary table rather than assumed.
KARST_TARGET_MEAN = 1.0
KARST_BODY_SD = 0.150
# Plan item 1 proposed 0.55-1.35. The floor is opened to 0.45 because a 0.45x pit sitting on a
# below-mean facet lands under 0.55 and would clamp flat, destroying exactly the contrast the
# pit exists for; 0.45 is still above the darkest measured ratio (#5c472e/#c3af8d = 0.40).
KARST_CLAMP = (0.36, 1.40)
# Height contributions, metres. Facet steps dominate; pits are deep and narrow.
KARST_H_FACET_M = 0.10
KARST_H_BLOCK_M = 0.04
KARST_H_NODULE_M = 0.05
KARST_H_GRAIN_M = 0.004
KARST_H_PIT_M = 0.06
KARST_H_RIM_M = 0.012

# --- T_Water_Ripple_N --------------------------------------------------------------------
# water-pool.md feature 2: crest spacing 0.3-0.7 m grouped by a 3-6 m swell. A 6 m tile at
# 1024 px = 170.7 px/m; the 0.5 m band is 85 px, the swell is one full period of the tile.
# Wave numbers are INTEGERS over the tile, which is what keeps the sinusoid tiling exactly.
WATER_RES = 1024
WATER_TILE_M = 6.0
WATER_BAND_A = (2, 12)           # nx, ny -> 0.50 m crest spacing, tilted ~9 deg off horizontal
WATER_BAND_B = (-3, 9)           # 0.67 m, crossing the first: this is what makes the bands
                                 # interlock and fork instead of running parallel
WATER_SWELL = (1, 2)             # 3.0 m grouping, "lighter and darker fields"
WATER_WARP_FEATURE_M = 3.0       # domain warp scale, per the brief's "+-0.25 m warp at 3 m"
WATER_WARP_M = 0.25              # +-0.25 m of warp at a 0.5 m wavelength = +-pi of phase,
                                 # which is what produces Y-junctions and dead ends
WATER_AMP_A_M = 0.012            # 1.2 cm crest -> max slope 2*pi*0.012/0.50 = 0.15 (8.6 deg)
WATER_AMP_B_M = 0.005
# Band B gets a HEAVIER warp than band A. With both warped by 0.25 m the two crossing fields
# stayed in step often enough to draw a plaid of closed lozenges in the preview, and
# water-pool.md is explicit that the bands are "Y-junctions and dead-ends, never closed
# cells". 0.40 m on a 0.67 m wavelength is +-1.2 turns of phase: B can no longer hold a
# constant angle against A for more than a metre or so.
WATER_WARP_B_M = 0.40
WATER_SWELL_DEPTH = 0.55         # swell modulates band amplitude 0.45..1.0

# --- T_Cloud_Mask ------------------------------------------------------------------------
# Equirect: U = azimuth/2pi, V from the dome material's own UV chain, which sky.md specifies
# as `saturate(-z)` of the view direction -- so V is SIN(elevation), not elevation/90. V=1
# (zenith) at row 0, V=0 (horizon) at the last row; the street at V 0.06-0.12 is therefore
# 3.4-6.9 deg above the horizon, which is where a haze-line cumulus street belongs.
# U is 2048 px / 360 deg = 5.69 px/deg (sky.md's own figure) AT THE HORIZON ONLY: a cloud of
# angular width a at elevation e spans a/cos(e) of azimuth, so its pixel width must be
# stretched by 1/cos(e) = 1/sqrt(1-V^2) or every overhead cloud renders narrower than it was
# authored. Missing that stretch is why the first pass measured 2.0% overhead coverage
# against the reference's 5-8%.
CLOUD_W, CLOUD_H = 2048, 1024
CLOUD_STRETCH_MAX = 4.0          # cap: at V > 0.968 the equirect stretch runs away
# Cluster count is set by the coverage arithmetic, not by taste. The street band (V 0.04-0.14)
# is ~103 rows tall here; a cluster is ~10-14 px tall and ~25 px wide, so reaching the
# reference's 40-60% row coverage needs roughly 2048*0.5/25 = 41 clusters intersecting EACH
# band row, i.e. hundreds around the full 360 deg ring. Measured: 130 clusters gave a 9.5%
# street peak, 460 gave 39%, 980 gives 45.7% at the street and 5.2% above V=0.40 -- which is
# the reference's 40-60% / 5-8% pair. The result json carries all three numbers every run.
CLOUD_CLUSTERS = 980
CLOUD_CLUMPS = 7                 # clustered, not evenly strewn (sky.md feature 4 `pattern:`)
CLOUD_CLUMP_FRACTION = 0.72
CLOUD_STREET_V = 0.085           # coverage peaks at V 0.06-0.12
CLOUD_STREET_SD = 0.032   # tighter than a guess: sd 0.032 in V is 33 rows, so the street
                          # stays a BAND rather than a haze spread over a third of the dome
CLOUD_SCATTER_FRACTION = 0.48    # the rest float overhead: "near-empty blue overhead" at
                                 # 5-8% coverage. That is a small number per row but a large
                                 # solid angle, so it still takes ~380 puffs around the ring
CLOUD_SCATTER_V = (0.16, 0.78)
CLOUD_DISCS = (3, 9)             # discs per cluster
# Sizes are drawn LOG-uniformly across these ranges, not uniformly: sky.md measures the
# population running from 120-140 px large puffs down to 10-25 px horizon cloudlets in the
# same frame, a 10:1 spread with many more small than large. A uniform draw over a 1.8:1
# range gave a field of near-identical puffs -- one size is the same tell as one spacing.
CLOUD_WIDTH_DEG = (2.2, 9.0)     # 4-5 deg typical; -> 13-51 px at 5.69 px/deg
# The overhead population is the crispest and largest in either reference: ideal-02's sliver
# puffs run 60-140 px of a 1672 px frame, ~2-5 deg, and they are what the cove camera sees.
CLOUD_SCATTER_WIDTH_DEG = (2.6, 8.0)
CLOUD_SMALL_WIDTH_DEG = (0.5, 1.1)   # horizon cloudlets 0.4-0.9 deg
CLOUD_ASPECT = (2.0, 4.0)        # "wider than tall (2:1 to 4:1)"
# Asymmetric blur, and the arithmetic behind the numbers. sky.md quotes 1-2 px tops / 6-10 px
# bases, but those px are REFERENCE-FRAME px: ideal-01 is 1672 px over roughly 60 deg = 27.9
# px/deg, so a 4 px crisp top is 0.14 deg and a 10-20 px base is 0.36-0.72 deg. Converted to
# this texture's 5.69 px/deg that is 0.8 px and 2.0-4.1 px, NOT 6-10. Using the brief's raw
# px on a 10 px tall cloud would dissolve it entirely. Deviation recorded here on purpose.
CLOUD_BLUR_TOP_PX = 0.8
CLOUD_BLUR_BASE_PX = 3.5
CLOUD_EDGE_WARP = 0.22           # domain-warped fBm edges (2-3 octaves) per the plan
CLOUD_THRESHOLD = 0.50

# --- T_Sand_Grain_D ----------------------------------------------------------------------
# beach-rocks.md plan item 3 says 1024 over 2.0 m; the task sheet asks for ~4 m to reduce the
# visible repeat along a 40 m beach (its own rule-1 check). 1024 px / 4 m = 256 px/m, so a
# 2 px fleck is 0.8 cm -- coral-rubble grain, which is what "coarse, not powder" means.
SAND_RES = 1024
SAND_TILE_M = 4.0
SAND_BASE_HEX = "EFE1CC"         # beach-rocks.md feature 1 recipe base
SAND_FLECK_HEX = ("C9B896", "8F8266")
SAND_SHELL_HEX = "FBF3E4"
# Fleck cell counts across the 4 m tile -> cells of 6 / 12 / 24 px, i.e. grains of roughly
# 0.8 / 1.6 / 3.1 cm at 256 px/m. These were nearest-upsampled random blocks in the first
# pass and the preview came out as axis-aligned SQUARES: a grid-aligned fleck is a pixel-art
# tell, and sand grains are not squares. Same fix as the karst pits -- threshold a cell
# distance field with a noise-ragged boundary.
SAND_FLECK_CELLS = (170, 85, 42)
SAND_FLECK_COVERAGE = (0.060, 0.040, 0.025)   # 12.5% total, brief says "~10-15%"
SAND_FLECK_RAGGED = 0.40         # boundary perturbation, as a fraction of the cell radius
SAND_SHELL_CELLS = 210           # shell pops, ~2% of area at the finest grain scale
SAND_SHELL_COVERAGE = 0.020
SAND_BLOTCH_FEATURE_M = 0.45     # "soft 30-60 cm blotches, not lines"
SAND_BLOTCH_AMPLITUDE = 0.05     # "value varies +-6% at metre scale"
SAND_RIPPLE_WAVES = 16           # 0.25 m ripple lines across the 4 m tile
SAND_RIPPLE_AMPLITUDE = 0.025    # faint: the brief reads relief as value, not shading

# Unreal expects DirectX-convention normal maps (green DOWN). Flip this to False and the
# saved green channel becomes OpenGL/Unity convention. It is a one-line switch on purpose:
# a wrong-handed green channel looks like "the lighting is a bit off", never like an error.
GREEN_DOWN_DIRECTX = True


res = {"steps": [], "errors": [], "textures": {}}


def step(name, **kw):
    kw["step"] = name
    res["steps"].append(kw)
    print("[tex] %s %s" % (name, json.dumps(kw, default=float)))


# ----------------------------------------------------------------------------------------
# Colour
# ----------------------------------------------------------------------------------------

def srgb_to_linear(c):
    """sRGB 0..1 -> linear 0..1. The exact piecewise function, not the 2.2 approximation:
    linear = c/12.92 for c <= 0.04045 else ((c+0.055)/1.055)^2.4."""
    c = np.asarray(c, dtype=np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def hex_srgb(h):
    """'EFE1CC' -> np.array([239,225,204]) uint8, i.e. the sRGB bytes as sampled."""
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.uint8)


def report_linear(label, h):
    b = hex_srgb(h)
    lin = srgb_to_linear(b / 255.0)
    step("linear_conversion", swatch=label, hex="#" + h.lstrip("#").upper(),
         srgb=[int(x) for x in b], linear=[round(float(x), 4) for x in lin])
    return lin


# ----------------------------------------------------------------------------------------
# Toroidal field primitives. Everything below is periodic BY CONSTRUCTION.
# ----------------------------------------------------------------------------------------

def rng_for(name):
    key = zlib.crc32(name.encode("utf-8")) & 0xFFFFFFFF
    return np.random.default_rng([MASTER_SEED, key])


def fft_blur(a, sigma_px, wrap_y=True):
    """Gaussian blur as a circular convolution -> exactly periodic in x (and in y unless
    wrap_y is False, in which case the array is mirrored before the transform so the zenith
    does not bleed into the horizon)."""
    if sigma_px <= 0.0:
        return a.astype(np.float32).copy()
    h0 = a.shape[0]
    work = a if wrap_y else np.concatenate([a, a[::-1]], axis=0)
    h, w = work.shape
    ky = np.fft.fftfreq(h)[:, None]
    kx = np.fft.rfftfreq(w)[None, :]
    g = np.exp(-2.0 * (np.pi ** 2) * (sigma_px ** 2) * (kx ** 2 + ky ** 2))
    out = np.fft.irfft2(np.fft.rfft2(work) * g, s=(h, w))
    return np.ascontiguousarray(out[:h0]).astype(np.float32)


def spectral_noise(shape, feature_px, rng, octaves=1, gain=0.5, lacunarity=2.0, wrap_y=True):
    """fBm built from FFT-filtered white noise. Zero mean, unit sd, tiling. `feature_px` is
    the blob diameter of the coarsest octave."""
    total = np.zeros(shape, np.float32)
    amp, feat, norm = 1.0, float(feature_px), 0.0
    for _ in range(octaves):
        white = rng.standard_normal(shape).astype(np.float32)
        band = fft_blur(white, max(feat * 0.5, 0.6), wrap_y=wrap_y)
        sd = float(band.std()) or 1.0
        total += amp * (band / sd)
        norm += amp * amp
        amp *= gain
        feat /= lacunarity
    return total / math.sqrt(norm)


def worley_periodic(res_px, cells_x, cells_y, rng, tile_m, jitter=0.9):
    """Jittered-grid cellular noise on a torus. Returns (F1, F2, cell_id) with F1/F2 in
    METRES so the cell sizes in the briefs stay readable. The neighbour lookup wraps with
    `% cells`, which is the whole tiling argument."""
    px = rng.random((cells_y, cells_x)).astype(np.float32)
    py = rng.random((cells_y, cells_x)).astype(np.float32)
    px = 0.5 + (px - 0.5) * jitter
    py = 0.5 + (py - 0.5) * jitter

    u = ((np.arange(res_px, dtype=np.float32) + 0.5) / res_px)
    cu = u * cells_x
    cv = u * cells_y
    i0 = np.floor(cu).astype(np.int32)
    j0 = np.floor(cv).astype(np.int32)

    mx = tile_m / cells_x          # metres per cell unit, x
    my = tile_m / cells_y

    big = np.float32(1.0e9)
    f1 = np.full((res_px, res_px), big, np.float32)
    f2 = np.full((res_px, res_px), big, np.float32)
    cid = np.zeros((res_px, res_px), np.int32)

    cu2 = cu[None, :]
    cv2 = cv[:, None]
    for dj in (-1, 0, 1):
        nj = j0[:, None] + dj
        wj = np.mod(nj, cells_y)
        for di in (-1, 0, 1):
            ni = i0[None, :] + di
            wi = np.mod(ni, cells_x)
            ppx = px[wj, wi] + ni.astype(np.float32)
            ppy = py[wj, wi] + nj.astype(np.float32)
            dx = (ppx - cu2) * mx
            dy = (ppy - cv2) * my
            d = np.sqrt(dx * dx + dy * dy, dtype=np.float32)
            closer = d < f1
            f2 = np.where(closer, f1, np.minimum(f2, d))
            cid = np.where(closer, wj * cells_x + wi, cid)
            f1 = np.where(closer, d, f1)
    return f1, f2, cid


def posterise(a, levels):
    """Hard tonal steps. The brief's loudest property is that the shading between steps is
    FLAT ('a full 100-point step inside 12 px, then a plateau of near-constant tone'), so
    this deliberately does not smooth anything."""
    lo, hi = float(a.min()), float(a.max())
    t = np.clip((a - lo) / max(hi - lo, 1e-6), 0.0, 1.0)
    q = np.minimum(np.floor(t * levels), levels - 1)
    return ((q + 0.5) / levels).astype(np.float32)


def dilate4(mask):
    """One-texel 4-neighbour dilation, wrapping (np.roll)."""
    m = mask
    return (m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1))


def normalise_to(a, mean, sd):
    cur_sd = float(a.std()) or 1.0
    return (a - float(a.mean())) * (sd / cur_sd) + mean


def height_to_normal(h_m, tile_m):
    """Tangent-space normal by central differences on a periodic height field, in metres, so
    the slope is a real slope and not a texel-count artefact."""
    px_m = tile_m / h_m.shape[0]
    dh_dx = (np.roll(h_m, -1, axis=1) - np.roll(h_m, 1, axis=1)) / (2.0 * px_m)
    dh_drow = (np.roll(h_m, -1, axis=0) - np.roll(h_m, 1, axis=0)) / (2.0 * px_m)
    dh_dy = -dh_drow                      # image rows run DOWN; tangent +Y runs up
    nx = -dh_dx
    ny = -dh_dy
    nz = np.ones_like(h_m)
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx * inv, ny * inv, nz * inv
    if GREEN_DOWN_DIRECTX:
        ny = -ny
    return np.stack([nx * 0.5 + 0.5, ny * 0.5 + 0.5, nz * 0.5 + 0.5], axis=-1).astype(np.float32)


# ----------------------------------------------------------------------------------------
# PNG output. Pillow cannot write 16-bit RGB (its PNG plugin tops out at I;16 grayscale), so
# 16-bit files go through a small encoder here; 8-bit files go through Pillow. Both paths are
# byte-deterministic.
# ----------------------------------------------------------------------------------------

def _png_chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def write_png16(path, arr):
    """arr: (H,W) or (H,W,3) float 0..1 -> 16-bit PNG, colour type 0 or 2."""
    a = np.clip(arr, 0.0, 1.0)
    q = np.rint(a * 65535.0).astype(">u2")
    if q.ndim == 2:
        colour_type, channels = 0, 1
        h, w = q.shape
    else:
        colour_type, channels = 2, q.shape[2]
        h, w, _ = q.shape
        if channels != 3:
            raise ValueError("write_png16 wants 1 or 3 channels")
    raw = bytearray()
    rowbytes = q.reshape(h, -1).tobytes()
    stride = w * channels * 2
    for y in range(h):
        raw.append(0)                                  # filter type 0 (None)
        raw += rowbytes[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", w, h, 16, colour_type, 0, 0, 0)
    blob = (b"\x89PNG\r\n\x1a\n"
            + _png_chunk(b"IHDR", ihdr)
            + _png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _png_chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(blob)
    return q.astype(np.float32) / 65535.0


def write_png8(path, arr):
    """arr: (H,W) or (H,W,3) float 0..1 -> 8-bit PNG via Pillow."""
    a = np.clip(arr, 0.0, 1.0)
    q = np.rint(a * 255.0).astype(np.uint8)
    Image.fromarray(q, mode="L" if q.ndim == 2 else "RGB").save(path, optimize=True)
    return q.astype(np.float32) / 255.0


def decode_png_unfiltered(path):
    """Decode a PNG this script wrote with the 16-bit encoder above (filter type 0 on every
    scanline, colour type 0 or 2). Returns floats 0..1.

    This exists to prove the hand-rolled encoder. A 16-bit PNG that is subtly wrong -- a
    byte-order slip, an off-by-one stride -- still opens, still shows a picture, and only
    announces itself as a strange-looking cliff after a 25 minute render. Pillow cannot be
    used as the check: it truncates 16-bit RGB to 8 bits without complaint."""
    data = open(path, "rb").read()
    pos, idat = 8, bytearray()
    w = h = depth = ctype = None
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        tag = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + ln]
        pos += 12 + ln
        if tag == b"IHDR":
            w, h, depth, ctype = struct.unpack(">IIBB", chunk[:10])
        elif tag == b"IDAT":
            idat += chunk
        elif tag == b"IEND":
            break
    raw = zlib.decompress(bytes(idat))
    ch = 3 if ctype == 2 else 1
    stride = w * ch * (2 if depth == 16 else 1)
    rows = np.frombuffer(raw, dtype=np.uint8).reshape(h, stride + 1)
    if int(rows[:, 0].max()) != 0:
        raise ValueError("%s uses PNG row filters this decoder does not implement" % path)
    px = rows[:, 1:]
    if depth == 16:
        q = px.reshape(h, w, ch, 2).astype(np.uint32)
        out = ((q[..., 0] << 8) | q[..., 1]).astype(np.float32) / 65535.0
    else:
        out = px.reshape(h, w, ch).astype(np.float32) / 255.0
    return out[..., 0] if ch == 1 else out


def verify_roundtrip(path, expected, bit_depth):
    """Read the file back and compare. 16-bit goes through the decoder above; 8-bit goes
    through Pillow, which reads 8-bit correctly and is a genuinely independent reader."""
    if bit_depth == 16:
        got = decode_png_unfiltered(path)
    else:
        arr = np.asarray(Image.open(path)).astype(np.float32) / 255.0
        got = arr
    if got.shape != expected.shape:
        return {"roundtrip_ok": False, "roundtrip_note": "shape %s != %s" % (got.shape,
                                                                            expected.shape)}
    d = float(np.abs(got - expected).max())
    return {"roundtrip_ok": d <= (1.0 / 65535.0 if bit_depth == 16 else 1.0 / 255.0) * 0.51,
            "roundtrip_max_diff": d}


def read_ihdr(path):
    """Read width/height/bit depth/colour type straight out of the file, because that is the
    only statement about the PNG that cannot be wrong."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    w, h, depth, ctype = struct.unpack(">IIBB", head[16:26])
    return {"width": int(w), "height": int(h), "bit_depth": int(depth),
            "colour_type": int(ctype)}


# ----------------------------------------------------------------------------------------
# The seam measurement. See the module docstring for what the two numbers mean.
# ----------------------------------------------------------------------------------------

def seam_report(arr, wrap_y=True):
    a = arr if arr.ndim == 3 else arr[:, :, None]
    dx_seam = float(np.abs(a[:, 0, :] - a[:, -1, :]).max())
    dx_int = np.abs(np.diff(a, axis=1))
    p999_x = float(np.percentile(dx_int, 99.9)) or 1e-6
    out = {"seam_x_max": dx_seam, "seam_x_ratio": dx_seam / p999_x,
           "interior_p999_x": p999_x}
    if wrap_y:
        dy_seam = float(np.abs(a[0, :, :] - a[-1, :, :]).max())
        dy_int = np.abs(np.diff(a, axis=0))
        p999_y = float(np.percentile(dy_int, 99.9)) or 1e-6
        out.update({"seam_y_max": dy_seam, "seam_y_ratio": dy_seam / p999_y,
                    "interior_p999_y": p999_y})
    else:
        out.update({"seam_y_max": None, "seam_y_ratio": None, "interior_p999_y": None})
    return out


def record(name, path, arr, bit_depth, tile_m, wrap_y=True, notes=""):
    ihdr = read_ihdr(path)
    lum = arr if arr.ndim == 2 else arr.mean(axis=-1)
    s = seam_report(arr, wrap_y=wrap_y)
    info = {
        "file": os.path.basename(path),
        "path": path,
        "width": ihdr["width"], "height": ihdr["height"],
        "bit_depth": ihdr["bit_depth"], "colour_type": ihdr["colour_type"],
        "channels": 1 if arr.ndim == 2 else arr.shape[2],
        "mean": float(lum.mean()), "sd": float(lum.std()),
        "min": float(lum.min()), "max": float(lum.max()),
        "tile_m": tile_m, "wraps_y": bool(wrap_y),
        "bytes": os.path.getsize(path),
        "notes": notes,
    }
    info.update(s)
    info.update(verify_roundtrip(path, arr, ihdr["bit_depth"]))
    if not info["roundtrip_ok"]:
        res["errors"].append("%s did not survive a decode round trip: %s"
                             % (name, info.get("roundtrip_note",
                                               info.get("roundtrip_max_diff"))))
    res["textures"][name] = info
    step("wrote", texture=name, size=[ihdr["width"], ihdr["height"]],
         bit_depth=ihdr["bit_depth"], seam_x_ratio=round(s["seam_x_ratio"], 3))
    return info


# ----------------------------------------------------------------------------------------
# 1 + 2. T_Limestone_Karst_D / _N
# ----------------------------------------------------------------------------------------

def build_limestone_karst():
    """cliffs.md feature 5 ('karst pitting / clumpy nodular grain') plus the hard-step law of
    feature 4. Plan item 1's recipe, with the two corrections the first preview forced:

      * pits at three scales with NOISE-RAGGED outlines and per-pit depth, not one scale of
        identical discs. The first pass thresholded a single F1 field and produced polka
        dots -- one frequency, one size, one depth, which is what CLAUDE.md's first grading
        rule says reads as generated on sight.
      * a texel-scale grain octave, because the first pass was perfectly smooth between its
        features, and the brief's evidence is a luma sd of ~50 with min/max 17/244 INSIDE a
        single sunlit face -- not a field with three feature sizes and glass between them.

    Everything sits on posterised facet plateaus rather than a smooth gradient, per the
    reference profile at ideal-02 y=392: a 100-luma step in 12 px, then a flat plateau."""
    r = KARST_RES
    tile = KARST_TILE_M
    ppm = r / tile
    rng = rng_for("limestone_karst")

    # --- facet plateaus. Posterised, never smoothed.
    base = spectral_noise((r, r), KARST_FACET_FEATURE_M * ppm, rng, octaves=3, gain=0.55)
    facet = posterise(base, KARST_FACET_LEVELS) - 0.5              # -0.5..+0.5, flat steps

    # --- per-block flat tone. Blocks 1.0 x 1.6 m, one constant tone each, hard edges:
    # feature 4 'each block face is one flat tone; neighbours differ by 20-100+ luma'.
    _, _, block_id = worley_periodic(r, KARST_BLOCK_CELLS_X, KARST_BLOCK_CELLS_Y, rng, tile)
    block_lut = rng.normal(0.0, 1.0, KARST_BLOCK_CELLS_X * KARST_BLOCK_CELLS_Y).astype(np.float32)
    block = block_lut[block_id]

    # --- nodular clumps at 0.89 / 0.44 / 0.22 / 0.11 m. Four octaves of flat per-cell tone
    # (hard edges, a mosaic) plus a thin dark crack line on every cell border. Four scales,
    # each with its own tone law, is the anti-corduroy insurance: no single spacing survives
    # in the result, and the expression differs octave to octave because the crack width
    # scales with the cell.
    nodule = np.zeros((r, r), np.float32)
    crack = np.ones((r, r), np.float32)
    for cells, w in zip(KARST_NODULE_CELLS, KARST_NODULE_WEIGHTS):
        f1, f2, cid = worley_periodic(r, cells, cells, rng, tile)
        lut = rng.normal(0.0, 1.0, cells * cells).astype(np.float32)
        nodule += w * lut[cid]
        seam_m = KARST_CRACK_WIDTH * (tile / cells) * 0.5
        seam = np.clip((f2 - f1) / max(seam_m, 1e-6), 0.0, 1.0)
        crack *= 1.0 - KARST_CRACK_DEPTH * w * (1.0 - seam)

    # --- texel-scale grain, the thing that keeps a 1 m crop from being flat
    grain = spectral_noise((r, r), KARST_GRAIN_PX, rng, octaves=2, gain=0.6) * KARST_GRAIN_SD

    # --- per-cell amplitude law, hard-quantised (feature 5 `variation:`).
    _, _, amp_id = worley_periodic(r, KARST_AMP_CELLS, KARST_AMP_CELLS, rng, tile)
    amp_lut = rng.random(KARST_AMP_CELLS * KARST_AMP_CELLS).astype(np.float32)
    amp_q = np.minimum(np.floor(amp_lut * KARST_AMP_LEVELS), KARST_AMP_LEVELS - 1)
    amp_lut = KARST_AMP_RANGE[0] + (amp_q / (KARST_AMP_LEVELS - 1.0)) * (
        KARST_AMP_RANGE[1] - KARST_AMP_RANGE[0])
    amp = amp_lut[amp_id]

    # --- pits. Per scale: threshold (F1 - ragged noise) at the quantile that delivers the
    # requested coverage exactly, carry a per-cell depth so most pits are shallow and a few
    # bite, and bias by a 1.8 m cluster field so pits gather on some faces and leave others
    # clean -- feature 5 says density is "higher on old weathered faces, near zero on fresh
    # scars", which is a spatial law, not a global density.
    cluster = spectral_noise((r, r), KARST_PIT_CLUSTER_FEATURE_M * ppm, rng, octaves=2)
    pit_depth = np.zeros((r, r), np.float32)
    pit_any = np.zeros((r, r), bool)
    rim_any = np.zeros((r, r), bool)
    for cells, coverage in KARST_PIT_SCALES:
        f1, _, cid = worley_periodic(r, cells, cells, rng, tile)
        cell_radius_m = tile / cells * 0.5
        ragged = spectral_noise((r, r), KARST_PIT_RAGGED_FEATURE_M * ppm, rng, octaves=2)
        field = (f1
                 - KARST_PIT_RAGGED * cell_radius_m * ragged
                 - KARST_PIT_CLUSTER_BIAS * cell_radius_m * cluster
                 + KARST_PIT_AMP_BIAS * (1.0 - amp) * cell_radius_m)
        m = field < float(np.quantile(field, coverage))
        depth_lut = rng.uniform(KARST_PIT_DEPTH_RANGE[0], KARST_PIT_DEPTH_RANGE[1],
                                cells * cells).astype(np.float32)
        pit_depth = np.maximum(pit_depth, np.where(m, depth_lut[cid], 0.0))
        rim_any |= (dilate4(m) & ~m)
        pit_any |= m
    rim_any &= ~pit_any
    pit_f = pit_depth
    rim_f = rim_any.astype(np.float32)

    # --- albedo multiplier, in two stages, and the order matters. The body (facets, blocks,
    # nodules, grain) is normalised to a target sd first; the pits and rims are applied AFTER,
    # as MULTIPLIERS, so their contrast is an absolute ratio instead of something the sd
    # normalisation silently rescales. The first attempt did it in one sum and the pits came
    # out at 0.76x the surrounding face -- the reference pair is #5c472e (luma 72) inside a
    # pit against #baa186 (luma 163) beside it, i.e. 0.44x, and 0.76x is the difference
    # between "karst" and "dirty".
    body = (1.0 + KARST_W_FACET * facet + KARST_W_BLOCK * block
            + KARST_W_NODULE * nodule * amp + grain) * crack
    body = normalise_to(body, KARST_TARGET_MEAN, KARST_BODY_SD)
    mult = body * (1.0 - KARST_PIT_DARK * pit_f) * (1.0 + KARST_RIM_BRIGHT * rim_f)
    mult *= KARST_TARGET_MEAN / float(mult.mean())     # re-centre; multiplicative, so the
    mult = np.clip(mult, KARST_CLAMP[0], KARST_CLAMP[1])   # pit/face ratio survives

    # --- height field, metres. Same features, different weights: the facet steps carry the
    # relief, the pits are deep and narrow, the rims are a hair proud.
    height = (KARST_H_FACET_M * facet
              + KARST_H_BLOCK_M * block * 0.5
              + KARST_H_NODULE_M * nodule * amp
              - KARST_H_NODULE_M * 0.6 * (1.0 - crack)
              + KARST_H_GRAIN_M * grain / max(KARST_GRAIN_SD, 1e-6)
              - KARST_H_PIT_M * pit_f
              + KARST_H_RIM_M * rim_f)
    # One texel of blur (0.6 px) on the height only: finite differences on a hard step produce
    # a single-texel normal spike that aliases badly at grazing angles in a forward renderer.
    # The ALBEDO keeps its hard edges -- that is where the reference's hard step lives.
    height = fft_blur(height, 0.6)

    d_path = os.path.join(OUT_DIR, "T_Limestone_Karst_D.png")
    n_path = os.path.join(OUT_DIR, "T_Limestone_Karst_N.png")
    d_stored = write_png16(d_path, mult / KARST_ENCODE_SCALE)
    normal = height_to_normal(height, tile)
    n_stored = write_png16(n_path, normal)

    record("T_Limestone_Karst_D", d_path, d_stored, 16, tile,
           notes="albedo multiplier, stored value * %.1f = multiplier; mean %.3f sd %.3f "
                 "range %.2f-%.2f" % (KARST_ENCODE_SCALE, mult.mean(), mult.std(),
                                      mult.min(), mult.max()))
    record("T_Limestone_Karst_N", n_path, n_stored, 16, tile,
           notes="tangent-space, green %s; peak slope %.2f"
                 % ("down (DirectX)" if GREEN_DOWN_DIRECTX else "up (OpenGL)",
                    float(np.abs((normal[..., 0] - 0.5) * 2.0).max())))

    # Two gates the brief names explicitly, measured here so a bad regeneration is visible
    # before it costs a render cycle.
    res["textures"]["T_Limestone_Karst_D"]["gate_multiplier_mean_1"] = bool(
        abs(float(mult.mean()) - 1.0) < 0.01)
    res["textures"]["T_Limestone_Karst_D"]["gate_pit_darkness"] = float(
        mult[pit_any].mean() / mult[~pit_any].mean())
    res["textures"]["T_Limestone_Karst_D"]["pit_coverage"] = float(pit_any.mean())
    deep = pit_depth > 0.9
    res["textures"]["T_Limestone_Karst_D"]["deepest_pit_ratio"] = (
        float(mult[deep].mean() / mult[~pit_any].mean()) if deep.any() else None)
    res["textures"]["T_Limestone_Karst_D"]["facet_levels"] = KARST_FACET_LEVELS
    res["textures"]["T_Limestone_Karst_D"]["encode_scale"] = KARST_ENCODE_SCALE


# ----------------------------------------------------------------------------------------
# 3. T_Water_Ripple_N
# ----------------------------------------------------------------------------------------

def build_water_ripple_normal():
    """water-pool.md feature 2: 'interlocking sinuous bands', crest spacing 0.3-0.7 m, grouped
    by a 3-6 m swell, 'Y-junctions and dead-ends, never closed cells'. The brief is explicit
    that this is a NORMAL phenomenon, not albedo ('bright band = slope catching low-elevation
    pale sky'), so the deliverable is a normal map and nothing else.

    Construction: two crossing sinusoidal band fields whose phase is domain-warped by a 3 m
    noise. A +-0.25 m warp on a 0.50 m wavelength is +-pi of phase, which is exactly the
    condition for phase dislocations -- that is where the forks and dead ends come from, and
    it is why this does not read as corduroy. Wave numbers are integers over the tile so the
    sinusoid closes on itself; the warp is FFT noise, which is periodic; therefore the sum is
    periodic. Divergence-free-ish in the sense that matters here: the height is a sum of
    travelling-wave modes, so the surface has no sources or sinks -- no pits, no domes, only
    crests and troughs that merge."""
    r = WATER_RES
    tile = WATER_TILE_M
    ppm = r / tile
    rng = rng_for("water_ripple")

    u = ((np.arange(r, dtype=np.float32) + 0.5) / r)[None, :]      # x, 0..1 across the tile
    v = ((np.arange(r, dtype=np.float32) + 0.5) / r)[:, None]

    warp_a = spectral_noise((r, r), WATER_WARP_FEATURE_M * ppm, rng, octaves=2, gain=0.5)
    warp_b = spectral_noise((r, r), WATER_WARP_FEATURE_M * 1.7 * ppm, rng, octaves=2, gain=0.5)
    warp_s = spectral_noise((r, r), WATER_WARP_FEATURE_M * 2.5 * ppm, rng, octaves=1)

    # phase warp in radians: (WATER_WARP_M / wavelength) * 2*pi per unit sd of the noise
    lam_a = tile / WATER_BAND_A[1]
    lam_b = tile / WATER_BAND_B[1]
    kw_a = 2.0 * np.pi * WATER_WARP_M / lam_a
    kw_b = 2.0 * np.pi * WATER_WARP_B_M / lam_b

    pa = 2.0 * np.pi * (WATER_BAND_A[0] * u + WATER_BAND_A[1] * v) + kw_a * warp_a
    pb = 2.0 * np.pi * (WATER_BAND_B[0] * u + WATER_BAND_B[1] * v) + kw_b * warp_b
    ps = 2.0 * np.pi * (WATER_SWELL[0] * u + WATER_SWELL[1] * v) + 0.8 * warp_s

    # swell groups the fine bands into lighter and darker fields (3-6 m), amplitude 0.45..1.0
    swell = 1.0 - WATER_SWELL_DEPTH * (0.5 + 0.5 * np.sin(ps))

    h = (WATER_AMP_A_M * swell * np.sin(pa)
         + WATER_AMP_B_M * (1.0 - 0.35 * swell) * np.sin(pb)).astype(np.float32)

    normal = height_to_normal(h, tile)
    path = os.path.join(OUT_DIR, "T_Water_Ripple_N.png")
    stored = write_png16(path, normal)

    slope = np.hypot((normal[..., 0] - 0.5) * 2.0, (normal[..., 1] - 0.5) * 2.0)
    info = record("T_Water_Ripple_N", path, stored, 16, tile,
                  notes="crest spacing %.2f m and %.2f m, swell %.1f m; peak slope %.1f deg"
                        % (lam_a, lam_b, tile / WATER_SWELL[1],
                           math.degrees(math.atan(float(slope.max())))))
    info["crest_spacing_m"] = [round(lam_a, 3), round(lam_b, 3)]
    info["swell_m"] = round(tile / WATER_SWELL[1], 2)
    info["wave_height_m"] = WATER_AMP_A_M


# ----------------------------------------------------------------------------------------
# 4. T_Cloud_Mask
# ----------------------------------------------------------------------------------------

def _disc_field(w, ylo, yhi, cx, cy, rx, ry):
    """Soft disc, wrapped in x only (azimuth), rasterised into the row window [ylo, yhi).
    Returns (wrapped x indices, window-local row indices, value) with value 1 at the centre
    falling to 0 at the rim. Windowed because the cluster loop runs hundreds of times and a
    full 2048x1024 allocation per disc is the whole cost of this function."""
    x0 = int(math.floor(cx - rx)) - 2
    x1 = int(math.ceil(cx + rx)) + 2
    y0 = max(ylo, int(math.floor(cy - ry)) - 2)
    y1 = min(yhi, int(math.ceil(cy + ry)) + 2)
    if y1 <= y0 or x1 <= x0:
        return None
    xs = np.arange(x0, x1)
    ys = np.arange(y0, y1)
    dx = (xs[None, :] - cx) / max(rx, 1e-3)
    dy = (ys[:, None] - cy) / max(ry, 1e-3)
    d2 = dx * dx + dy * dy
    val = np.clip(1.0 - d2, 0.0, 1.0).astype(np.float32)
    return (np.mod(xs, w), ys - ylo, val)


def build_cloud_mask():
    """sky.md plan item 2. R = coverage, G = internal shading (1 at the cluster top contour,
    0 at its baseline -- gravity aligned, no sun vector). Cumulus, not noise blobs: FLAT
    BASES (every disc's lower edge is clamped to one cluster baseline) and CAULIFLOWER TOPS
    (small discs riding the upper contour). Clusters are clumped, not strewn, and each gets a
    style parameter so some clumps are dense cauliflower and others stretched shreds -- TRAPS
    D1 says aperiodic spacing is not sufficient, the EXPRESSION has to vary too."""
    w, h = CLOUD_W, CLOUD_H
    rng = rng_for("cloud_mask")
    px_per_deg = w / 360.0

    cover = np.zeros((h, w), np.float32)
    shade_num = np.zeros((h, w), np.float32)
    shade_den = np.zeros((h, w), np.float32)

    clump_u = rng.random(CLOUD_CLUMPS) * w

    def v_to_row(vv):
        # V = 1 at the zenith (row 0), V = 0 at the horizon (last row).
        return (1.0 - vv) * (h - 1)

    placed = []
    for k in range(CLOUD_CLUSTERS):
        scattered = rng.random() < CLOUD_SCATTER_FRACTION
        if scattered:
            vc = rng.uniform(*CLOUD_SCATTER_V)
        else:
            vc = float(np.clip(rng.normal(CLOUD_STREET_V, CLOUD_STREET_SD), 0.005, 0.35))

        if rng.random() < CLOUD_CLUMP_FRACTION:
            cu = clump_u[rng.integers(CLOUD_CLUMPS)] + rng.normal(0.0, w * 0.035)
        else:
            cu = rng.random() * w
        cu = float(np.mod(cu, w))

        # Size falls with proximity to the horizon: "distant clouds are smaller, flatter,
        # bluer" (feature 4 `variation:`). Small cloudlets live in the lowest rows.
        horizon_small = vc < 0.035
        if horizon_small:
            lo, hi = CLOUD_SMALL_WIDTH_DEG
        elif scattered:
            lo, hi = CLOUD_SCATTER_WIDTH_DEG
        else:
            lo, hi = CLOUD_WIDTH_DEG
        deg = float(math.exp(rng.uniform(math.log(lo), math.log(hi))))
        # equirect azimuth stretch, see CLOUD_W comment: 1/cos(elevation), V = sin(elevation)
        stretch = min(1.0 / math.sqrt(max(1.0 - vc * vc, 1e-6)), CLOUD_STRETCH_MAX)
        width_px = deg * px_per_deg * stretch
        # Height is NOT stretched: V = sin(elevation) compresses rows toward the zenith by
        # the same cos(e) that widens the columns, so the aspect is preserved by dividing the
        # already-stretched width by aspect * stretch.
        aspect = rng.uniform(*CLOUD_ASPECT)
        height_px = max(width_px / (aspect * stretch), 2.0)

        style = rng.random()          # 0 = stretched shred, 1 = dense cauliflower
        n_disc = int(rng.integers(CLOUD_DISCS[0], CLOUD_DISCS[1] + 1))
        row_c = v_to_row(vc)
        baseline = row_c + height_px * 0.5          # rows increase downward: base is BELOW

        # Row window: everything this cluster can touch, and nothing else.
        ylo = max(0, int(baseline - 2.6 * height_px) - 4)
        yhi = min(h, int(baseline) + 3)
        if yhi <= ylo:
            continue
        local = np.zeros((yhi - ylo, w), np.float32)

        for d in range(n_disc):
            t = (d + 0.5) / n_disc
            # discs strung along the horizontal axis; shreds spread wider, cauliflower stacks
            spread = width_px * (0.55 if style > 0.5 else 0.75)
            dx = (t - 0.5) * 2.0 * spread + rng.normal(0.0, width_px * 0.06)
            rr = height_px * rng.uniform(0.45, 0.85) * (1.0 - 0.35 * abs(t - 0.5) * 2.0)
            # FLAT BASE: place the disc so its lower edge sits ON the baseline, never below.
            cy = baseline - rr * rng.uniform(0.55, 0.95)
            got = _disc_field(w, ylo, yhi, cu + dx, cy, rr * rng.uniform(1.0, 1.6), rr)
            if got:
                xs, ys, val = got
                np.maximum.at(local, (ys[:, None], xs[None, :]), val)

        # cauliflower top: small discs riding the upper contour
        n_top = int(2 + style * 6)
        for d in range(n_top):
            tx = cu + rng.uniform(-0.9, 0.9) * width_px
            rr = height_px * rng.uniform(0.18, 0.34)
            ty = baseline - height_px * rng.uniform(0.75, 1.15)
            got = _disc_field(w, ylo, yhi, tx, ty, rr, rr)
            if got:
                xs, ys, val = got
                np.maximum.at(local, (ys[:, None], xs[None, :]), val)

        # hard clamp below the baseline: cumulus bases are flat, they do not hang down
        rows = np.arange(ylo, yhi, dtype=np.float32)[:, None]
        local = np.where(rows > baseline, 0.0, local)

        # G: 1 at the cluster top, 0 at its baseline, accumulated as a COVERAGE-WEIGHTED
        # average across overlapping clusters. Winner-take-all was tried first and the
        # preview's G channel came out as speckle: where two clusters overlap, the winner
        # flips from texel to texel and the shading field turns to noise -- which would have
        # rendered as dirt inside every cloud top.
        gval = np.clip((baseline - rows) / max(height_px * 1.15, 1.0), 0.0, 1.0).astype(np.float32)
        shade_num[ylo:yhi] += local * gval
        shade_den[ylo:yhi] += local

        cover[ylo:yhi] = np.maximum(cover[ylo:yhi], local)
        placed.append({"v": round(float(vc), 3), "deg": round(float(deg), 2),
                       "style": round(float(style), 2), "discs": n_disc})

    # domain-warped fBm edges (2-3 octaves), so the contour is not a stack of arcs
    edge = spectral_noise((h, w), 9.0, rng, octaves=3, gain=0.55, wrap_y=False)
    field = cover + CLOUD_EDGE_WARP * edge * np.clip(cover * 3.0, 0.0, 1.0)
    alpha = np.clip((field - CLOUD_THRESHOLD) / 0.22, 0.0, 1.0).astype(np.float32)

    # Asymmetric blur -- see CLOUD_BLUR_* for the px/deg arithmetic. The base-soft half is
    # applied only where the pixel is in the lower part of its cluster (G small), which is
    # the top-crisp/base-soft law the brief calls the thing that makes them read as cumulus.
    crisp = fft_blur(alpha, CLOUD_BLUR_TOP_PX, wrap_y=False)
    soft = fft_blur(alpha, CLOUD_BLUR_BASE_PX, wrap_y=False)
    base_w = np.clip(1.0 - (shade_num / np.maximum(shade_den, 1e-4)) * 1.6, 0.0, 1.0)
    alpha = np.clip(crisp * (1.0 - base_w) + soft * base_w, 0.0, 1.0)

    shade = shade_num / np.maximum(shade_den, 1e-4)
    shade = fft_blur(np.clip(shade, 0.0, 1.0), 2.0, wrap_y=False)

    rgb = np.stack([alpha, np.clip(shade, 0.0, 1.0), np.zeros_like(alpha)], axis=-1)
    path = os.path.join(OUT_DIR, "T_Cloud_Mask.png")
    stored = write_png8(path, rgb)

    info = record("T_Cloud_Mask", path, stored, 8, None, wrap_y=False,
                  notes="R = coverage, G = top-to-base shading, B unused; equirect "
                        "U=azimuth/2pi, V=elevation with V=1 at row 0")
    # The brief's own gate: coverage per row must run <10% overhead and 40-60% at the street.
    rowcov = (stored[..., 0] > 0.5).mean(axis=1)
    v_axis = 1.0 - np.arange(h) / (h - 1.0)
    band = (v_axis >= 0.04) & (v_axis <= 0.14)
    high = v_axis >= 0.40
    info["coverage_street_peak"] = float(rowcov[band].max())
    info["coverage_street_mean"] = float(rowcov[band].mean())
    info["coverage_above_v040"] = float(rowcov[high].mean())
    info["max_cloud_value"] = float(stored[..., 0].max())
    info["clusters"] = len(placed)
    res["cloud_clusters"] = placed[:12]      # a sample, not the whole list


# ----------------------------------------------------------------------------------------
# 5. T_Sand_Grain_D
# ----------------------------------------------------------------------------------------

def build_sand_grain():
    """beach-rocks.md feature 1 + plan item 3: base #EFE1CC, ~12% darker flecks (#C9B896 ..
    #8F8266) as small hard stamps, 2% near-white shell pops #FBF3E4, a second octave of
    30-60 cm soft value blotches at +-5%, and faint ripple lines. This one is an ALBEDO, so
    it stores sRGB bytes and is imported with srgb=True (see the module docstring)."""
    r = SAND_RES
    tile = SAND_TILE_M
    ppm = r / tile
    rng = rng_for("sand_grain")

    base = hex_srgb(SAND_BASE_HEX).astype(np.float32)
    fleck_a = hex_srgb(SAND_FLECK_HEX[0]).astype(np.float32)
    fleck_b = hex_srgb(SAND_FLECK_HEX[1]).astype(np.float32)
    shell = hex_srgb(SAND_SHELL_HEX).astype(np.float32)
    for lbl, hx in (("sand base", SAND_BASE_HEX), ("sand fleck light", SAND_FLECK_HEX[0]),
                    ("sand fleck dark", SAND_FLECK_HEX[1]), ("shell pop", SAND_SHELL_HEX)):
        report_linear(lbl, hx)

    img = np.broadcast_to(base, (r, r, 3)).astype(np.float32).copy()

    # --- flecks at three grain sizes (0.8 / 1.6 / 3.1 cm) so the speckle is not one
    # frequency; coverage is set by quantile per scale, so the 12.5% total is exact, and each
    # fleck picks its own darkness between the two sampled swatches #C9B896 and #8F8266.
    fleck_mask_total = np.zeros((r, r), bool)
    for cells, cov in zip(SAND_FLECK_CELLS, SAND_FLECK_COVERAGE):
        f1, _, cid = worley_periodic(r, cells, cells, rng, tile)
        cell_radius_m = tile / cells * 0.5
        ragged = spectral_noise((r, r), 2.5, rng, octaves=1)
        field = f1 - SAND_FLECK_RAGGED * cell_radius_m * ragged
        m = field < float(np.quantile(field, cov))
        mix = rng.random(cells * cells).astype(np.float32)[cid][m][:, None]
        img[m] = fleck_a[None, :] * (1.0 - mix) + fleck_b[None, :] * mix
        fleck_mask_total |= m

    # --- shell pops: 2% near-white #FBF3E4 at the finest grain scale, so they read as points
    f1, _, _ = worley_periodic(r, SAND_SHELL_CELLS, SAND_SHELL_CELLS, rng, tile)
    ragged = spectral_noise((r, r), 2.5, rng, octaves=1)
    field = f1 - SAND_FLECK_RAGGED * (tile / SAND_SHELL_CELLS * 0.5) * ragged
    shell_mask = field < float(np.quantile(field, SAND_SHELL_COVERAGE))
    img[shell_mask] = shell

    # --- metre-scale value undulation: "soft 30-60 cm blotches, not lines", +-5%
    blot = spectral_noise((r, r), SAND_BLOTCH_FEATURE_M * ppm, rng, octaves=2, gain=0.5)
    blot = np.clip(blot / 2.5, -1.0, 1.0)

    # --- faint ripple lines. Same warped-phase construction as the water bands, integer wave
    # number over the tile so it tiles, warp so it is not corduroy.
    u = ((np.arange(r, dtype=np.float32) + 0.5) / r)[None, :]
    v = ((np.arange(r, dtype=np.float32) + 0.5) / r)[:, None]
    warp = spectral_noise((r, r), 1.2 * ppm, rng, octaves=2, gain=0.5)
    rip = np.sin(2.0 * np.pi * (SAND_RIPPLE_WAVES * v + 1.0 * u) + 1.4 * warp).astype(np.float32)

    value = (1.0 + SAND_BLOTCH_AMPLITUDE * blot + SAND_RIPPLE_AMPLITUDE * rip)[..., None]
    img = np.clip(img * value, 0.0, 255.0)

    path = os.path.join(OUT_DIR, "T_Sand_Grain_D.png")
    stored = write_png8(path, img / 255.0)

    info = record("T_Sand_Grain_D", path, stored, 8, tile,
                  notes="sRGB albedo (import srgb=True); base #%s, flecks %.1f%% of area, "
                        "shells %.1f%%" % (SAND_BASE_HEX, 100.0 * fleck_mask_total.mean(),
                                           100.0 * shell_mask.mean()))
    info["fleck_fraction"] = float(fleck_mask_total.mean())
    info["shell_fraction"] = float(shell_mask.mean())
    info["mean_srgb"] = [round(float(stored[..., c].mean() * 255.0), 1) for c in range(3)]
    info["mean_linear"] = [round(float(srgb_to_linear(stored[..., c]).mean()), 4)
                           for c in range(3)]


# ----------------------------------------------------------------------------------------
# main
# ----------------------------------------------------------------------------------------

def summary_table():
    hdr = ("%-24s %-11s %-5s %-9s %-7s %-7s %-8s %-10s %-9s"
           % ("name", "size", "bits", "chan", "mean", "sd", "tile_m", "seam_max", "seam_ratio"))
    lines = [hdr, "-" * len(hdr)]
    for name, t in res["textures"].items():
        tile = "-" if t["tile_m"] is None else "%.1f" % t["tile_m"]
        ratio = ("%.2f" % t["seam_x_ratio"]) if t["seam_y_ratio"] is None else (
            "%.2f/%.2f" % (t["seam_x_ratio"], t["seam_y_ratio"]))
        smax = t["seam_x_max"] if t["seam_y_max"] is None else max(t["seam_x_max"],
                                                                  t["seam_y_max"])
        lines.append("%-24s %-11s %-5d %-9d %-7.4f %-7.4f %-8s %-10.5f %-9s"
                     % (name, "%dx%d" % (t["width"], t["height"]), t["bit_depth"],
                        t["channels"], t["mean"], t["sd"], tile, smax, ratio))
    return "\n".join(lines)


def main():
    if not os.path.isdir(OUT_DIR):
        os.makedirs(OUT_DIR)
    step("begin", out_dir=OUT_DIR, seed=MASTER_SEED,
         numpy=np.__version__, pillow=Image.__version__ if hasattr(Image, "__version__") else "?")

    build_limestone_karst()
    build_water_ripple_normal()
    build_cloud_mask()
    build_sand_grain()

    # Seam gate. A toroidal field's wrap seam is indistinguishable from any interior pixel
    # pair, so the ratio should sit near 1. Anything above 2.5 means a field escaped the
    # torus and the texture will show a line in the render.
    worst = 0.0
    worst_name = None
    for name, t in res["textures"].items():
        for key in ("seam_x_ratio", "seam_y_ratio"):
            rv = t.get(key)
            if rv is not None and rv > worst:
                worst, worst_name = rv, "%s.%s" % (name, key)
    res["gate_seamless"] = worst < 2.5
    res["worst_seam_ratio"] = worst
    res["worst_seam_where"] = worst_name
    res["max_wrap_discontinuity"] = max(
        [max([v for v in (t["seam_x_max"], t["seam_y_max"]) if v is not None])
         for t in res["textures"].values()])

    manifest = {"seed": MASTER_SEED,
                "karst_encode_scale": KARST_ENCODE_SCALE,
                "green_channel": "directx_down" if GREEN_DOWN_DIRECTX else "opengl_up",
                "textures": res["textures"]}
    with open(MANIFEST_PATH, "w") as fh:
        json.dump(manifest, fh, indent=2)
    res["manifest"] = MANIFEST_PATH

    print()
    print(summary_table())
    print()
    print("max wrap discontinuity (0..1 units): %.6f   worst seam ratio: %.3f (%s)"
          % (res["max_wrap_discontinuity"], worst, worst_name))
    print("manifest: " + MANIFEST_PATH)


if __name__ == "__main__":
    try:
        main()
        res["ok"] = not res["errors"]
    except Exception:
        import traceback
        res["ok"] = False
        res["errors"].append(traceback.format_exc())
        print(res["errors"][-1], file=sys.stderr)
    with open(RESULT_PATH, "w") as fh:
        json.dump(res, fh, indent=2, default=float)
    print("[tex] wrote " + RESULT_PATH)
    sys.exit(0 if res.get("ok") else 1)
