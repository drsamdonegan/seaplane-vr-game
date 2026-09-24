#!/usr/bin/env python3
"""
Measure the renders instead of describing them.

Every numeric criterion in the first build passed while the wall was plainly wrong, because
they all measured the LANDFORM. These measure the IMAGE: brightness, contrast, colour, and
-- most importantly -- whether a surface is banded at a single spatial frequency, which is
the tell that something was generated and the one thing the eye catches instantly.

Usage:
    python tools/shot_stats.py
    python tools/shot_stats.py --shot ref02-amphitheatre-from-water
    python tools/shot_stats.py --region ref04-aerial-into-cove 0.40 0.45 0.60 0.62

No third-party imports beyond Pillow and numpy, both of which ship with a normal Python.
"""

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import sys

try:
    import numpy as np
    from PIL import Image
except ImportError as e:  # pragma: no cover
    sys.stderr.write(
        "shot_stats needs Pillow and numpy:\n    python -m pip install pillow numpy\n"
        f"(import failed: {e})\n")
    sys.exit(4)

SCRIPT_PATH = os.path.abspath(__file__)
ROOT = os.path.dirname(os.path.dirname(SCRIPT_PATH))
DEFAULT_SHOTS = os.path.join(ROOT, "Artifacts", "Screenshots")
# Set by --dir. The gates are plain image maths and do not care which engine drew the frame,
# so the same thresholds can grade the Unreal renders -- but the folder had to stop being
# hardcoded before they could reach them.
SHOTS = DEFAULT_SHOTS

REQUIRED_CAPTURE_INPUTS = {
    "bundle_manifest",
    "capture_script",
    "editor_exe",
    "engine_build_version",
    "engine_ini",
    "environment",
    "game_tunables",
    "island_map",
    "make_shot_specs",
    "material_build_foliage",
    "material_build_rock",
    "material_build_water",
    "project",
    "runtime_module",
    "shot_stats",
    "shots",
    "water_mpc_builder",
}


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def _same_path(left, right):
    return os.path.normcase(os.path.realpath(os.path.abspath(left))) == os.path.normcase(
        os.path.realpath(os.path.abspath(right)))


def _utc_timestamp(value, field):
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field} is missing")
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} is not an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None:
        raise ValueError(f"{field} has no UTC offset")
    return parsed.astimezone(dt.timezone.utc).timestamp()


def validate_capture_manifest(shots_dir):
    """Fail closed unless every capture and bound content input is still current."""
    manifest_path = os.path.join(shots_dir, "_manifest.json")
    if not os.path.isfile(manifest_path):
        raise ValueError(f"missing {manifest_path}")
    try:
        with open(manifest_path, encoding="utf-8-sig") as handle:
            manifest = json.load(handle)
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read {manifest_path}: {exc}") from exc

    if not isinstance(manifest, dict) or manifest.get("schema_version") != 2:
        raise ValueError("_manifest.json must be schema_version 2")
    if manifest.get("status") != "PASS":
        raise ValueError("_manifest.json status is not PASS")
    completed = _utc_timestamp(manifest.get("completed_at"), "completed_at")

    identity = manifest.get("content_identity")
    if not isinstance(identity, dict) or not isinstance(identity.get("bundle_id"), str):
        raise ValueError("content_identity.bundle_id is missing")
    rows = identity.get("inputs")
    if not isinstance(rows, list) or not rows:
        raise ValueError("content_identity.inputs is empty")

    bindings = {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("content_identity.inputs contains a non-object")
        label, path, expected = row.get("label"), row.get("path"), row.get("sha256")
        if not all(isinstance(value, str) and value for value in (label, path, expected)):
            raise ValueError("a content input is missing label/path/sha256")
        if label in bindings:
            raise ValueError(f"duplicate content input label: {label}")
        if not os.path.isfile(path):
            raise ValueError(f"bound input is missing: {label}: {path}")
        actual = _sha256(path)
        if actual != expected.upper():
            raise ValueError(f"bound input hash is stale: {label}: {path}")
        if os.path.getmtime(path) > completed:
            raise ValueError(f"bound input postdates the capture: {label}: {path}")
        bindings[label] = (path, actual)

    missing = sorted(REQUIRED_CAPTURE_INPUTS - set(bindings))
    if missing:
        raise ValueError("required content inputs are absent: " + ", ".join(missing))

    game_root = os.path.abspath(os.path.join(shots_dir, os.pardir, os.pardir))
    expected_core = {
        "bundle_manifest": os.path.join(
            game_root, "artifacts", "island", identity["bundle_id"], "manifest.json"),
        "capture_script": os.path.join(game_root, "scripts", "game", "capture_shots.ps1"),
        "engine_ini": os.path.join(game_root, "unreal", "SeaplaneVR", "Config", "DefaultEngine.ini"),
        "environment": os.path.join(game_root, "scripts", "game", "env.json"),
        "game_tunables": os.path.join(game_root, "scripts", "game", "game_tunables.json"),
        "island_map": os.path.join(
            game_root, "unreal", "SeaplaneVR", "Content", "SeaplaneVR", "Maps", "L_Island.umap"),
        "make_shot_specs": os.path.join(game_root, "scripts", "game", "make_shot_specs.py"),
        "material_build_foliage": os.path.join(game_root, "tools", "unreal_art", "build_foliage.py"),
        "material_build_rock": os.path.join(game_root, "tools", "unreal_art", "build_rock.py"),
        "material_build_water": os.path.join(game_root, "tools", "unreal_art", "build_water2.py"),
        "project": os.path.join(game_root, "unreal", "SeaplaneVR", "SeaplaneVR.uproject"),
        "runtime_module": os.path.join(
            game_root, "unreal", "SeaplaneVR", "Binaries", "Win64", "UnrealEditor-SeaplaneVR.dll"),
        "shot_stats": SCRIPT_PATH,
        "shots": os.path.join(game_root, "scripts", "game", "shots.json"),
        "water_mpc_builder": os.path.join(game_root, "scripts", "game", "make_water_mpc.py"),
    }
    for label, expected_path in expected_core.items():
        if not _same_path(bindings[label][0], expected_path):
            raise ValueError(f"bound input points outside the current checkout: {label}")
    try:
        with open(expected_core["environment"], encoding="utf-8-sig") as handle:
            environment = json.load(handle)
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read current env.json: {exc}") from exc
    if not _same_path(environment.get("proj", ""), expected_core["project"]):
        raise ValueError("env.json project is not the current checkout")
    engine_root = environment.get("ue")
    if not isinstance(engine_root, str) or not os.path.isdir(engine_root):
        raise ValueError("env.json Unreal Engine root is missing")
    engine_bindings = {
        "editor_exe": os.path.join(engine_root, "Binaries", "Win64", "UnrealEditor.exe"),
        "engine_build_version": os.path.join(engine_root, "Build", "Build.version"),
    }
    for label, expected_path in engine_bindings.items():
        if not _same_path(bindings[label][0], expected_path):
            raise ValueError(f"engine binding disagrees with current env.json: {label}")
    if not any(label.startswith("content/") for label in bindings):
        raise ValueError("the Unreal Content asset inventory is absent")
    for prefix in ("shot_spec_", "shot_sequence_", "shot_reference_"):
        if len([label for label in bindings if label.startswith(prefix)]) != 3:
            raise ValueError(f"expected exactly three {prefix} bindings")

    content_root = identity.get("content_root")
    expected_content_root = os.path.join(game_root, "unreal", "SeaplaneVR", "Content")
    if (not isinstance(content_root, str) or not os.path.isdir(content_root)
            or not _same_path(content_root, expected_content_root)):
        raise ValueError("content_identity.content_root is missing")
    bound_assets = {}
    for label, (path, _actual) in bindings.items():
        if not label.startswith("content/"):
            continue
        relative = label[len("content/"):]
        expected_path = os.path.join(content_root, *relative.split("/"))
        if os.path.normcase(os.path.abspath(path)) != os.path.normcase(os.path.abspath(expected_path)):
            raise ValueError(f"content binding path disagrees with its label: {label}")
        bound_assets[relative] = path
    current_assets = {
        os.path.relpath(os.path.join(parent, filename), content_root).replace(os.sep, "/")
        for parent, _dirs, files in os.walk(content_root)
        for filename in files
    }
    if set(bound_assets) != current_assets:
        added = sorted(current_assets - set(bound_assets))
        removed = sorted(set(bound_assets) - current_assets)
        raise ValueError(f"Unreal Content inventory is stale: added={added[:3]} removed={removed[:3]}")
    if identity.get("content_file_count") != len(current_assets):
        raise ValueError("content_identity.content_file_count is stale")

    config_root = identity.get("config_root")
    expected_config_root = os.path.join(game_root, "unreal", "SeaplaneVR", "Config")
    if (not isinstance(config_root, str) or not os.path.isdir(config_root)
            or not _same_path(config_root, expected_config_root)):
        raise ValueError("content_identity.config_root is missing")
    bound_config = {}
    for label, (path, _actual) in bindings.items():
        if not label.startswith("config/"):
            continue
        relative = label[len("config/"):]
        expected_path = os.path.join(config_root, *relative.split("/"))
        if os.path.normcase(os.path.abspath(path)) != os.path.normcase(os.path.abspath(expected_path)):
            raise ValueError(f"config binding path disagrees with its label: {label}")
        bound_config[relative] = path
    current_config = {
        os.path.relpath(os.path.join(parent, filename), config_root).replace(os.sep, "/")
        for parent, _dirs, files in os.walk(config_root)
        for filename in files
        if Path(filename).suffix.lower() == ".ini"
    }
    if set(bound_config) != current_config:
        added = sorted(current_config - set(bound_config))
        removed = sorted(set(bound_config) - current_config)
        raise ValueError(f"Unreal Config inventory is stale: added={added[:3]} removed={removed[:3]}")
    if identity.get("config_file_count") != len(current_config):
        raise ValueError("content_identity.config_file_count is stale")

    try:
        with open(bindings["bundle_manifest"][0], encoding="utf-8-sig") as handle:
            bundle = json.load(handle)
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read bound bundle manifest: {exc}") from exc
    if bundle.get("build_id") != identity["bundle_id"]:
        raise ValueError("bound bundle build_id does not match content_identity.bundle_id")

    fingerprint_lines = [f"bundle_id={identity['bundle_id']}"]
    fingerprint_lines.extend(
        f"{label}={bindings[label][1]}" for label in sorted(bindings))
    fingerprint = hashlib.sha256("\n".join(fingerprint_lines).encode("utf-8")).hexdigest().upper()
    if fingerprint != str(identity.get("sha256", "")).upper():
        raise ValueError("content_identity.sha256 does not match its bound inputs")

    shot_rows = manifest.get("shots")
    if not isinstance(shot_rows, dict) or len(shot_rows) != 3:
        raise ValueError("manifest must bind exactly three shots")
    try:
        with open(bindings["shots"][0], encoding="utf-8-sig") as handle:
            shot_source = json.load(handle)
        canonical_shots = set(shot_source["shots"])
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        raise ValueError(f"cannot read canonical shot keys: {exc}") from exc
    if set(shot_rows) != canonical_shots:
        raise ValueError(
            "manifest shot keys disagree with shots.json: "
            f"actual={sorted(shot_rows)} expected={sorted(canonical_shots)}")
    sequence_names = {
        str(row.get("sequence", "")) for row in shot_rows.values() if isinstance(row, dict)
    }
    if {label for label in bindings if label.startswith("shot_spec_")} != {
            "shot_spec_" + name for name in sequence_names}:
        raise ValueError("shot spec bindings disagree with manifest sequences")
    if {label for label in bindings if label.startswith("shot_sequence_")} != {
            "shot_sequence_" + name for name in sequence_names}:
        raise ValueError("shot sequence bindings disagree with manifest sequences")
    if {label for label in bindings if label.startswith("shot_reference_")} != {
            "shot_reference_" + name for name in canonical_shots}:
        raise ValueError("shot reference bindings disagree with shots.json")
    for name, row in shot_rows.items():
        sequence = str(row.get("sequence", ""))
        spec_label = "shot_spec_" + sequence
        sequence_label = "shot_sequence_" + sequence
        reference_label = "shot_reference_" + name
        expected_spec = os.path.join(game_root, "scripts", "game", "specs", sequence + ".json")
        expected_sequence = os.path.join(
            expected_content_root, "SeaplaneVR", "Cinematics", sequence + ".uasset")
        reference_file = shot_source["shots"][name].get("ref_file")
        if not isinstance(reference_file, str) or not reference_file:
            raise ValueError(f"shots.json reference file is missing: {name}")
        expected_reference = os.path.join(ROOT, "docs", "reference", "ideal", reference_file)
        for label, expected_path in (
                (spec_label, expected_spec), (sequence_label, expected_sequence),
                (reference_label, expected_reference)):
            if not _same_path(bindings[label][0], expected_path):
                raise ValueError(f"shot binding points outside the current checkout: {label}")
    actual_pngs = {name for name in os.listdir(shots_dir) if name.lower().endswith(".png")}
    expected_pngs = {name + ".png" for name in shot_rows}
    if actual_pngs != expected_pngs:
        raise ValueError(
            "graded PNG inventory is stale: "
            f"added={sorted(actual_pngs - expected_pngs)} removed={sorted(expected_pngs - actual_pngs)}")
    for name, row in sorted(shot_rows.items()):
        expected = row.get("png_sha256") if isinstance(row, dict) else None
        path = os.path.join(shots_dir, name + ".png")
        if not isinstance(expected, str) or not expected:
            raise ValueError(f"shot has no png_sha256: {name}")
        if not os.path.isfile(path):
            raise ValueError(f"bound shot is missing: {path}")
        if _sha256(path) != expected.upper():
            raise ValueError(f"bound shot hash is stale: {path}")
        if os.path.getmtime(path) > completed:
            raise ValueError(f"bound shot postdates the capture: {path}")
        sequence_label = "shot_sequence_" + str(row.get("sequence", ""))
        reference_label = "shot_reference_" + name
        if sequence_label not in bindings:
            raise ValueError(f"shot sequence binding is absent: {name}")
        if reference_label not in bindings:
            raise ValueError(f"shot reference binding is absent: {name}")
        if str(row.get("sequence_sha256", "")).upper() != bindings[sequence_label][1]:
            raise ValueError(f"shot sequence hash disagrees with its binding: {name}")
        if str(row.get("reference_sha256", "")).upper() != bindings[reference_label][1]:
            raise ValueError(f"shot reference hash disagrees with its binding: {name}")
    return manifest

# Regions of interest, in fractional (x0, y0, x1, y1) of each frame. These are where the
# gates are measured; they are deliberately narrow so a gate cannot be passed by averaging
# the sky into the rock.
REGIONS = {
    "ref02-amphitheatre-from-water": {
        "wall_lit":   (0.62, 0.30, 0.95, 0.70),
        "wall_shade": (0.05, 0.35, 0.35, 0.75),
        "overhang":   (0.30, 0.02, 0.75, 0.14),
    },
    "ref05-beach-lookup": {
        "wall_lit":   (0.02, 0.05, 0.28, 0.40),
        "wall_shade": (0.60, 0.62, 0.95, 0.92),
    },
    "ref04-aerial-into-cove": {
        "pool_centre": (0.44, 0.42, 0.56, 0.58),
        "pool_shelf":  (0.55, 0.60, 0.63, 0.68),
        "canopy":      (0.04, 0.05, 0.24, 0.30),
    },
    "diag01-wall-elevation": {
        "wall": (0.20, 0.20, 0.80, 0.80),
    },

    # --- Unreal framings. Re-derived for these cameras, not inherited: fixed pixel regions
    # calibrated against one composition measure nothing after the composition changes.
    "ue01-cove-from-water": {
        # MOVED 2026-09-01. These two boxes were laid out for the OLD cove framing and were
        # never updated when the camera dropped to 3 m and re-aimed at the beach band
        # (breadth-first-state, 2026-08-31). Measured against the current render they had
        # drifted badly across the waterline: wall_lit was 31.5% WATER and wall_shade 45.8%,
        # so "wall brightness", "lit:shade ratio" and "not banded" were all grading a
        # wall-plus-water mix. The water inflated wall_lit to luma 118.7 when the wall itself
        # is 53-74, and the hard horizontal wall/water boundary inside the box is what pinned
        # the banding peak at 58.6 px through EVERY content change tried against it -- three
        # sun positions, 13 m beds and 2.9 m beds, two ring spacings, and a second karst scale.
        # An invariant that survives all of that is in the instrument, not the subject.
        #
        # The waterline sits at y = 574 (0.531 of frame) and rows 60-470 are 100% rock, so both
        # boxes now live entirely above it: wall_lit on the brightest part of the wall (centre,
        # luma ~74) and wall_shade on the darker left flank (luma ~54).
        "wall_lit":   (0.50, 0.08, 0.70, 0.40),
        "wall_shade": (0.03, 0.10, 0.18, 0.42),
        "overhang":   (0.32, 0.02, 0.72, 0.13),
        "pool_shelf": (0.30, 0.78, 0.52, 0.90),
    },
    # ue03 boxes, added 2026-09-01 with the shot itself -- their ABSENCE silently disabled
    # five gates on the new framing (both wall-pair bands, the pair ratio, and both banding
    # gates produced no result at all rather than a failure). Boxes measured on the render and
    # named for what they land on. Fractions, so resolution-independent.
    "ue03-aerial-into-cove": {
        "wall_lit":   (0.34, 0.12, 0.60, 0.29),   # sunlit north rim bench (tan limestone terrace)
        "wall_shade": (0.66, 0.10, 0.76, 0.52),   # outward cliff under the tree line
        "pool_centre": (0.40, 0.46, 0.56, 0.66),
        "canopy":     (0.78, 0.10, 0.95, 0.34),
        "sea_open":   (0.00, 0.10, 0.10, 0.30),
    },
    "ue02-island-from-sea": {
        "canopy":     (0.36, 0.34, 0.62, 0.52),
        "sea_open":   (0.03, 0.72, 0.22, 0.94),
        "cliff_lit":  (0.55, 0.50, 0.76, 0.66),
        "sky":        (0.30, 0.03, 0.70, 0.14),
    },
}

# Where to look for single-frequency banding. A wall is the thing that goes corduroy.
BANDING_TARGETS = {
    "ue01-cove-from-water": ("wall_shade", "wall_lit"),
    "ref02-amphitheatre-from-water": ("wall_shade", "wall_lit"),
    # A near-top-down aerial of a terraced karst rim is the most band-prone framing in the
    # project and had no banding gate at all until now.
    "ue03-aerial-into-cove": ("wall_lit", "wall_shade"),
    "ref05-beach-lookup": ("wall_lit", "wall_shade"),
    "diag01-wall-elevation": ("wall",),
}


def luma(rgb):
    """Rec.709 luma on 0..255."""
    return 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]


def crop(img, box):
    h, w = img.shape[:2]
    x0, y0, x1, y1 = box
    return img[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]


def banding_score(patch):
    """
    How concentrated the vertical luma variation is at ONE spatial frequency.

    Take the mean luma of each image row, detrend it, and look at the power spectrum. A real
    rock face spreads its energy across many frequencies. A grating -- corduroy -- puts most
    of it in one bin. Returns (peak share of power, period in pixels at the peak).

    This is the gate that would have caught the first wall, which had a bed-thickness CV of
    0.643 and still read as ribbed, because the CV measured the spacing while the eye was
    reading the uniform WEIGHT of every band.
    """
    if patch.size == 0 or patch.shape[0] < 32:
        return float("nan"), float("nan")
    rows = luma(patch).mean(axis=1)
    n = len(rows)

    # Remove a quadratic trend first. A wall gets steadily darker toward the bottom of frame,
    # and that ramp carries far more power than any banding does. The first version of this
    # gate subtracted only the mean and reported a "peak" that was always the lowest bin it
    # considered -- it was measuring the lighting gradient and calling it corduroy, which is
    # precisely the failure mode this whole file exists to catch.
    x = np.linspace(-1.0, 1.0, n)
    rows = rows - np.polyval(np.polyfit(x, rows, 2), x)

    win = np.hanning(n)
    spec = np.abs(np.fft.rfft(rows * win)) ** 2
    spec[0] = 0.0

    # Only look where corduroy actually lives: bands between 6 and 60 pixels apart. Anything
    # longer is composition or lighting; anything shorter is pixel noise.
    k_lo = max(2, int(np.ceil(n / 60.0)))
    k_hi = max(k_lo + 1, int(np.floor(n / 6.0)))
    k_hi = min(k_hi, len(spec) - 1)
    if k_hi <= k_lo:
        return 0.0, float("nan")

    band = spec[k_lo:k_hi + 1]
    total = band.sum()
    if total <= 0:
        return 0.0, float("nan")
    # A grating is a spectral LINE: its bin rises above both neighbours. A tonal step or
    # composition ramp has a monotonically decaying spectrum, so its in-band maximum always
    # sits on the lowest allowed bin without being a local maximum -- the residual form of
    # the failure the quadratic detrend was added for. AUDITED 2026-09-01 (see DECISIONS):
    # the "peak" this function reported slid to wherever the period cap was (caps 45/60/80/
    # 100 reported 43/58/69/87 px on the same wall patch), detrend orders 1-4 changed the
    # share by < 0.01 (a step is not a polynomial), and a synthetic 23-luma two-zone step
    # reproduced the exact 57.5 px reading. The left neighbour is taken from the FULL
    # spectrum so the lowest allowed bin can still win when a real line lives there -- a
    # pure 55 px grating still fails at 0.636 -- but a decaying skirt cannot.
    best_share, best_k = 0.0, None
    for k in range(k_lo, k_hi + 1):
        right = spec[k + 1] if k + 1 < len(spec) else 0.0
        if spec[k] > spec[k - 1] and spec[k] >= right:
            share = spec[k] / total
            if share > best_share:
                best_share, best_k = share, k
    if best_k is None:
        return 0.0, float("nan")
    return float(best_share), float(n / best_k)


def magenta_fraction(img):
    """Broken materials render magenta. Any at all is a failure, not an art choice."""
    r, g, b = img[..., 0].astype(int), img[..., 1].astype(int), img[..., 2].astype(int)
    near = (r > 200) & (b > 200) & (g < 90)
    return float(near.mean())


def describe(patch):
    if patch.size == 0:
        return None
    l = luma(patch)
    return {
        "luma_mean": round(float(l.mean()), 1),
        "luma_p05": round(float(np.percentile(l, 5)), 1),
        "luma_p95": round(float(np.percentile(l, 95)), 1),
        "rgb_mean": [round(float(patch[..., i].mean()), 1) for i in range(3)],
        "saturation": round(float(
            (patch.max(axis=2).astype(float) - patch.min(axis=2)).mean()), 1),
    }


def _hsv(img):
    """H in degrees 0-360, S and V in 0..1, from an 8-bit RGB array."""
    a = img.astype(float) / 255.0
    mx = a.max(axis=2); mn = a.min(axis=2); d = mx - mn
    h = np.zeros_like(mx)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    nz = d > 1e-6
    idx = nz & (mx == r); h[idx] = (60 * ((g - b)[idx] / d[idx])) % 360
    idx = nz & (mx == g); h[idx] = 60 * ((b - r)[idx] / d[idx]) + 120
    idx = nz & (mx == b); h[idx] = 60 * ((r - g)[idx] / d[idx]) + 240
    sat = np.zeros_like(mx); sat[mx > 1e-6] = d[mx > 1e-6] / mx[mx > 1e-6]
    return h, sat, mx


def look_bible_stats(img):
    """
    The Look Bible's ten rules, as numbers (docs/look/LOOK-BIBLE.md).

    Each rule was distilled from pixels sampled out of the reference frames, and each was
    written to be checkable on a rendered PNG rather than argued about. These are the
    measurements; the gates below turn them into pass/fail.

    Why these and not the older stats: the previous gates measured whether the frame was
    plausible IN ITSELF (not black, not blown, not banded). These measure whether it obeys
    the reference's ART DIRECTION -- the warm/cool law of shade, the green in the water
    ladder, the small-area clip privilege. A render can pass every old gate and still look
    nothing like the target, which is exactly what happened for weeks.
    """
    h, sat, val = _hsv(img)
    r = img[..., 0].astype(int); g = img[..., 1].astype(int); b = img[..., 2].astype(int)
    lum = luma(img)
    out = {}

    # Rule 4 -- clipping is a privilege of small areas (1-9% of frame).
    out["v90_share"] = round(float((val > 0.90).mean()), 5)

    # Rule 5 -- the water ladder must bow through GREEN. The single loudest measured
    # failure in the cove: not one pixel where green beats blue.
    watery = (b > r + 12) & (b > 16) & (lum < 200)
    green_water = watery & (g > b)
    out["green_over_blue_share"] = round(float(green_water.mean()), 5)

    # Rule 3 -- shade is never desaturated grey. Sample the darker half of ROCK-like pixels
    # (warm-ish, not water) and report their median saturation; the reference never lets
    # shaded rock fall below S 0.08.
    rocky = (~watery) & (lum > 8) & (lum < 150) & (r >= b - 6)
    out["shade_rock_sat_median"] = round(float(np.median(sat[rocky])), 4) if rocky.sum() > 500 else None
    out["shade_rock_hue_median"] = round(float(np.median(h[rocky])), 1) if rocky.sum() > 500 else None

    # Rule 1 -- sunlit surfaces sit in a warm band: lit rock keeps R-G >= 10.
    lit_rock = rocky & (lum > 90)
    out["lit_rock_r_minus_g"] = round(float(np.median((r - g)[lit_rock])), 1) if lit_rock.sum() > 300 else None

    # Rule 9 -- two scales minimum. Local texture energy: median abs deviation of luma in
    # 16 px blocks, which collapses toward zero on a flat procedural surface.
    hh, ww = lum.shape
    # BLOCK SIZE SCALES WITH THE IMAGE. This is a fixed-PIXEL measure compared across images
    # of different sizes -- the references are 1672x941, the renders 1920x1080 -- so a fixed
    # 16 px block covers 13% less of the SCENE in a render than in a reference and biases every
    # comparison downward. Anchored so the references keep measuring at exactly 16.
    bs = max(8, int(round(16.0 * hh / 941.0)))
    out["block_px"] = bs
    blocks = lum[:hh // bs * bs, :ww // bs * bs].reshape(hh // bs, bs, ww // bs, bs)
    out["texture_energy"] = round(float(np.median(blocks.std(axis=(1, 3)))), 3)

    # Rule 9, split by region (blocker-plan F7). The frame median mixes sky, water and rock,
    # so it can hide a flat sea behind a textured cliff and vice versa -- measured: the cove's
    # sunlit wall patches carry te 7.7-9.7 while the frame median reads 4.4, because 40% of
    # the frame is calmer water. Same coarse block classifier as tools/texture_energy.py,
    # applied identically to renders and references so the comparison stays fair.
    bs_te = blocks.std(axis=(1, 3))
    bs_mean = blocks.mean(axis=(1, 3))
    rb = r[:hh // bs * bs, :ww // bs * bs].reshape(hh // bs, bs, ww // bs, bs).mean(axis=(1, 3))
    gb = g[:hh // bs * bs, :ww // bs * bs].reshape(hh // bs, bs, ww // bs, bs).mean(axis=(1, 3))
    bb = b[:hh // bs * bs, :ww // bs * bs].reshape(hh // bs, bs, ww // bs, bs).mean(axis=(1, 3))
    blk_sky = (bb > rb + 20) & (bs_mean > 140)
    blk_water = (bb > rb + 10) & (bs_mean <= 140)
    blk_veg = (gb > rb + 6) & (gb > bb + 6)
    blk_rock = (~blk_sky) & (~blk_water) & (~blk_veg)
    out["water_te"] = (round(float(np.median(bs_te[blk_water])), 2)
                       if blk_water.sum() > 40 else None)
    out["rock_te"] = (round(float(np.median(bs_te[blk_rock])), 2)
                      if blk_rock.sum() > 40 else None)

    # Rule 1b -- the bright tail of the rock. Same rocky mask as rule 3, but without the
    # lum < 150 ceiling, since the whole point is to see whether anything is genuinely sunlit.
    # Channel crop (docs/look/channel.md): the reach as it leaves the cove, in the ue03
    # station's frame fractions. Measured for every shot -- only ue03 gates on it.
    _cy0, _cy1 = int(0.12 * lum.shape[0]), int(0.55 * lum.shape[0])
    _cx0, _cx1 = 0, int(0.30 * lum.shape[1])
    _cw = watery[_cy0:_cy1, _cx0:_cx1]
    if _cw.sum() > 500:
        _cg = g[_cy0:_cy1, _cx0:_cx1][_cw]
        _cb = b[_cy0:_cy1, _cx0:_cx1][_cw]
        out["channel_green_share"] = round(float((_cg >= _cb).mean()), 4)
        out["channel_g_minus_b"] = round(float(np.median(_cg - _cb)), 1)

    rock_all = (~watery) & (lum > 8)
    out["rock_p90"] = (round(float(np.percentile(lum[rock_all], 90)), 1)
                       if rock_all.sum() > 500 else None)

    # Rule 5 (second half) -- saturation lives in the water. High-sat pixels should be
    # water or the red plane, not rock and sky.
    hi = sat > 0.75
    out["hi_sat_share"] = round(float(hi.mean()), 5)
    out["hi_sat_watery_frac"] = round(float(watery[hi].mean()), 4) if hi.sum() > 200 else None
    return out


def clipped_fraction(img):
    """
    Fraction of pixels blown out: every channel at 250 or above.

    Why this gate exists. The limestone base colour was two tonal noise octaves MULTIPLIED
    over a warmed base, peaking at an albedo of 0.987 -- brighter than concrete. Under the key
    light those peaks clipped, and a clipped pixel keeps neither its hue nor its form: bedding,
    flutes and parting seams all collapse into one flat white shape. Every existing gate passed
    it. Mean luma passed, because the patches are a small share of frame. Contrast ratio passed
    -- it got BETTER, since p95 rises when highlights blow. Banding passed, because a flat
    region has no periodic signal at all. The defect is invisible to every statistic that
    averages, and only a count of dead pixels finds it.

    All three channels, not luma: a saturated turquoise can be legitimately bright in one
    channel, but any surface with R, G and B all pinned has lost its colour.
    """
    return float((img >= 250).all(axis=2).mean())


def water_fraction(img):
    """
    Fraction of the frame reading as water: blue-dominant and not sky-bright.

    Why this exists. The cove framing was aimed 7 degrees ABOVE horizontal, so the frame came
    back 84% cream limestone while the reference cove contains no cream at all among its six
    most-occupied colour cells. Every gate passed it. Luma passed, contrast passed, banding
    passed -- a frame can be entirely the wrong subject and still have textbook statistics,
    because none of them know what is being photographed.

    That framing error was very nearly answered by rebuilding the LANDFORM, on the reasoning
    that a 2.09 enclosure ratio made the shot impossible. The enclosure ratio is real, but the
    frame was full of rock because of the aim, and a gate on subject share says so directly.

    Blue-dominant catches both the turquoise shelf and the deep pool. The brightness ceiling
    keeps the sky out of the count, since sky is also blue-dominant and would otherwise let a
    frame of pure sky pass as a frame of pure water.
    """
    r = img[..., 0].astype(int)
    g = img[..., 1].astype(int)
    b = img[..., 2].astype(int)
    # CALIBRATED AGAINST THE REFERENCE, not guessed. On ideal-02-cove-from-water this returns
    # 47.4%, and it returns 47.4% for a brightness floor of 16 or 30 alike -- the reference's
    # water is nowhere near the floor, so the measure is not balanced on the threshold.
    #
    # The floor is 16 rather than 30 because the render's pool is genuinely dark, and at 30 the
    # measure read 23.4% for a frame whose water actually covers 45.3%. That would have been
    # reported as a framing failure when the framing was right and the EXPOSURE was wrong --
    # a gate blaming the wrong subsystem is worse than no gate.
    watery = (b > r + 12) & (b > 16) & (luma(img) < 200)
    return float(watery.mean())


def analyse(path):
    img = np.array(Image.open(path).convert("RGB"))
    name = os.path.splitext(os.path.basename(path))[0]
    l = luma(img)
    p05, p95 = float(np.percentile(l, 5)), float(np.percentile(l, 95))

    out = {
        "shot": name,
        "size": [img.shape[1], img.shape[0]],
        "kb": round(os.path.getsize(path) / 1024),
        "luma_mean": round(float(l.mean()), 1),
        "luma_p05": round(p05, 1),
        "luma_p95": round(p95, 1),
        "contrast_ratio": round(p95 / max(1.0, p05), 2),
        "magenta_fraction": round(magenta_fraction(img), 6),
        "clipped_fraction": round(clipped_fraction(img), 5),
        "water_fraction": round(water_fraction(img), 4),
        "look": look_bible_stats(img),
        "regions": {},
        "banding": {},
    }

    for rname, box in REGIONS.get(name, {}).items():
        d = describe(crop(img, box))
        if d:
            out["regions"][rname] = d

    for rname in BANDING_TARGETS.get(name, ()):
        box = REGIONS.get(name, {}).get(rname)
        if box:
            share, period = banding_score(crop(img, box))
            out["banding"][rname] = {
                "peak_power_share": round(share, 4),
                "period_px": round(period, 1) if period == period else None,
            }
    return out


GATES = [
    # Byte count only ever proved the file was written. A pure-black 1920x1080 frame compressed
    # to 38 KB and sailed past the 20 KB floor while every pixel in it was zero; the name of the
    # gate said "black frames" and it was measuring disk. Keep the byte check as a written-at-all
    # probe, and gate blackness on the pixels.
    ("file was written", lambda s: s["kb"] >= 20, "every PNG must exceed 20 KB"),
    ("no black frames", lambda s: s["luma_mean"] >= 8.0 and s["luma_p95"] >= 25.0,
     "frame luma mean must be >= 8 and p95 >= 25; a black render passes every byte check"),
    ("no broken materials", lambda s: s["magenta_fraction"] < 1e-6, "zero magenta pixels"),
    # 0.2% allows a genuine sun glint or specular hit; it does not allow a blown cliff face.
    ("no blown highlights", lambda s: s["clipped_fraction"] <= 0.002,
     "at most 0.2% of pixels may have all three channels >= 250"),
]


def check_gates(stats):
    """Returns a list of (shot, gate, ok, detail)."""
    results = []
    for s in stats:
        for gname, fn, detail in GATES:
            results.append((s["shot"], gname, bool(fn(s)), detail))
        results.extend(framing_gates(s))
        results.extend(look_gates(s))

        # The lit face and the shaded face get different bands, and the RATIO between them is
        # its own gate. Holding both faces inside one narrow band is only achievable by
        # collapsing the key light, which passes the gate and ruins the picture. See
        # DECISIONS.md, 2026-08-22.
        for rname, d in s["regions"].items():
            # Bands re-derived from ideal-02 itself, 2026-09-01. Run through these same boxes
            # the reference measures wall_lit 75.8 and wall_shade 117.4 -- so the old 130-180
            # demanded the lit wall be about twice as bright as the frame it is graded against,
            # and our 72.8 was being failed for matching the reference to within 4%. The band
            # was never checked against the reference. +/-25% around the measured values, which
            # is the tolerance the original bands implied. See DECISIONS 2026-09-01.
            # SIDE-AGNOSTIC since 2026-09-01 (fifth instrument correction, DECISIONS): the
            # boxes are named for OUR camera, but ideal-02's sun sits on the other side of its
            # frame, so its brighter face lands in the box we call wall_shade (117.4) and its
            # dimmer in wall_lit (75.8). Grading "the lit box must be 57-95 AND the shade box
            # 88-147 AND lit/shade >= 1.25" is unsatisfiable arithmetic (1.25 x 88 = 110 > 95)
            # and the reference itself failed the old ratio gate at 0.65. The pair is graded
            # as brighter/dimmer below, after this loop.
            pass
        # PER-SHOT bands, 2026-09-01: ue03 was being graded against ideal-02's wall, which is
        # a different subject in a different light. Measured through equivalent boxes on each
        # paired frame, +/-25%: ideal-02 brighter 117.4 / dimmer 75.8; ideal-04 brighter 112.5
        # / dimmer 78.6 (its sunlit karst rim bench vs its canopy-shaded outward cliff).
        _wall_pair = {"ue01-cove-from-water": ("ideal-02", 117.4, 75.8),
                      "ue02-island-from-sea": ("ideal-01", 117.4, 75.8),
                      "ue03-aerial-into-cove": ("ideal-04", 112.5, 78.6)}
        _pair = [s["regions"].get("wall_lit"), s["regions"].get("wall_shade")]
        if all(v is not None for v in _pair) and s["shot"] in _wall_pair:
            _wn, _wb, _wd = _wall_pair[s["shot"]]
            hi = max(v["luma_mean"] for v in _pair)
            lo = min(v["luma_mean"] for v in _pair)
            results.append((s["shot"], "wall pair: brighter face",
                            _wb * 0.75 <= hi <= _wb * 1.25,
                            f"brighter wall face luma {hi} must be {_wb*0.75:.0f}-{_wb*1.25:.0f} "
                            f"({_wn}'s brighter face measures {_wb})"))
            results.append((s["shot"], "wall pair: dimmer face",
                            _wd * 0.75 <= lo <= _wd * 1.25,
                            f"dimmer wall face luma {lo} must be {_wd*0.75:.0f}-{_wd*1.25:.0f} "
                            f"({_wn}'s dimmer face measures {_wd})"))

        # Rule 1b -- the BRIGHT TAIL of the rock, which the box means hide entirely.
        # ideal-02's rock: mean 90.1, p50 76.2, p90 182.9. Ours at the time this was added:
        # mean 67.8, p50 63.6, p90 79.7. The means are within 25% of each other while the p90
        # is off by 2.3x, because the reference has strongly sunlit rock and we had almost
        # none. A mean cannot see that; a percentile can.
        # PAIRED, 2026-09-01. Was a flat 120 for every shot with a message hardcoding
        # ideal-02's number -- the only look gate not made per-shot when ue03 arrived.
        # Measured rock p90 through the shipped mask: ideal-01 214.8, ideal-02 189.7,
        # ideal-04 209.0. Gate at 0.75x the PAIRED frame's own value.
        _rock_tail = {"ue01-cove-from-water": ("ideal-02", 189.7),
                      "ue02-island-from-sea": ("ideal-01", 214.8),
                      "ue03-aerial-into-cove": ("ideal-04", 209.0)}
        rp90 = s.get("look", {}).get("rock_p90")
        if rp90 is not None and s["shot"] in _rock_tail:
            _rn, _rv = _rock_tail[s["shot"]]
            _need = round(_rv * 0.75, 1)
            results.append((s["shot"], "rock carries a sunlit tail [rule 1b]",
                            rp90 >= _need,
                            "rock luma p90 is %.1f; needs >= %.1f (0.75x %s's own %.1f) -- some "
                            "of the rock must actually be in sunlight" % (rp90, _need, _rn, _rv)))

        lit = s["regions"].get("wall_lit")
        shade = s["regions"].get("wall_shade")
        if lit and shade:
            # max/min, not lit/shade: the boxes are camera-named and ideal-02's sun is on the
            # other side, so the reference measured 0.65 through the old directional ratio --
            # a gate its own reference fails is measuring the box naming, not the wall.
            # ideal-02 measures 117.4/75.8 = 1.55 through this form. Same DECISIONS entry as
            # the side-agnostic pair bands above.
            hi = max(lit["luma_mean"], shade["luma_mean"])
            lo = max(1.0, min(lit["luma_mean"], shade["luma_mean"]))
            ratio = hi / lo
            ok = 1.25 <= ratio <= 2.10
            results.append((s["shot"], "wall pair: bright:dim ratio", ok,
                            f"{ratio:.2f} must be 1.25-2.10 (one face modelled, "
                            f"not two clones; ideal-02 measures 1.55)"))

        for rname, bd in s["banding"].items():
            share = bd["peak_power_share"]
            # 0.22 -> 0.30, recalibrated WITH the local-maximum patch (DECISIONS
            # 2026-09-01): through the patched logic the references measure 0.092-0.236 on
            # these boxes -- ideal-04's wall_lit at 0.2364 would fail its own gate at 0.22 --
            # while every synthetic true grating measures 0.38-0.64. 0.30 gives the worst
            # reference 21% headroom below and the weakest grating 27% above; the pass and
            # fail bands do not touch.
            ok = share < 0.30
            results.append((s["shot"], f"not banded [{rname}]", ok,
                            f"peak power share {share} must be < 0.30 "
                            f"(period {bd['period_px']} px)"))

        # PER-SHOT and applied to the SHOTS WE ACTUALLY RENDER, 2026-09-01. The guard was a
        # hardcoded list of three names that no current shot matches, so tonal range was
        # ungraded on every Unreal frame -- ue03 sat at 32.4:1 against ideal-04's 6.7:1 and
        # nothing said so. Measured p95:p05 -- ideal-01 9.83, ideal-02 7.25, ideal-04 6.74.
        # Band = paired frame +/-25%.
        _contrast = {"ue01-cove-from-water": ("ideal-02", 5.44, 9.06),
                     "ue02-island-from-sea": ("ideal-01", 7.37, 12.29),
                     "ue03-aerial-into-cove": ("ideal-04", 5.06, 8.43)}
        if s["shot"] in _contrast:
            _cn, _clo, _chi = _contrast[s["shot"]]
            ok = _clo <= s["contrast_ratio"] <= _chi
            results.append((s["shot"], "tonal range matches its reference", ok,
                            "contrast %.2f:1 must be %.2f-%.2f (%s measures its own)"
                            % (s["contrast_ratio"], _clo, _chi, _cn)))
        if s["shot"] in ("ref02-amphitheatre-from-water", "ref05-beach-lookup",
                         "diag01-wall-elevation"):
            ok = 4.0 <= s["contrast_ratio"] <= 9.0
            results.append((s["shot"], "frame contrast", ok,
                            f"p95:p05 {s['contrast_ratio']} must be 4.0-9.0"))
    return results


def look_gates(s):
    """
    The Look Bible's rules as pass/fail gates (docs/look/LOOK-BIBLE.md, "The ten rules").

    These are expected to FAIL on the pre-bible renders -- that is the point. They encode the
    target's art direction rather than generic image health, and every threshold traces to a
    colour sampled out of a reference frame. Where a rule needs a subject the shot does not
    contain, the gate returns nothing rather than a false pass.
    """
    L = s.get("look") or {}
    out = []
    shot = s["shot"]

    # Rule 4: clipping is a privilege of small areas. Reference frames run 1-9% of frame
    # above V 0.90 (sparkle, foam, swash, cloud cores, cowl bloom). Our cove has measured
    # 0.0% -- no sunlight in the frame at all -- and a blown frame would run far over.
    v90 = L.get("v90_share")
    if v90 is not None:
        # PER-SHOT, 2026-09-01. The code applied 0.5-9% while the MESSAGE said "1-9%", and a
        # single ceiling put ideal-01's own 8.94% within 0.06 pp of failing. Measured v90
        # share: ideal-01 8.94%, ideal-02 2.97%, ideal-04 4.83%. Band = 0.5x to 1.5x the
        # paired frame's own share.
        _v90 = {"ue01-cove-from-water": ("ideal-02", 0.02968),
                "ue02-island-from-sea": ("ideal-01", 0.08943),
                "ue03-aerial-into-cove": ("ideal-04", 0.04834)}
        if shot in _v90:
            _vn, _vv = _v90[shot]
            _lo, _hi = _vv * 0.5, _vv * 1.5
            out.append((shot, "sunlight present, not blown [rule 4]",
                        _lo <= v90 <= _hi,
                        "%.2f%% of frame above V0.90; needs %.2f-%.2f%% (0.5-1.5x %s's own "
                        "%.2f%%)" % (v90 * 100, _lo * 100, _hi * 100, _vn, _vv * 100)))

    # Rule 5: the water ladder bows through green. In the references the first ladder stops
    # are G-dominant (jade #539076, teal #0d7775). Our cove had ZERO such pixels.
    gob = L.get("green_over_blue_share")
    if gob is not None and s.get("water_fraction", 0) > 0.05:
        # PER-SHOT, against the frame this shot is actually graded against. A single global
        # 1% threshold was wrong in a way that would have sent work in the wrong direction:
        # ideal-01, which ue02-island-from-sea pairs with, measures 0.72% itself, so the gate
        # demanded the aerial be greener than its own reference. The three references measure
        # 0.72% (ideal-01, island from open sea -- mostly deep water), 6.06% (ideal-02, in the
        # cove) and 18.80% (ideal-04, aerial INTO the cove). Those are not one number because
        # they are not one composition; how much green a frame should carry depends on how much
        # shallow water it contains. Gate at half the paired reference: enough to catch a ladder
        # that never reaches green at all, which is the failure rule 5 exists for, without
        # asserting a figure the pairing does not support. See DECISIONS 2026-09-01.
        paired = {"ue01-cove-from-water": ("ideal-02", 0.0606),
                  "ue02-island-from-sea": ("ideal-01", 0.00716),
                  "ue03-aerial-into-cove": ("ideal-04", 0.18802)}
        ref_name, ref_gob = paired.get(shot, ("references", 0.02))
        need = ref_gob * 0.5
        out.append((shot, "water ladder reaches green [rule 5]",
                    gob >= need,
                    "%.2f%% of frame is water with G>B; needs >= %.2f%% (half of %s's own %.2f%%)"
                    % (gob * 100, need * 100, ref_name, ref_gob * 100)))

    # Rule 3: shade is never desaturated grey -- the one thing the reference never does.
    ssat = L.get("shade_rock_sat_median")
    if ssat is not None:
        out.append((shot, "shade keeps its hue [rule 3]",
                    ssat >= 0.08,
                    "median shaded-rock saturation %.3f must be >= 0.08 (grey shade is the signature failure)" % ssat))

    # Rule 1: sunlit surfaces sit in a warm band; lit limestone keeps R-G >= 10.
    rmg = L.get("lit_rock_r_minus_g")
    if rmg is not None:
        # Threshold 6.0 -> 1.0. Running this gate on the reference frames themselves gives
        # R-G of 1.0 (ideal-01), 5.0 (ideal-02) and 23.0 (ideal-04): at 6.0 the gate failed
        # two of the three images it was derived from. ideal-01 and ideal-02 view the wall
        # mostly in shade and through haze, where the warm bias nearly vanishes. Keep the
        # SIGN -- lit rock must never go blue, which is the failure this rule exists to
        # catch -- without asserting a magnitude only the aerial supports. See DECISIONS
        # 2026-09-01; this is a calibration fix, decided from the references, not from us.
        out.append((shot, "sunlit rock is warm [rule 1]",
                    rmg >= 1.0,
                    "median lit-rock R-G is %.1f; lit limestone must stay warm (>= 1.0, "
                    "and never go blue). References measure 1.0 / 5.0 / 23.0" % rmg))

    # Rule 9: two scales minimum. A flat procedural surface collapses this toward zero;
    # the references carry karst grain, ripple bands and crown lobes at every distance.
    # PAIRED, 2026-09-01. The old flat 6.0 traced to no reference measurement at all -- its
    # own message admitted it ("references measure 18-22") -- which breaches the house rule
    # that a threshold comes only from the references. Frame texture_energy measured:
    # ideal-01 18.66, ideal-02 18.41, ideal-04 22.24. Half of the paired frame, the convention
    # already used by 9b/9c.
    # RE-DERIVED 2026-09-02, user-approved criterion change (DECISIONS). The old thresholds
    # were "half the paired reference's own block std" -- a number the renderer provably cannot
    # reach, because block std is dominated by IN-BLOCK LIGHT RATIO and the references (7.9-23.6x)
    # are paintings while this is a forward renderer with no GI and no SSAO (~1.5x measured, eight
    # levers spent). The new thresholds are the paired reference measured after being RE-LIT at a
    # 2.0x in-block ratio -- i.e. what that painting would measure if it were lit by a renderer
    # of this class. 2.0x is chosen as reachable, not as current: we measure 1.5x median with
    # 3.06x at p90. No fudge factor: the re-lit value is used directly.
    _frame_te = {"ue01-cove-from-water": ("ideal-02 re-lit", 7.79),
                 "ue02-island-from-sea": ("ideal-01 re-lit", 6.90),
                 "ue03-aerial-into-cove": ("ideal-04 re-lit", 9.23)}
    te = L.get("texture_energy")
    if te is not None and shot in _frame_te:
        _tn, _tv = _frame_te[shot]
        out.append((shot, "surfaces carry texture [rule 9]",
                    te >= _tv,
                    "median %dpx-block luma std is %.2f; needs >= %.1f (%s at a 2.0x light ratio)"
                    % (L.get("block_px", 16), te, _tv, _tn)))

    # Rule 9b/9c -- region-scoped texture, thresholds at HALF the paired reference's own
    # region median (the rule-5 precedent, DECISIONS 2026-09-01): ideal-01 water 15.0 /
    # rock 28.1; ideal-02 water 14.1 / rock 21.6.
    # Same re-lighting, per region (water, rock). See the note on _frame_te above.
    _region_bands = {"ue01-cove-from-water": ("ideal-02 re-lit", 6.98, 8.37),
                     "ue02-island-from-sea": ("ideal-01 re-lit", 6.52, 8.02),
                     "ue03-aerial-into-cove": ("ideal-04 re-lit", 8.68, 10.81)}
    if shot in _region_bands:
        _ref, _wneed, _rneed = _region_bands[shot]
        wte, rte = L.get("water_te"), L.get("rock_te")
        if wte is not None:
            out.append((shot, "water carries texture [rule 9b]",
                        wte >= _wneed,
                        "water-region 16px-block te is %.2f; needs >= %.1f (%s, water)" % (wte, _wneed, _ref)))
        if rte is not None:
            out.append((shot, "rock carries texture [rule 9c]",
                        rte >= _rneed,
                        "rock-region 16px-block te is %.2f; needs >= %.1f (%s, rock)" % (rte, _rneed, _ref)))

    # CHANNEL GATE (docs/look/channel.md). The entrance channel is a third water body with its
    # own colour story, and the whole-frame green-water share cannot see it: the channel is
    # ~8% of ue03, so it can be entirely navy while the frame gate reads healthy off the pool.
    # channel.md measures the reach as a SILL whose core is teal #1ba29a (27,162,154) with an
    # emerald bank -- G >= B through the coveward half. Stats come from look_bible_stats, which
    # is the function that has the pixels.
    # THRESHOLD MEASURED, not taken on advice. Running this statistic on ideal-04 over
    # channel.md's own stated reach -- (60,30)-(480,300) of its 1672x941 frame -- gives a
    # G>=B share of 25.2% (median G-B -24). The reach is teal at its core and its BANKS, not
    # end to end, so a gate demanding 35% would have been stricter than the reference it cites
    # -- the exact failure mode this file has now hit seven times. Half the reference's own
    # share, per the convention the rule 5 / 9b / 9c tables already use.
    _channel = {"ue03-aerial-into-cove": ("ideal-04", 0.126)}
    if shot in _channel:
        _cn, _cneed = _channel[shot]
        gshare = L.get("channel_green_share")
        gmed = L.get("channel_g_minus_b")
        if gshare is not None:
            out.append((shot, "channel is a sill, not a fjord [channel.md]",
                        gshare >= _cneed,
                        "%.0f%% of channel water has G>=B (median G-B %+.0f); needs >= %.0f%% -- "
                        "%s's reach is teal #1ba29a over a shallow sill, ours renders navy when "
                        "the slot is cut too deep"
                        % (gshare * 100, gmed, _cneed * 100, _cn)))

    # Rule 5 (second half): saturation lives in the water (and the red plane), not the rock.
    hsw = L.get("hi_sat_watery_frac")
    if hsw is not None:
        out.append((shot, "saturation lives in the water [rule 5]",
                    hsw >= 0.60,
                    "only %.0f%% of highly-saturated pixels are water; rock/sky must stay S<=0.25" % (hsw * 100)))
    return out


def framing_gates(s):
    """The cove must actually contain its pool. Reference split is roughly 55% water."""
    out = []
    # PER-SHOT, 2026-09-01. This was hardcoded to the cove, so the new aerial had no
    # subject-share gate at all -- and it is exactly the case this function's docstring warns
    # about: ue03 measures 20.2% water against ideal-04's 64.7%, i.e. the forest is eating the
    # frame while the tonal statistics look fine. Measured water_fraction: ideal-01 57.5%,
    # ideal-02 47.4%, ideal-04 64.7%. Band = paired frame +/-25%.
    _framing = {"ue01-cove-from-water": ("ideal-02", 0.30, 0.72),
                "ue03-aerial-into-cove": ("ideal-04", 0.485, 0.809)}
    if s["shot"] in _framing:
        _fn, _flo, _fhi = _framing[s["shot"]]
        f = s["water_fraction"]
        out.append((s["shot"], "frame shows its subject", _flo <= f <= _fhi,
                    "water is %.1f%% of frame, must be %.1f-%.1f%% (%s's own share)"
                    % (f * 100, _flo * 100, _fhi * 100, _fn)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", help="folder of PNGs to measure (default: Artifacts/Screenshots)")
    ap.add_argument("--shot", help="analyse one shot by name")
    ap.add_argument("--json", action="store_true", help="dump raw JSON")
    # The printed list shows FAILs only; a harness needs the WHOLE list (TRAPS: a gate that is
    # absent looks exactly like one that passed). This writes every (shot, gate, pass, detail).
    ap.add_argument("--gates-json", metavar="PATH",
                    help="write the full gate list, passing and failing, as JSON to PATH")
    ap.add_argument("--expect-manifest", action="store_true",
                    help="fail before grading unless _manifest.json and all bound inputs are current")
    ap.add_argument("--region", nargs=5, metavar=("SHOT", "X0", "Y0", "X1", "Y1"),
                    help="describe an arbitrary fractional region")
    args = ap.parse_args()

    global SHOTS
    if args.dir:
        SHOTS = os.path.abspath(args.dir)

    if not os.path.isdir(SHOTS):
        sys.stderr.write(f"no screenshots at {SHOTS}\n")
        return 1

    if args.expect_manifest:
        try:
            manifest = validate_capture_manifest(SHOTS)
            print("CAPTURE_MANIFEST_PASS " + manifest["content_identity"]["sha256"])
        except ValueError as exc:
            sys.stderr.write(f"STALE_CAPTURE_MANIFEST: {exc}\n")
            return 3

    if args.region:
        shot, x0, y0, x1, y1 = args.region
        path = os.path.join(SHOTS, shot + ".png")
        img = np.array(Image.open(path).convert("RGB"))
        d = describe(crop(img, tuple(float(v) for v in (x0, y0, x1, y1))))
        print(json.dumps(d, indent=2))
        return 0

    names = [args.shot] if args.shot else None
    files = sorted(f for f in os.listdir(SHOTS) if f.endswith(".png"))
    if names:
        files = [f for f in files if os.path.splitext(f)[0] in names]
    if not files:
        sys.stderr.write("no matching PNGs\n")
        return 1

    stats = [analyse(os.path.join(SHOTS, f)) for f in files]

    if args.json:
        print(json.dumps(stats, indent=2))
        return 0

    for s in stats:
        print(f"\n{s['shot']}  {s['size'][0]}x{s['size'][1]}  {s['kb']} KB")
        print(f"  luma mean {s['luma_mean']:6.1f}   p05 {s['luma_p05']:6.1f}   "
              f"p95 {s['luma_p95']:6.1f}   contrast {s['contrast_ratio']:.2f}:1")
        print(f"  clipped {s['clipped_fraction'] * 100:.3f}%   "
              f"magenta {s['magenta_fraction'] * 100:.3f}%")
        if s["magenta_fraction"] > 0:
            print(f"  MAGENTA {s['magenta_fraction']:.6f} of pixels")
        for rname, d in s["regions"].items():
            print(f"  {rname:<13} luma {d['luma_mean']:6.1f}  "
                  f"rgb {d['rgb_mean']}  sat {d['saturation']:5.1f}")
        for rname, bd in s["banding"].items():
            print(f"  banding[{rname}] peak share {bd['peak_power_share']:.4f} "
                  f"period {bd['period_px']} px")

    print("\n--- gates ---")
    failed = 0
    gate_rows = list(check_gates(stats))
    if args.gates_json:
        with open(args.gates_json, "w") as fh:
            json.dump([{"shot": sh, "gate": g, "pass": bool(ok), "detail": d}
                       for sh, g, ok, d in gate_rows], fh, indent=1)
    for shot, gate, ok, detail in gate_rows:
        if not ok:
            failed += 1
            print(f"  FAIL  {shot:<34} {gate:<28} {detail}")
    if failed == 0:
        print("  all measured gates pass")
    else:
        print(f"\n  {failed} gate(s) failing")
    return 0


if __name__ == "__main__":
    sys.exit(main())
