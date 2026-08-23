"""RUN_STATE / ACCEPTANCE / CHANGELOG / NEXT_ACTION maintenance. Host or Blender."""
import os, json, datetime

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
RUN = os.path.join(ROOT, "RUN_STATE.json")
ACC = os.path.join(ROOT, "ACCEPTANCE.json")
NXT = os.path.join(ROOT, "NEXT_ACTION.md")
CHG = os.path.join(ROOT, "reports/CHANGELOG.md")


def _now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def load_run():
    if os.path.exists(RUN):
        return json.load(open(RUN))
    return dict(status="IN_PROGRESS", current_phase="BOOTSTRAP", blender_version="",
                master_file="blender/Island_Master.blend", last_checkpoint="",
                active_seed=74219, completed_phases=[], reference_scores={},
                known_defects=[], next_actions=[], blockers=[],
                last_successful_render="", iteration=0)


def save_run(d):
    d["updated"] = _now()
    json.dump(d, open(RUN, "w"), indent=2)
    return d


def update_run(**kw):
    d = load_run()
    for k, v in kw.items():
        if k in ("completed_phases",) and isinstance(v, str):
            if v not in d["completed_phases"]: d["completed_phases"].append(v)
        else:
            d[k] = v
    return save_run(d)


def load_acc():
    if os.path.exists(ACC): return json.load(open(ACC))
    return {}


def save_acc(d):
    d["_updated"] = _now()
    json.dump(d, open(ACC, "w"), indent=2)
    return d


def set_gate(gate, status, evidence=None, notes=None, criteria=None):
    d = load_acc()
    g = d.get(gate, {})
    g["status"] = status
    if evidence is not None: g["evidence"] = evidence
    if notes is not None: g["notes"] = notes
    if criteria is not None: g["criteria"] = criteria
    g["updated"] = _now()
    d[gate] = g
    return save_acc(d)


def log(msg, phase=""):
    os.makedirs(os.path.dirname(CHG), exist_ok=True)
    head = "" if os.path.exists(CHG) else "# CHANGELOG.md\n\nAppend-only record of every meaningful change.\n\n"
    with open(CHG, "a") as f:
        if head: f.write(head)
        f.write(f"- **{_now()}**{(' [' + phase + ']') if phase else ''} {msg}\n")


def next_action(text):
    open(NXT, "w").write(text)
