"""Practice machines, the engine (content: range_machines.py). Pure functions on a small state dict; Range.py stores it.

    phases: brief -> inspect -> repair -> done
The page never gets a verdict before the learner hands in the findings, and never gets the check rules at all.
"""
from . import range_machines as M

NEEDS_PERMISSION = True
IMPACT_MIN = 15


def refs():
    return [m["id"] for m in M.MACHINES]


def free(ref):
    return bool((M.MACHINE_BY_ID.get(ref) or {}).get("free"))


def meta(ref):
    m = M.MACHINE_BY_ID.get(ref)
    return None if m is None else {"id": ref, "title": m["title"], "org": m["company"], "line": m["line"], "minutes": m["minutes"],
                                   "level": m["level"], "module": m["module"]}


def start(ref):
    m = M.MACHINE_BY_ID[ref]
    return {"phase": "brief", "flags": {}, "conf": {s[0]: s[3] for s in m["settings"]}, "tries": 0, "checks": [], "first": None}


def rows_of(m):
    return {r[0]: r for p in m["panels"] for r in p[3]}


def judge(m, flags):
    """What the learner's flagged rows are worth: findings with a found mark, and the rows that were no findings."""
    found, wrong = [], []
    for f in m["findings"]:
        hit = [r for r in f["rows"] if r in flags]
        mine = flags[hit[0]] if hit else None
        found.append({"id": f["id"], "title": f["title"], "found": bool(hit), "sev": f["sev"], "my_sev": mine["sev"] if mine else "",
                      "my_note": mine["note"] if mine else "", "why": f["why"], "cause": f["cause"], "detect": f["detect"],
                      "rows": [rows_of(m)[r][1] for r in f["rows"]]})
    for r in flags:
        if r in m["off"]:
            wrong.append({"row": rows_of(m)[r][1], "kind": "Out of scope", "why": m["off"][r]})
        elif r in m["fine"]:
            wrong.append({"row": rows_of(m)[r][1], "kind": "Works as intended", "why": m["fine"][r]})
    return found, wrong


def recheck(m, conf):
    out = []
    for cid, kind, fid, question, need, good, bad in m["checks"]:
        ok = all(conf.get(k) in v for k, v in need.items())
        out.append({"id": cid, "kind": kind, "finding": fid, "q": question, "ok": ok, "text": good if ok else bad})
    return out


def score(m, s):
    found, wrong = judge(m, s["flags"])
    part = 60.0 * len([f for f in found if f["found"]]) / len(found) - 5 * len(wrong)
    return int(round(max(0, part) + 40.0 * (s["first"] or 0)))


def report(m, s):
    found, wrong = judge(m, s["flags"])
    labels = {k: dict(o) for k, _l, o, _s in m["settings"]}
    out = ["# Practice report: " + m["title"], "",
           "Practice only. %s is an invented organisation and nothing real was tested." % m["company"], "",
           "- Permission given by: " + m["by"], "- Window: " + m["window"], "- In scope: " + "; ".join(m["inside"]),
           "- Out of scope: " + "; ".join(m["outside"]), "", "## Findings", ""]
    for f in found:
        out += ["### %s (%s)" % (f["title"], f["sev"]), "", "- Evidence: " + "; ".join(f["rows"]), "- Impact: " + (f["my_note"] or f["why"]),
                "- Cause: " + f["cause"], "- How to notice it next time: " + f["detect"],
                "- Found by me: " + ("yes" if f["found"] else "no, added after the hand-in"), ""]
    out += ["## Repairs", ""] + ["- %s: %s" % (l, labels[k][s["conf"][k]]) for k, l, _o, _st in m["settings"]]
    out += ["", "## Re-check", ""] + ["- %s %s %s" % ("PASS" if c["ok"] else "OPEN", c["q"], c["text"]) for c in s["checks"]]
    return "\n".join(out) + "\n"


def view(ref, s):
    m = M.MACHINE_BY_ID[ref]
    v = dict(meta(ref), phase=s["phase"], brief=m["brief"], by=m["by"], window=m["window"], inside=m["inside"], outside=m["outside"],
             severities=M.SEVERITIES, count=len(m["findings"]))
    if s["phase"] == "brief":
        return v
    v["panels"] = [{"id": p[0], "title": p[1], "intro": p[2], "rows": [{"id": r[0], "line": r[1], "detail": r[2]} for r in p[3]]} for p in m["panels"]]
    v["flags"] = s["flags"]
    if s["phase"] == "inspect":
        return v
    v["found"], v["wrong"] = judge(m, s["flags"])
    v["settings"] = [{"key": k, "label": l, "options": [{"v": a, "t": b} for a, b in o], "value": s["conf"][k]} for k, l, o, _st in m["settings"]]
    v["checks"], v["tries"] = s["checks"], s["tries"]
    if s["phase"] == "done":
        v["score"], v["report"], v["first"] = score(m, s), report(m, s), int(round(100 * (s["first"] or 0)))
    return v


def act(ref, s, action, d):
    m = M.MACHINE_BY_ID[ref]
    if action == "open" and s["phase"] == "brief":
        s["phase"] = "inspect"
    elif action == "flag" and s["phase"] == "inspect":
        if d.get("row") not in rows_of(m):
            return "That line isn't on this machine."
        note = str(d.get("note") or "").strip()[:600]
        if d.get("sev") not in M.SEVERITIES:
            return "Choose how serious it is."
        if len(note) < IMPACT_MIN:
            return "Say in a sentence what could happen because of it."
        s["flags"] = dict(s["flags"], **{d["row"]: {"sev": d["sev"], "note": note}})
    elif action == "unflag" and s["phase"] == "inspect":
        s["flags"] = {k: v for k, v in s["flags"].items() if k != d.get("row")}
    elif action == "hand_in" and s["phase"] == "inspect":
        if not s["flags"]:
            return "Write at least one finding first."
        s["phase"] = "repair"
    elif action == "recheck" and s["phase"] in ("repair", "done"):
        conf = dict(s["conf"])
        for k, _l, options, _st in m["settings"]:
            v = (d.get("conf") or {}).get(k)
            if v in [o[0] for o in options]:
                conf[k] = v
        s["conf"], s["checks"], s["tries"] = conf, recheck(m, conf), s["tries"] + 1
        if s["first"] is None:
            s["first"] = len([c for c in s["checks"] if c["ok"]]) / float(len(s["checks"]))
        s["phase"] = "done" if s["phase"] == "done" or all(c["ok"] for c in s["checks"]) else "repair"
        s["done"], s["score"] = s["phase"] == "done", score(m, s)
    else:
        return "That step isn't open right now."
    return None


def problems():
    """Content check, used by the tests: every reference exists, and every machine can be repaired completely."""
    bad = []
    for m in M.MACHINES:
        rows, keys = set(rows_of(m)), {s[0]: [o[0] for o in s[2]] for s in m["settings"]}
        used = [r for f in m["findings"] for r in f["rows"]]
        seen = set(used) | set(m["fine"]) | set(m["off"])
        if seen != rows:
            bad.append("%s: rows without a verdict or unknown: %s" % (m["id"], seen ^ rows))
        if (set(used) & set(m["fine"])) or (set(used) & set(m["off"])) or (set(m["fine"]) & set(m["off"])):
            bad.append(m["id"] + ": a row has two verdicts")
        best = {k: set(v) for k, v in keys.items()}
        for c in m["checks"]:
            for k, good in c[4].items():
                if k not in keys or [g for g in good if g not in keys[k]]:
                    bad.append("%s %s: unknown setting %s" % (m["id"], c[0], k))
                else:
                    best[k] &= set(good)
        if [k for k, v in best.items() if not v]:
            bad.append("%s: cannot be repaired: %s" % (m["id"], best))
        if {c[2] for c in m["checks"] if c[1] == "close"} != {f["id"] for f in m["findings"]}:
            bad.append(m["id"] + ": a finding has no check")
        start_open = [c for c in recheck(m, {s[0]: s[3] for s in m["settings"]}) if c["kind"] == "close" and c["ok"]]
        if start_open or not all(s[3] in keys[s[0]] for s in m["settings"]):
            bad.append("%s: closed before any repair: %s" % (m["id"], start_open))
    return bad
