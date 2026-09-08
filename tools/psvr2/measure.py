"""Read SteamVR compositor timings as a background client; never submits frames.

Requires openvr==2.12.1401. Results describe the observed scene only, not a route pass.
"""
import argparse
import ctypes
import datetime
import json
import math
from pathlib import Path
import statistics
import time

import openvr


def plain(struct):
    return {name: getattr(struct, name) for name, _ in struct._fields_
            if isinstance(getattr(struct, name), (int, float, bool))}


def distribution(values):
    values = sorted(v for v in values if math.isfinite(v) and v >= 0)
    if not values:
        return None
    return {"median": statistics.median(values),
            "p95": values[min(len(values)-1, math.ceil(.95*len(values))-1)],
            "max": max(values)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seconds", type=float, default=20)
    args = parser.parse_args()
    if not 1 <= args.seconds <= 60:
        parser.error("seconds must be between 1 and 60")
    if args.output.exists():
        parser.error("output already exists; choose a new evidence filename")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    openvr.init(openvr.VRApplication_Background)
    try:
        compositor, system = openvr.VRCompositor(), openvr.VRSystem()
        pid = compositor.getCurrentSceneFocusProcess()
        app = openvr.VRApplications().getApplicationKeyByProcessId(pid)
        if app != "system.generated.openxr.seaplanevr.seaplanevr.exe":
            raise RuntimeError(f"Expected SeaplaneVR scene, got {app!r}")
        hz = system.getFloatTrackedDeviceProperty(0, openvr.Prop_DisplayFrequency_Float)
        stats_before = plain(compositor.getCumulativeStats(ctypes.sizeof(openvr.Compositor_CumulativeStats)))
        rows, status = {}, []
        timings = (openvr.Compositor_FrameTiming * 64)()
        timings[0].m_nSize = ctypes.sizeof(openvr.Compositor_FrameTiming)
        count, timings = compositor.getFrameTimings(timings)
        initial_index = max((t.m_nFrameIndex for t in timings[:count]), default=0)
        started = time.monotonic()
        while time.monotonic() - started < args.seconds:
            if compositor.getCurrentSceneFocusProcess() != pid:
                raise RuntimeError("Scene process changed during measurement")
            count, timings = compositor.getFrameTimings(timings)
            for frame in timings[:count]:
                if frame.m_nFrameIndex > initial_index:
                    row = plain(frame)
                    row["hmd_pose_valid"] = bool(frame.m_HmdPose.bPoseIsValid)
                    rows[frame.m_nFrameIndex] = row
            status.append({"elapsed_s": time.monotonic()-started,
                           "hmd_activity": system.getTrackedDeviceActivityLevel(0),
                           "dashboard_visible": bool(openvr.VROverlay().isDashboardVisible()),
                           "last_frame_renderer": compositor.getLastFrameRenderer()})
            time.sleep(.1)
        elapsed = time.monotonic()-started
        stats_after = plain(compositor.getCumulativeStats(ctypes.sizeof(openvr.Compositor_CumulativeStats)))
        frames = list(rows.values())
        summary = {"scene_app": app, "scene_pid": pid, "refresh_hz": hz,
                   "elapsed_s": elapsed, "unique_frame_records": len(frames),
                   "motion_smoothing_setting": bool(openvr.VRSettings().getBool("steamvr", "motionSmoothing")),
                   "motion_smoothing_enabled_for_app": bool(compositor.isMotionSmoothingEnabled()),
                   "app_gpu_ms": distribution([f["m_flTotalRenderGpuMs"] for f in frames]),
                   "compositor_gpu_ms": distribution([f["m_flCompositorRenderGpuMs"] for f in frames]),
                   "client_interval_ms": distribution([f["m_flClientFrameIntervalMs"] for f in frames]),
                   "all_samples_hmd_active": all(s["hmd_activity"] == openvr.k_EDeviceActivityLevel_UserInteraction for s in status),
                   "any_dashboard_visible": any(s["dashboard_visible"] for s in status),
                   "whole_route_accepted": False}
        result = {"schema_version": 1, "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  "summary": summary, "stats_before": stats_before, "stats_after": stats_after,
                  "stats_delta": {k: stats_after[k]-v for k, v in stats_before.items() if k != "m_nPid"},
                  "status_samples": status, "frames": frames}
        args.output.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(json.dumps(summary))
    finally:
        openvr.shutdown()


if __name__ == "__main__":
    main()
