"""The ONE place the sun's config convention is turned into engine numbers.

Convention (paid for -- see TRAPS "the sun was 90 degrees out" and "there is no inversion"):
a Unity bearing B and elevation E mean light ARRIVES FROM compass bearing B at E degrees above
the horizon. A Unity bearing B puts the sun at horizontal (sin B, cos B), so light TRAVELS
along -(sin B, cos B); mapping to Unreal (X = x, Y = -z) makes the travel vector's yaw
B + 90, and pitch is -E because Unreal's negative pitch points down.

Every consumer of a sun vector imports THIS module. The project has already been bitten twice
by copies of this maths drifting apart: canopy.md carried a stale bearing (148 vs 65) from a
duplicated constant, and make_water_simple.py hardcoded a SUN_DIR for bearing 65 / elev 46
that stayed baked through three sun moves. A vector derived here can go stale only if the
tunables change without a material rebake -- record which sun a material baked in its result
JSON so that staleness is at least visible.

Per-shot suns: `look_tunables.json` may carry
    "per_shot_sun": {"<shot-name>": {"bearing": ..., "elevation": ...}, ...}
`shot_sun(tunables, shot_name)` resolves one shot's sun with the level default as fallback.
DECISIONS 2026-09-01: the two reference paintings disagree about the sun (as they do about
the cove's proportions -- documented 2026-08-31), so each rendered shot carries the sun of
the painting it is graded against.
"""
import math


def rotator_parts(bearing_deg, elevation_deg):
    """(pitch, yaw, roll) for a DirectionalLight delivering light FROM bearing at elevation."""
    return (-float(elevation_deg), float(bearing_deg) + 90.0, 0.0)


def fill_rotator_parts(bearing_deg, fill_elevation_deg):
    """BounceFill: pointing UP (positive pitch) at the SUN'S OWN bearing -- bounce comes off
    the sunlit sand and shallows in front of a face, not from behind it (build_level.py's
    measured lesson: aiming the fill opposite the sun inverted lit:shade to 0.46)."""
    return (float(fill_elevation_deg), float(bearing_deg) + 90.0, 0.0)


def sun_dir_ue(bearing_deg, elevation_deg):
    """Unit vector TOWARD the sun, in Unreal world axes. Verified against the worked example
    in make_water_simple.py for bearing 65 / elev 46 -> (0.6296, -0.2936, 0.7193)."""
    pitch, yaw, _ = rotator_parts(bearing_deg, elevation_deg)
    pr, yr = math.radians(pitch), math.radians(yaw)
    # forward = the way light travels; toward-sun is its negation.
    fx = math.cos(pr) * math.cos(yr)
    fy = math.cos(pr) * math.sin(yr)
    fz = math.sin(pr)
    return (-fx, -fy, -fz)


def downsun_2d(bearing_deg):
    """Horizontal down-sun direction (normalised) and its perpendicular, Unreal XY.
    Down-sun = the way light travels, projected to the ground."""
    yaw = math.radians(float(bearing_deg) + 90.0)
    d = (math.cos(yaw), math.sin(yaw))
    # Perpendicular sign matches the convention make_water_simple.py already baked for
    # bearing 65 -- PERP2 (-0.4226, -0.9063) = (-d.y, d.x) -- so swapping the source of these
    # vectors cannot silently mirror the wake plume across its axis.
    return d, (-d[1], d[0])


def shot_sun(tunables, shot_name):
    """Resolve one shot's sun as a dict {bearing, elevation, source}. Falls back to the level
    default (sun_bearing_override / sun_elevation_override) when the shot has no entry, and
    says which happened so result JSONs can echo it."""
    per = tunables.get("per_shot_sun") or {}
    e = per.get(shot_name)
    if e and "bearing" in e and "elevation" in e:
        return {"bearing": float(e["bearing"]), "elevation": float(e["elevation"]),
                "source": "per_shot_sun[%s]" % shot_name}
    return {"bearing": float(tunables.get("sun_bearing_override", 65.0)),
            "elevation": float(tunables.get("sun_elevation_override", 46.0)),
            "source": "level default (no per_shot_sun entry for %s)" % shot_name}
