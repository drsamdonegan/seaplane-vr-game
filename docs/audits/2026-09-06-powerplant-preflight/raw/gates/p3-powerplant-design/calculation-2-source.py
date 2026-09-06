"""Dimensional powerplant audit from retained native Unreal MCP observations.

This is an engineering worksheet, not a replacement flight model or a runtime test.
It exposes the power and moments implicit in the current thrust law before a
stateful engine/propeller implementation changes the accepted force baseline.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
CONTENT = ROOT / "unreal/SeaplaneVR/Content"
PRODUCTION = "/Game/SeaplaneVR/Maps/L_IslandJourney_V1"


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def object_values(path):
    return json.loads(read(path)["returnValue"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--world-audit", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    evidence = args.evidence.resolve()
    args.out.mkdir(parents=True, exist_ok=False)
    data = object_values(evidence / "mcp-data-1.json")
    actor = object_values(evidence / "mcp-aircraft-1.json")
    hub = object_values(evidence / "mcp-prop-hub-2.json")
    body = object_values(evidence / "mcp-body-1.json")
    world = read(args.world_audit)
    assert world["result"] == "VERIFIED" and world["protected_unchanged"]
    assert not world["mutation_started"] and world["content_packages"] == 1079
    native = world["maps"][PRODUCTION]
    assert native["propwash"]["data"] == actor["Data"]["refPath"]
    assert native["propwash"]["tuning"]["thrust_max_n"] == data["ThrustMaxN"]
    assert native["propwash"]["tuning"]["prop_diameter_m"] == data["PropDiameterM"]
    for field in ("MassKg", "AirDensity", "ThrustMaxN", "ThrustVRefMps", "PropRpmMax", "PropDiameterM"):
        assert math.isfinite(data[field]) and data[field] > 0
    assert 0 <= data["ThrustFalloff"] <= 1
    assert body["BodyInstance"]["cOMNudge"] == {"x": 0, "y": 0, "z": 0}
    assert all(v == 1 for v in hub["RelativeScale3D"].values())
    assert all(v == 0 for v in hub["RelativeRotation"].values())

    # COM origin is a DESIGN assumption for the symmetric box with zero saved
    # nudge. These editor properties do not measure the live Chaos COM/inertia.
    arm_z = hub["RelativeLocation"]["z"] / 100
    disc = native["propwash"]["geometry"]["PropDisc"]
    assert abs((disc["body_min_cm"][2] + disc["body_max_cm"][2]) / 200 - arm_z) < 1e-6
    diameter, rho = data["PropDiameterM"], data["AirDensity"]
    area = math.pi * diameter**2 / 4
    omega = data["PropRpmMax"] * 2 * math.pi / 60
    rows = []
    for speed in (0, 5, 10, 20, 30, 40, 50, 60, 75, 90, 100, 120):
        thrust = data["ThrustMaxN"] * max(.1, 1 - data["ThrustFalloff"] * min(speed / data["ThrustVRefMps"], 1))
        induced = (math.sqrt(speed**2 + 2 * thrust / (rho * area)) - speed) / 2
        disc_speed, wake_speed = speed + induced, speed + 2 * induced
        mass_flow = rho * area * disc_speed
        power_force = thrust * disc_speed
        power_energy = .5 * mass_flow * (wake_speed**2 - speed**2)
        momentum_thrust = mass_flow * (wake_speed - speed)
        assert math.isclose(power_force, power_energy, rel_tol=1e-12)
        assert math.isclose(thrust, momentum_thrust, rel_tol=1e-12)
        rows.append(dict(speed_mps=speed, current_full_thrust_n=thrust,
                         induced_speed_mps=induced, ideal_minimum_power_w=power_force,
                         power_energy_check_w=power_energy,
                         useful_power_only_w=thrust * speed,
                         ideal_minimum_shaft_torque_nm=power_force / omega,
                         omitted_thrust_pitch_moment_nm=arm_z * thrust))
    # Independent static closed form and a deliberately incomplete power estimate.
    static = rows[0]
    assert math.isclose(static["ideal_minimum_power_w"], data["ThrustMaxN"]**1.5 / math.sqrt(2 * rho * area), rel_tol=1e-12)
    assert all(r["ideal_minimum_power_w"] > r["useful_power_only_w"] for r in rows)
    assert rows[-1]["current_full_thrust_n"] == rows[-2]["current_full_thrust_n"]
    assert rows[-1]["ideal_minimum_power_w"] > rows[-2]["ideal_minimum_power_w"]

    bound = [Path(__file__), args.world_audit, *[evidence / f for f in
             ("mcp-data-1.json", "mcp-aircraft-1.json", "mcp-prop-hub-2.json", "mcp-body-1.json")],
             ROOT / "unreal/SeaplaneVR/Source/SeaplaneVR/Private/Flight/SeaplaneFlightKernel.cpp",
             ROOT / "unreal/SeaplaneVR/Source/SeaplaneVR/Private/Journey/SeaplaneAircraftPresentationComponent.cpp",
             CONTENT / "SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.uasset",
             CONTENT / "SeaplaneVR/Maps/L_IslandJourney_V1.umap"]
    for path, digest in world["input_sha256"].items():
        assert sha(ROOT / path) == digest, "World audit input changed: " + path
    assert sha(CONTENT / "SeaplaneVR/Maps/L_IslandJourney_V1.umap") == native["sha256"]
    report = dict(schema="powerplant-dimensional-preflight-v1", result="CALCULATIONS_VERIFIED",
                  runtime_test=False, model_implemented=False, acceptance_eligible=False,
                  native_data=data, native_prop_hub=hub, disc_area_m2=area,
                  rated_visual_omega_radps=omega, assumed_com_origin_body_m=[0, 0, 0],
                  com_assumption_requires_live_solver_readback=True,
                  input_sha256={str(p.resolve()): sha(p) for p in bound}, rows=rows,
                  checks={"momentum_equals_thrust": True, "force_power_equals_wake_energy_flux": True,
                          "static_closed_form": True, "useful_power_only_negative_control_rejected": True},
                  remaining=["Choose and version a documented torque/power curve and shaft/prop inertia estimate.",
                             "Integrate off/prime/crank/run/stop and RPM in solver-owned state; retain bounded overspeed faults.",
                             "Use RPM, density and axial inflow for propeller load/thrust, including start, coast and adverse inflow.",
                             "Submit thrust offset, shaft reaction and applicable rotor momentum with the one SI wrench owner.",
                             "Define ordinary coast-down separately from neutral-reset/recovery semantics and update live propeller hazard interlocks.",
                             "Publish completed engine state; replace visual RPM reconstruction and add the actual RPM needle through Blender/Unreal MCP.",
                             "Revalidate native mass/COM/inertia, trim, water handling and flight after the force-model design revision."])
    (args.out / "result.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="")
    with (args.out / "powerplant-requirements.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), constrained_layout=True)
    plots = (("current_full_thrust_n", "Current full-throttle thrust", "kN", 1e-3),
             ("ideal_minimum_power_w", "Minimum ideal shaft power required", "kW", 1e-3),
             ("omitted_thrust_pitch_moment_nm", "Thrust-position pitch moment omitted", "kN m", 1e-3),
             ("ideal_minimum_shaft_torque_nm", "Minimum shaft torque at 1,900 RPM", "kN m", 1e-3))
    for ax, (key, title, unit, scale) in zip(axes.flat, plots):
        ax.plot([r["speed_mps"] for r in rows], [r[key]*scale for r in rows], "o-", color="#147d92")
        ax.set(title=title, xlabel="Forward speed (m/s)", ylabel=unit); ax.grid(alpha=.2)
    fig.suptitle("Powerplant preflight â€” calculations from saved Unreal values\nIdeal lower bounds and assumed box COM; not simulated aircraft performance", fontsize=12)
    fig.savefig(args.out / "powerplant-requirements.png", dpi=150); plt.close(fig)
    print(json.dumps({"result": report["result"], "static_minimum_power_kw": static["ideal_minimum_power_w"] / 1000,
                      "static_omitted_pitch_knm": static["omitted_thrust_pitch_moment_nm"] / 1000,
                      "native_gameplay_or_engine_pass": False}))


if __name__ == "__main__":
    main()
