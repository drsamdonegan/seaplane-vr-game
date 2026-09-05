"""Host-only reproduction of the 2026-09-05 failed Flight.Smoke equilibrium.

No engine imports, launches, source changes or gate writes. The force equations are
transcribed from the hash-pinned sources below. A changed implementation requires
review of this transcription, not removal of the hash guard.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import statistics


ROOT = Path(__file__).resolve().parents[3]
SRC = "unreal/SeaplaneVR/Source/"
PINNED = {
    SRC + "SeaplaneVR/Private/Flight/SeaplaneFlightModelComponent.cpp":
        "b72c455a9f448b8f2d325a0f94327cb9bff3175015246ef25ed45e0c2479ac11",
    SRC + "SeaplaneVR/Private/Water/SeaplaneHydrodynamicsComponent.cpp":
        "98b6c41266e88049bc8f788b36e7a9bf68459f4817cafa682aa42bfc93add731",
    SRC + "SeaplaneVR/Private/Flight/SeaplaneScriptedPilot.cpp":
        "c7e5097254c26d98be3a482b1f1661b3ee2e2bab6f3b66265304b550fbc59fda",
    SRC + "SeaplaneVRTests/Private/Flight/FlightSmokeTest.cpp":
        "cb860db1e0569fc51ef6c57ed71847ff00bd997b80e760ffdbc5a05cb26eed06",
}


def fingerprint(path):
    path = Path(path).resolve()
    data = path.read_bytes()
    return {"path": str(path), "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def file_records(value):
    if isinstance(value, dict):
        if {"path", "sha256", "bytes"} <= value.keys():
            yield value
        for child in value.values():
            yield from file_records(child)
    elif isinstance(value, list):
        for child in value:
            yield from file_records(child)


def read_defaults(path):
    text = path.read_text()
    numbers = {name: float(value) for name, value in re.findall(
        r"\bfloat\s+(\w+)\s*=\s*([-+\d.]+)f\s*;", text)}
    block = re.search(r"ProbeOffsetsM\s*=\s*\{(.*?)\};", text, re.S).group(1)
    probes = [tuple(map(float, xyz)) for xyz in re.findall(
        r"FVector\(([-+\d.]+)f,\s*([-+\d.]+)f,\s*([-+\d.]+)f\)", block)]
    require(len(probes) == 4 and all(z == probes[0][2] for _, _, z in probes),
            "This analysis requires four probes at the same local Z.")
    return numbers, probes


def evaluate(d, probes, speed, pitch, input_pitch, sign, quad):
    """Steady, horizontal, flat-water, all-partially-wet branch, SI units.

    Positive pitch is nose-up. Thus local (x,z) becomes (x*c-z*s,x*s+z*c).
    Heave is eliminated by vertical force balance. No angular/vertical rate,
    external contact, wind, wave, force clamp or COM offset is assumed.
    """
    s, c = math.sin(pitch), math.cos(pitch)
    qs = 0.5 * d["AirDensity"] * speed**2 * d["WingAreaM2"]
    cl = max(-d["CLMax"], min(d["CLMax"], d["CL0"] + d["CLAlphaPerRad"] * pitch))
    lift = qs * cl
    air_drag = qs * (d["CD0"] + d["InducedK"] * cl**2)
    thrust = d["ThrustMaxN"] * max(0.1, 1 - d["ThrustFalloff"] *
        max(0, min(1, speed / max(d["ThrustVRefMps"], 1))))
    k = d["WaterDensity"] * 9.81 * d["ProbeVolumeM3"]
    buoyancy = d["MassKg"] * 9.81 - lift - thrust * s
    immersion_sum = buoyancy / k
    z = (-sum(x*s + pz*c for x, _, pz in probes) -
         d["ProbeHeightM"] * immersion_sum) / len(probes)
    immersions = [-(z + x*s + pz*c) / d["ProbeHeightM"] for x, _, pz in probes]
    drag_per_immersion = d["WaterLinearDragNsPerM"] * speed + 0.5 * d["WaterDensity"] * quad * speed**2
    hydro_y = 0.0
    probe_forces = []
    for (x, _, pz), im in zip(probes, immersions):
        fx, fz = -im * drag_per_immersion, k * im
        hydro_y += (x*s + pz*c) * fx - (x*c - pz*s) * fz
        probe_forces.append(math.hypot(fx, fz))
    aero_y = sign * qs * d["WingChordM"] * (d["Cm0"] + d["CmAlpha"] * pitch +
        d["CmDeltaE"] * input_pitch * math.radians(d["MaxControlDeflectionDeg"]))
    water_drag = immersion_sum * drag_per_immersion
    return {
        "speed_mps": speed, "pitch_deg": math.degrees(pitch), "body_z_m": z,
        "CL": cl, "lift_n": lift, "thrust_n": thrust, "air_drag_n": air_drag,
        "water_drag_n": water_drag, "buoyancy_n": buoyancy, "immersions": immersions,
        "aero_torque_y_nm": aero_y, "hydro_torque_y_nm": hydro_y,
        "net_x_n": thrust*c - air_drag - water_drag, "net_torque_y_nm": aero_y + hydro_y,
        "valid_branch": speed > 0 and all(0 < im < 1 for im in immersions) and
            max(probe_forces) < d["MaxProbeForceN"],
    }


def solve(d, probes, input_pitch, sign, quad):
    v, p = 21.0, math.radians(-1.1)
    for _ in range(40):
        r = evaluate(d, probes, v, p, input_pitch, sign, quad)
        fx, my = r["net_x_n"], r["net_torque_y_nm"]
        if max(abs(fx), abs(my)) < 1e-7:
            require(r["valid_branch"], "Root leaves the partially immersed branch.")
            return r
        rv = evaluate(d, probes, v + 1e-4, p, input_pitch, sign, quad)
        rp = evaluate(d, probes, v, p + 1e-6, input_pitch, sign, quad)
        a, b = (rv["net_x_n"] - fx) / 1e-4, (rp["net_x_n"] - fx) / 1e-6
        cc, dd = (rv["net_torque_y_nm"] - my) / 1e-4, (rp["net_torque_y_nm"] - my) / 1e-6
        det = a*dd - b*cc
        require(abs(det) > 1e-9, "Singular steady-state solve.")
        v += (-fx*dd + b*my) / det
        p += (cc*fx - a*my) / det
    raise ValueError("Steady-state solve did not converge.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("results.json"))
    args = parser.parse_args()
    coverage_path = ROOT / "gates/test_coverage.json"
    flight_path = ROOT / "gates/client_tests/flight_smoke.json"
    coverage, flight = load(coverage_path), load(flight_path)
    require(coverage["required_test_count"] == 13 and coverage["coverage_result"] == "PASS" and
            coverage["evidence_complete"] and coverage["product_result"] == "FAIL",
            "Expected completed13 coverage PASS/product FAIL evidence.")
    require(flight["evidence_complete"] and flight["inputs_unchanged"] and flight["result"] == "FAIL",
            "Expected completed and unchanged failed flight evidence.")
    covered = next(r for r in coverage["runs"] if r["filter"] == "SeaplaneVR.Flight.Smoke")
    for key in ("report", "log", "trajectory"):
        actual = fingerprint(flight[key]["path"])
        require(actual["sha256"] == flight[key]["sha256"] == covered["outputs"][key]["sha256"],
                f"Stale or mismatched {key}.")
    inputs = {str(Path(r["path"]).resolve()).casefold(): r for r in file_records(flight["inputs"])}
    header = ROOT / (SRC + "SeaplaneVR/Public/Flight/SeaplaneAircraftDataAsset.h")
    source_paths = [ROOT / p for p in PINNED] + [header] + [ROOT / (SRC + p) for p in (
        "SeaplaneVR/Private/Flight/SeaplaneAircraft.cpp",
        "SeaplaneVR/Private/Flight/FlightInputRouterComponent.cpp",
        "SeaplaneVR/Private/Water/WaterSurfaceSubsystem.cpp",
        "SeaplaneVR/Public/Water/FlatWaterProvider.h")]
    source_paths += sorted((ROOT / "unreal/SeaplaneVR/Config").glob("*.ini"))
    source_paths += [Path(flight["inputs"][k]["path"]) for k in (
        "runtime_module", "test_module", "map_asset", "required_tests", "build_provenance")]
    for path in source_paths:
        actual = fingerprint(path)
        expected = inputs.get(str(path.resolve()).casefold())
        require(expected is not None and expected["sha256"] == actual["sha256"],
                f"Source/config no longer matches the observed run: {path}")
    for path, expected in PINNED.items():
        require(fingerprint(ROOT / path)["sha256"] == expected, f"Review equation transcription: {path}")
    engine = Path(load(ROOT / "scripts/game/env.json")["ue"])
    base_game = engine / "Config/BaseGame.ini"
    engine_files = [base_game, engine / "Build/Build.version",
        engine / "Source/Runtime/Engine/Private/WorldSettings.cpp",
        engine / "Source/Runtime/Core/Public/Math/Rotator.h"]
    bindings = [fingerprint(p) for p in source_paths + engine_files + [Path(__file__),
        ROOT / "scripts/game/env.json", coverage_path, flight_path] +
        [Path(flight[k]["path"]) for k in ("report", "log", "trajectory")]]
    log = Path(flight["log"]["path"]).read_text(errors="replace")
    require("no DA assigned, using class defaults" in log, "Defaults were not confirmed by the run.")
    d, probes = read_defaults(header)
    with Path(flight["trajectory"]["path"]).open(newline="") as stream:
        rows = [{k: float(v) for k, v in row.items()} for row in csv.DictReader(stream)]
    plateau = [r for r in rows if 15 <= r["t"] <= 27]
    require(len(plateau) >= 20 and all(r["wet_probes"] == 4 and r["thrust_n"] > 0 for r in plateau),
            "Expected stable powered four-probe plateau is missing.")
    measured = {k: statistics.mean(r[k] for r in plateau) for k in plateau[0] if k != "t"}
    settings = [
        ("baseline_reconstruction", .35, d["PitchTorqueSign"], d["WaterQuadDragCdA"]),
        ("sign_only_prediction", .35, -1, d["WaterQuadDragCdA"]),
        ("sign_and_full_elevator_prediction", 1, -1, d["WaterQuadDragCdA"]),
        ("sign_and_half_quadratic_drag_prediction", .35, -1, .005),
    ]
    predictions = {name: {"input_pitch": ip, "PitchTorqueSign": sign, "WaterQuadDragCdA": quad,
        "steady_state": solve(d, probes, ip, sign, quad)} for name, ip, sign, quad in settings}
    baseline = predictions["baseline_reconstruction"]["steady_state"]
    errors = {k: baseline[k] - measured[k] for k in ("speed_mps", "pitch_deg", "lift_n", "thrust_n")}
    require(abs(errors["speed_mps"]) < .02 and abs(errors["pitch_deg"]) < .02 and
            abs(errors["lift_n"]) < 2 and abs(errors["thrust_n"]) < 2,
            "Analytical equilibrium no longer reproduces the captured plateau.")
    min_dt = float(re.search(r"^MinUndilatedFrameTime=([\d.]+)", base_game.read_text(), re.M).group(1))
    xs = [p[0] for p in probes]
    k_height = d["WaterDensity"] * 9.81 * d["ProbeVolumeM3"] / d["ProbeHeightM"]
    weight = d["MassKg"] * 9.81
    lift_limits = []
    for v in (measured["speed_mps"], 30, 40):
        qs = .5 * d["AirDensity"] * v*v * d["WingAreaM2"]
        cl = weight / qs
        lift_limits.append({"speed_mps": v, "CL_required_wing_only": cl,
            "alpha_required_deg_unclamped": math.degrees((cl - d["CL0"]) / d["CLAlphaPerRad"]),
            "CLmax_lift_n": qs * d["CLMax"]})
    result = {
        "schema_version": 1, "analysis_kind": "host_only_steady_state_reconstruction",
        "acceptance_eligible": False, "runtime_product_result": "FAIL",
        "engine_build": load(engine / "Build/Build.version"), "source_bindings": bindings,
        "run_attempt": flight["attempt"], "coverage": {k: coverage[k] for k in (
            "generated_utc", "required_test_count", "coverage_result", "product_result")},
        "defaults": d, "probe_offsets_m": probes,
        "runtime_observations": {"plateau_wall_interval_s": [15, 27], "plateau_samples": len(plateau),
            "plateau_mean": measured, "csv_maxima": {k: max(r[k] for r in rows) for k in
                ("speed_mps", "alt_m", "pitch_deg")}, "maxima_are_sampled_not_test_accumulator": True,
            "rows_around_input_edges": [r for r in rows if r["t"] in (1.5, 2, 7.5, 8, 27.5, 28)],
            "test_results": flight["tests"]},
        "analytical_predictions_not_engine_tests": predictions,
        "reconstruction_minus_csv": errors,
        "analytical_constraints": {"weight_n": weight, "lift_limits": lift_limits,
            "wing_only_CLmax_stall_mps": math.sqrt(2*weight/(d["AirDensity"]*d["WingAreaM2"]*d["CLMax"])),
            "small_angle_heave_free_hydro_pitch_stiffness_nm_rad":
                k_height * sum((x-statistics.mean(xs))**2 for x in xs)},
        "clock_source_and_inference": {"engine_default_min_world_delta_s": min_dt,
            "measured_csv_t_clock": "FPlatformTime wall clock", "pilot_clock": "sum of world DeltaTime",
            "callback_count_times_min_delta_is_proxy_not_measured_sim_time": True,
            "edge_brackets": [{"wall_t": r["t"], "callback_count_times_min_dt": r["substeps"]*min_dt}
                for r in rows if r["t"] in (1.5, 2, 7.5, 8, 27.5, 28, 59.5)]},
        "limitations": ["Steady-state root is not a stability or transient flight proof.",
            "Flat water, zero angular/vertical rates, zero COM offset and no external contact assumed.",
            "Only roots with four partial immersions and unclamped probe forces are accepted.",
            "Input values and simulation time are not in current CSV; edge timing is inferred.",
            "Per-substep callback frequency/lifetime remains unverified by this calculation.",
            "No flight acceptance threshold, source coefficient or runtime artifact was changed."],
    }
    for binding in bindings:
        require(fingerprint(binding["path"]) == binding, f"Input changed during analysis: {binding['path']}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"analysis": "REPRODUCED_STEADY_STATE", "runtime_product_result": "FAIL",
        "acceptance_eligible": False, "output": fingerprint(args.output), "reconstruction_errors": errors}))


if __name__ == "__main__":
    main()
