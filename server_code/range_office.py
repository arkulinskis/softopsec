"""Small office hardening: the invented 20-person firm Marlowe & Finch, its rooms, and a computed way in.

A simplified model: each edge has a chance that an ordinary intruder gets through, each measure lowers some of them, and
the way to a room is the best product along any path. Prices, hours and chances are invented for practice, chosen so
that the order of the measures follows public advice (CISA, NCSC). It says nothing about a real office.
"""
import typing

NEEDS_PERMISSION = False
BUDGET, HOURS, REACH = 3500, 40, 0.10
FIRM = {"name": "Marlowe & Finch", "what": "20 land surveyors, one office, one server, cloud mail and drones in a cupboard.",
        "by": "The two owners signed the review. It covers their office, their accounts and their server, not the building's landlord."}
ROOMS = [("street", "Outside", "The internet and the pavement"), ("mail", "Mail and cloud accounts", "Every message, every shared link"), ("wifi", "Wi-Fi", "Staff, guests and the coffee machine"),
         ("gate", "Remote access", "The door for working from the field"), ("desks", "Desks", "20 laptops"), ("files", "File server", "Every survey since 2009"),
         ("admin", "Admin account", "The key to all computers"), ("backup", "Backups", "The only way back"), ("money", "Payments", "Invoices and bank details")]
EDGES: typing.Any = {("street", "mail"): 0.85, ("street", "gate"): 0.6, ("street", "wifi"): 0.4, ("mail", "desks"): 0.75, ("mail", "money"): 0.7, ("gate", "desks"): 0.6,
         ("gate", "files"): 0.7, ("wifi", "desks"): 0.5, ("wifi", "files"): 0.5, ("desks", "files"): 0.9, ("desks", "admin"): 0.75, ("desks", "money"): 0.4,
         ("files", "backup"): 0.6, ("admin", "files"): 1.0, ("admin", "backup"): 0.95, ("admin", "money"): 0.5}
# (id, label, euros, hours, what it does, {edge: factor})
MEASURES: typing.Any = [
    ("mfa_mail", "Second sign-in step for mail and cloud", 0, 6, "A stolen password alone no longer opens the mailbox.", {("street", "mail"): 0.25}),
    ("mfa_gate", "Second sign-in step for remote access", 0, 4, "The remote door asks for the person, not only the password.", {("street", "gate"): 0.2}),
    ("updates", "Updates by themselves, everywhere", 0, 5, "Known holes close within days, on laptops, server and gateway.", {("street", "gate"): 0.5, ("mail", "desks"): 0.6, ("wifi", "files"): 0.6}),
    ("local", "No admin rights at the desk, a different local password on each computer", 0, 8, "One infected laptop stays one infected laptop.", {("desks", "admin"): 0.3, ("mail", "desks"): 0.8}),
    ("separate", "Separate account for administration", 0, 3, "The key to everything no longer reads mail.", {("desks", "admin"): 0.4}),
    ("rights", "Folders by team, not for everyone", 0, 10, "Each person reaches the surveys they work on.", {("desks", "files"): 0.45, ("gate", "files"): 0.45, ("wifi", "files"): 0.5}),
    ("copy", "Offline backup with its own account", 900, 6, "One copy that no office account can delete.", {("files", "backup"): 0.05, ("admin", "backup"): 0.05}),
    ("restore", "Restore test, written down", 0, 4, "You know that it works, and how long it takes.", {}),
    ("guest", "Guest Wi-Fi on its own network", 250, 3, "Visitors and the coffee machine see only the internet.", {("wifi", "desks"): 0.15, ("wifi", "files"): 0.1}),
    ("callback", "Call back before changing bank details", 0, 2, "A known number, a second person, every time.", {("mail", "money"): 0.1, ("desks", "money"): 0.3, ("admin", "money"): 0.3}),
    ("edr", "Detection program on every laptop, watched", 1800, 6, "Strange behaviour is stopped, and somebody hears about it.", {("mail", "desks"): 0.5, ("desks", "admin"): 0.5, ("desks", "files"): 0.7}),
    ("filter", "Better mail filter", 500, 3, "Fewer bad messages arrive.", {("street", "mail"): 0.8, ("mail", "desks"): 0.8}),
    ("vault", "Password manager for everyone", 700, 8, "Long, different passwords without a note on the screen.", {("street", "mail"): 0.7, ("street", "gate"): 0.7}),
    ("logs", "Alerts for odd sign-ins", 400, 6, "Shortens the time until someone notices.", {("mail", "desks"): 0.9, ("desks", "admin"): 0.8}),
    ("hour", "One practical hour with the staff", 0, 3, "People know what to report, and to whom.", {("street", "mail"): 0.9, ("mail", "desks"): 0.9}),
    ("disk", "Disk encryption on laptops", 0, 3, "A stolen laptop is a lost laptop, not lost data. It doesn't stop the paths in this model.", {}),
    ("firewall", "A big new firewall", 2400, 8, "It guards the one wall that intruders rarely climb.", {("street", "gate"): 0.85, ("street", "wifi"): 0.95}),
    ("insurance", "Cyber insurance", 1600, 4, "It can pay for help afterwards. It closes no door.", {}),
]
BY_ID: typing.Any = {m[0]: m for m in MEASURES}
EXAMPLES = [("Today", []), ("After twelve hours of work", ["mfa_mail", "mfa_gate", "callback"]),
            ("After a good month", ["mfa_mail", "mfa_gate", "updates", "local", "copy", "restore", "guest", "callback"])]
BEST = 5   # the easiest way in, in percent of "Today", that the best plan inside the budget leaves (tools/testing works it out again)


def clean(plan):
    return [m[0] for m in MEASURES if m[0] in set(p for p in (plan or []) if isinstance(p, str))]


def spent(plan):
    return sum(BY_ID[p][2] for p in plan), sum(BY_ID[p][3] for p in plan)


def edges(plan):
    e = dict(EDGES)
    for p in plan:
        for k, f in BY_ID[p][5].items():
            e[k] = e[k] * f
    return e


def reach(plan):
    """room -> (chance of the best way there, the room before it)."""
    e, best = edges(plan), {"street": (1.0, None)}
    for _ in ROOMS:
        for (a, b), f in e.items():
            if a in best and best[a][0] * f > best.get(b, (0, None))[0] + 1e-12:
                best[b] = (best[a][0] * f, a)
    return best


def risk(plan):
    r = reach(plan)
    return sum(r[k][0] * w for k, w in {"files": 3, "backup": 3, "admin": 2, "money": 2, "desks": 1, "mail": 1}.items())


def days(plan, r):
    """Rough days until the firm works again after a bad week. Simplified on purpose."""
    files, copy = r["files"][0] >= REACH, r["backup"][0] >= REACH
    if not files:
        return 1
    return 24 if copy else 4 if "restore" in plan else 9


def path_to(r, room):
    out = [room]
    while r[out[-1]][1]:
        out.append(r[out[-1]][1])
    return out[::-1]


def result(plan):
    plan = clean(plan)
    r, e = reach(plan), edges(plan)
    names = {k: n for k, n, _t in ROOMS}
    open_rooms = [k for k, _n, _t in ROOMS if k != "street" and r[k][0] >= REACH]
    order = ["backup", "admin", "files", "money", "desks", "mail", "gate", "wifi"]
    far = next((k for k in order if k in open_rooms), "street")
    way = path_to(r, far)
    cost, hours = spent(plan)
    base = risk([])
    return {"plan": plan, "cost": cost, "hours": hours, "over": cost > BUDGET or hours > HOURS, "rooms": [
                {"id": k, "name": n, "text": t, "pct": int(round(100 * r[k][0])), "open": k in open_rooms} for k, n, t in ROOMS if k != "street"],
            "doors": [{"a": a, "b": b, "pct": int(round(100 * f)), "open": f * r[a][0] >= REACH} for (a, b), f in e.items()],
            "way": way, "way_text": [names[k] for k in way], "days": days(plan, r), "left": int(round(100 * risk(plan) / base)), "open": len(open_rooms)}


def refs():
    return ["office"]


def free(ref):
    return True


def meta(ref):
    return {"id": "office", "title": "Small office hardening", "minutes": 15, "line": "20 people, 3,500 euros, 40 hours. Close the doors that matter."} if ref == "office" else None


def start(ref):
    return {"plan": []}


def advice(plan):
    """The next measure worth most, inside what is left."""
    cost, hours = spent(plan)
    now, best = risk(plan), None
    for m in MEASURES:
        if m[0] not in plan and cost + m[2] <= BUDGET and hours + m[3] <= HOURS:
            gain = now - risk(plan + [m[0]])
            if gain > 0.005 and (best is None or gain > best[0]):
                best = (gain, m)
    return None if best is None else {"id": best[1][0], "label": best[1][1], "pct": int(round(100 * best[0] / risk([])))}


def view(ref, s):
    v = result(s["plan"])
    v.update(firm=FIRM, budget=BUDGET, budget_hours=HOURS, best=BEST, done=bool(s.get("done")), hint=advice(v["plan"]) if s.get("hint") else None,
             measures=[{"id": m[0], "label": m[1], "cost": m[2], "hours": m[3], "text": m[4], "on": m[0] in v["plan"]} for m in MEASURES])
    if s.get("done"):
        v["report"] = report(v)
    return v


def report(v):
    out = ["# Hardening plan (practice): " + FIRM["name"], "", "An invented firm and a simplified model. Prices, hours and chances are made up for practice.", "",
           "- Cost: %d of %d euros" % (v["cost"], BUDGET), "- Work: %d of %d hours" % (v["hours"], HOURS), "- Rooms an intruder still reaches: %d of 8" % v["open"],
           "- Days until the firm works again after a bad week: about %d" % v["days"], "", "## Measures", ""]
    out += ["%d. %s. %s (%d euros, %d hours)" % (i + 1, m["label"], m["text"], m["cost"], m["hours"]) for i, m in enumerate([m for m in v["measures"] if m["on"]])]
    return "\n".join(out + ["", "## The way that is left", "", " > ".join(v["way_text"]), ""])


def act(ref, s, action, d):
    if action == "set":
        s["plan"], s["hint"] = clean(d.get("plan")), False
    elif action == "hint":
        s["hint"] = True
    elif action == "finish":
        r = result(s["plan"])
        if r["over"]:
            return "That is more than the firm can spend. Take something out."
        if not s["plan"]:
            return "Choose at least one measure."
        s["done"], s["score"] = True, max(0, min(100, int(round(100.0 * (100 - r["left"]) / (100 - BEST)))))
    else:
        return "That step isn't open right now."
    return None


def examples():
    return [dict(result(p), title=t) for t, p in EXAMPLES]


def problems():
    bad = ["office %s: unknown edge" % m[0] for m in MEASURES if [e for e in m[5] if e not in EDGES]]
    return bad + ["office example over budget: " + t for t, p in EXAMPLES if result(p)["over"]]
