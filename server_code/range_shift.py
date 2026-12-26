"""Alert desk shift: a simulated clock, invented alerts, and a debrief. Engine and content.

    ref "a1", "a2"            two 30-minute shifts, free
    ref "long-1" .. "long-6"  60-minute shifts with 22 alerts (paid)
The same ref always gives the same shift (seeded). Looking something up costs simulated minutes, as it does in real life.
Verdicts are only in the debrief. All people, computers and addresses are invented (documentation address ranges).
"""
import typing
import random

NEEDS_PERMISSION = False
SHIFTS: typing.Any = {"a1": {"title": "Tuesday, early desk", "minutes": 30, "alerts": 10, "chains": 1, "singles": 1, "free": True, "at": 8 * 60},
          "a2": {"title": "Thursday, after lunch", "minutes": 30, "alerts": 10, "chains": 1, "singles": 1, "free": True, "at": 13 * 60}}
for _i, (_t, _at) in enumerate([("Monday after a holiday", 480), ("Month-end evening", 1080), ("Night desk", 120), ("Release day", 600),
                                ("Quiet Sunday", 720), ("The day the auditor came", 540)]):
    SHIFTS["long-%d" % (_i + 1)] = {"title": _t, "minutes": 60, "alerts": 22, "chains": 2, "singles": 2, "free": False, "at": _at}
COST = {"look": 1, "close": 1, "escalate": 2, "wait": 0}
LOOKS = [("who", "Person"), ("host", "Computer"), ("past", "Last 30 days"), ("plan", "Change calendar")]
REASONS = [("planned", "Planned work"), ("person", "Normal for this person"), ("noise", "Known tool or noisy rule")]
NAMES = ["r.adeyemi", "m.lindqvist", "t.osei", "p.novak", "h.tanaka", "c.duarte", "s.byrne", "l.keller", "a.rahmani", "j.whitlock", "e.sorli", "n.petrou"]
HOSTS = ["LAP-114", "LAP-127", "LAP-139", "LAP-152", "LAP-160", "LAP-171", "LAP-188", "LAP-193", "LAP-205", "LAP-217"]
SERVERS = ["SRV-FILES", "SRV-MAIL2", "SRV-PRINT", "SRV-ERP", "SRV-WEB1", "SRV-REPORT"]

# title, severity shown, line, who, host, past, plan, reason, why
HARMLESS: typing.Any = [
    ("Many failed sign-ins, one account", "High", "{u}: 14 failed sign-ins in 6 minutes on {h}", "Back today from two weeks of holiday.", "Own laptop, in the office.", "Password changed the day before the holiday.", "Nothing planned.", "person", "One person, their own laptop, and a password changed just before a holiday. A call confirms it."),
    ("New service installed on a server", "High", "{s}: service 'BackupAgent' installed by adm-lindqvist", "adm-lindqvist is the server administrator.", "Listed for a new backup program.", "Same service was installed on two other servers this week.", "Change 4471: backup agent roll-out, today, {s}.", "planned", "The change calendar names the server, the day and the program."),
    ("Port scan inside the network", "Medium", "{s} contacted 1,400 ports on 60 computers", "Runs under svc-scan, the vulnerability scanner.", "This is the scanner's own server.", "Same pattern every week at this hour.", "Weekly scan, every week, this time slot.", "noise", "Your own scanner, on schedule. Ask for an exception for exactly this source."),
    ("Sign-in from another country", "Medium", "{u}: sign-in from Portugal, second step confirmed", "Sales. Calendar says: Lisbon fair, three days.", "Company laptop, disk encrypted.", "Sign-ins from Spain and France in the last month.", "Nothing planned.", "person", "Travel fits the calendar, the laptop is the company's and the second step was confirmed."),
    ("Large upload to cloud storage", "Medium", "{h} sent 6 GB to the company's own file service", "Works in the video team.", "Desktop in the media room.", "Uploads of 4 to 9 GB every week.", "Nothing planned.", "person", "The destination is the company's own service and the size is normal for this team."),
    ("Script interpreter started by a schedule", "Low", "{s}: scheduled task 'nightly-report' started a script", "Runs as svc-report.", "Report server.", "The same file, with the same fingerprint, for 400 days.", "Nothing planned.", "noise", "Nothing about it has changed in more than a year. The rule should know this file."),
    ("User added to a group", "Medium", "{u} added to 'Finance read' by the help desk", "New in accounting since Monday.", "New laptop from the store room.", "Account made five days ago.", "Ticket 8812: new starter in accounting, finance folders.", "planned", "A ticket asks for exactly this group for exactly this person."),
    ("Antivirus removed a file", "Low", "{h}: test file removed from Downloads", "Works in IT training.", "Used for classes.", "Same test file every first week of the month.", "Nothing planned.", "person", "The harmless test file used to show that the antivirus works."),
    ("Mail rule created", "Low", "{u}: rule moves 'newsletter' to a folder", "Marketing.", "Own laptop, in the office.", "Has six similar rules.", "Nothing planned.", "person", "The rule stays inside the mailbox and hides nothing important."),
    ("Computer without contact", "Low", "{h} silent for 9 days", "Assigned to {u}, on parental leave.", "Last seen in the office.", "No alerts before.", "Nothing planned.", "person", "The laptop is in a drawer with its owner on leave."),
    ("Certificate warning", "Low", "Certificate of {s} ends in 21 days", "Owned by the web team.", "Public web server.", "Renewed by itself three times.", "Renewal is automatic, 14 days before the end.", "noise", "It renews in a week by itself. Check that it did."),
    ("Remote support tool started", "High", "{h}: remote support program running", "Called the help desk 10 minutes ago.", "The program is the one the help desk uses.", "Used twice this month on this laptop.", "Ticket 8820: printer trouble, help desk connected.", "planned", "Approved tool, open ticket, matching time. If one of the three were missing, this would be an incident."),
    ("Many files changed", "High", "{s}: 11,000 files renamed in 20 minutes by svc-archive", "Service account of the archive.", "File server.", "Happens at each quarter's end.", "Change 4480: quarter archive, today, by svc-archive.", "planned", "It looks like ransomware, so it deserved a look. The calendar names the account, the server and the day."),
    ("Impossible travel", "Medium", "{u}: Riga at 08:02, Frankfurt at 08:05", "Works in Riga.", "Phone and laptop, both known.", "The phone company's traffic often comes out in Frankfurt.", "Nothing planned.", "noise", "The phone's connection leaves through another city. Both devices are known."),
    ("Password reset by the help desk", "Low", "{u}: password reset, called back on the number in the directory", "Warehouse, shift work.", "Shared terminal.", "One reset last year.", "Ticket 8831: forgotten password.", "planned", "A ticket and a call back to a known number: the process worked."),
    ("Printer talks to the internet", "Low", "{s}: hourly contact to the maker's address", "No person involved.", "Print server.", "Every hour since it was installed.", "Nothing planned.", "noise", "The printer orders its own ink. Harmless, and worth switching off one day."),
    ("Administrator sign-in at night", "Medium", "adm-osei signed in on {s} at 23:10 yesterday", "On call this week.", "Known admin computer.", "Works late on update nights.", "Change 4468: updates on {s}, yesterday 23:00.", "planned", "On call, on the admin computer, inside the update window."),
    ("Unknown USB device", "Low", "{h}: new USB storage connected", "Photographer for the staff magazine.", "Media laptop with an exception for storage.", "A new card almost every week.", "Nothing planned.", "person", "This laptop has a written exception for camera cards."),
]
# singles: one real alert each. title, severity, line, who, host, past, plan, why
SINGLES: typing.Any = [
    ("Shadow copies deleted", "High", "{s}: all restore points deleted by {u}", "Works in purchasing. No administrator.", "File server. {u} has never signed in here.", "Nothing like it.", "Nothing planned.", "Nobody in purchasing deletes a server's restore points. It is one of the last steps before files are encrypted. Isolate first, ask later."),
    ("Mail forwarded outside", "Low", "{u}: rule forwards mail with 'invoice' to an outside address and deletes it", "Accounts payable.", "Rule made from a browser never seen before.", "No rules until today.", "Nothing planned.", "Low on the label, high in truth: someone is reading invoices to change bank details later."),
    ("Security log cleared", "Medium", "{s}: event 1102, the audit log was cleared by adm-old", "The account belongs to someone who left in spring.", "Report server.", "Last used in spring.", "Nothing planned.", "A leaver's account, used today, to wipe the log. There is no innocent version of this."),
    ("Second step switched off", "Medium", "{u}: second sign-in step removed, new phone added", "Says on the phone: I didn't do that.", "Request came from an unknown browser.", "Same phone for three years.", "Nothing planned.", "The person denies it. Somebody else now has the account and its second step."),
]
# chains: the same person or computer over three alerts. title, chain story, [(title, sev, line, who, host, past, plan)]
CHAINS: typing.Any = [
    ("A password became a foothold", "Guesses against many accounts, one hit, then a new way back in. Each line alone looks small.", [
        ("A few failed sign-ins, many accounts", "Low", "31 accounts, 2 failed tries each, all from 203.0.113.58", "31 different people in 8 teams.", "Outside address, no company computer.", "Never seen before.", "Nothing planned."),
        ("Successful sign-in, new address", "Low", "{u}: success from 203.0.113.58, password only", "{u} says: I'm in a meeting.", "Unknown browser.", "Always signs in from the office.", "Nothing planned."),
        ("New app connected to a mailbox", "Medium", "{u}: gave 'Mail Sync Plus' permission to read all mail", "Still in the meeting.", "Same unknown browser.", "No connected apps before.", "Nothing planned.")]),
    ("One laptop, then the server", "A document, a tool that opens the door from inside, then a server. The computer is the thread.", [
        ("Office program started a script", "Medium", "{h}: a document opened by {u} started a script interpreter", "Opened an 'updated price list' from a new sender.", "Ordinary office laptop.", "Never happened on this laptop.", "Nothing planned."),
        ("Regular contact to a new address", "Low", "{h}: a short contact every 60 seconds to 198.51.100.77", "{u} is at lunch.", "Started 4 minutes after the document.", "Address never seen in the company.", "Nothing planned."),
        ("Sign-in on a server from a laptop", "Medium", "{s}: network sign-in from {h} with a local administrator account", "{u} has no work on servers.", "{h} again.", "No laptop signs in here this way.", "Nothing planned.")]),
    ("The helpful caller", "Someone talked the help desk into a reset and is now settling in.", [
        ("Password reset by the help desk", "Low", "{u}: password and second step reset after a phone call", "The note says: caller was in a hurry, no call back.", "Call from a hidden number.", "No reset in four years.", "No ticket with this name."),
        ("Sign-in from a new device", "Low", "{u}: first sign-in from an unknown computer, second step confirmed", "Shift starts in five hours.", "Not a company computer.", "One laptop, always the same.", "Nothing planned."),
        ("Many files opened", "Medium", "{u} opened 900 files on {s} in 10 minutes", "Usually opens 20 a day.", "Same unknown computer.", "Never more than 60 in a day.", "Nothing planned.")]),
    ("An old account wakes up", "A forgotten account signs in, gets more rights, then makes itself comfortable.", [
        ("Sign-in after a long silence", "Low", "{u}-ext: first sign-in in 210 days", "Contractor. The contract ended last year.", "Remote access gateway.", "Silent for 210 days.", "Nothing planned."),
        ("Member added to a powerful group", "High", "{u}-ext added to 'Server Admins'", "Added by the same account's own session.", "{s}.", "The group hasn't changed this year.", "No change with this group."),
        ("New scheduled task", "Low", "{s}: task 'SystemUpdateCheck' created by {u}-ext", "Contract ended last year.", "The task runs a file from a user's folder.", "No such task on any other server.", "Nothing planned.")]),
]


def refs():
    return list(SHIFTS)


def free(ref):
    return bool((SHIFTS.get(ref) or {}).get("free"))


def meta(ref):
    x = SHIFTS.get(ref)
    return None if x is None else {"id": ref, "title": x["title"], "minutes": x["minutes"] // 2, "sim": x["minutes"], "alerts": x["alerts"],
                                   "line": "%d simulated minutes, %d alerts" % (x["minutes"], x["alerts"])}


def alerts_of(ref):
    """The shift's alerts in order of arrival. Same ref, same list."""
    x, rnd = SHIFTS[ref], random.Random("shift:" + ref)
    names, hosts = NAMES[:], HOSTS[:]
    rnd.shuffle(names)
    rnd.shuffle(hosts)
    out = []

    def add(t, at, real, reason, why, chain, u, h, s):
        f = {"u": u, "h": h, "s": s}
        title, sev, line, who, host, past, plan = [p.format(**f) for p in t]
        out.append({"at": at, "title": title, "sev": sev, "line": line, "who": who, "host": host, "past": past, "plan": plan, "real": real,
                    "reason": reason, "why": why.format(**f), "chain": chain})

    n_real = 0
    chains = rnd.sample(CHAINS, x["chains"])
    for i, (title, story, steps) in enumerate(chains):
        u, h, s = names.pop(), hosts.pop(), rnd.choice(SERVERS)
        begin, gap = 3 + i * (x["minutes"] // 2), x["minutes"] // (3 if x["chains"] == 1 else 6)
        for k, step in enumerate(steps):
            add(step, min(x["minutes"] - 6, begin + k * gap), True, "", story, title, u, h, s)
            n_real += 1
    for i, t in enumerate(rnd.sample(SINGLES, x["singles"])):
        add(t[:7], rnd.randint(8, x["minutes"] - 8), True, "", t[7], "", names.pop(), hosts.pop(), rnd.choice(SERVERS))
        n_real += 1
    picks = rnd.sample(HARMLESS, x["alerts"] - n_real)
    for i, t in enumerate(picks):
        at = 0 if i < 2 else rnd.randint(1, x["minutes"] - 6)
        add(t[:7], at, False, t[7], t[8], "", names[i % len(names)], hosts[i % len(hosts)], rnd.choice(SERVERS))
    out.sort(key=lambda a: (a["at"], a["title"]))
    for i, a in enumerate(out):
        a["id"] = "n%d" % (i + 1)
    return out


def start(ref):
    return {"clock": 0, "acts": {}, "looks": {}}


def clock_text(ref, minute):
    t = (SHIFTS[ref]["at"] + int(minute)) % 1440
    return "%02d:%02d" % (t // 60, t % 60)


def debrief(ref, s):
    al, x = alerts_of(ref), SHIFTS[ref]
    rows, late = [], []
    for a in al:
        m = s["acts"].get(a["id"])
        if a["real"]:
            res = "caught" if m and m["do"] == "escalate" else ("closed" if m else "open")
            if res == "caught":
                late.append(m["at"] - a["at"])
        else:
            res = "false" if m and m["do"] == "escalate" else ("right" if m and m["why"] == a["reason"] else "reason" if m else "open")
        rows.append({"title": a["title"], "line": a["line"], "at": clock_text(ref, a["at"]), "real": a["real"], "result": res, "why": a["why"], "chain": a["chain"],
                     "said": (m or {}).get("note") or dict(REASONS).get((m or {}).get("why"), ""), "looked": len(s["looks"].get(a["id"], []))})
    real = [r for r in rows if r["real"]]
    calm = [r for r in rows if not r["real"]]
    caught = len([r for r in real if r["result"] == "caught"])
    good = len([r for r in calm if r["result"] in ("right", "reason")])
    chains = {}
    for r in real:
        if r["chain"]:
            chains.setdefault(r["chain"], []).append(r["result"] == "caught")
    first = {k: (v.index(True) + 1 if True in v else 0) for k, v in chains.items()}
    sc = 70.0 * caught / len(real) + 30.0 * good / len(calm)
    return {"rows": rows, "caught": caught, "real": len(real), "false": len([r for r in calm if r["result"] == "false"]), "calm": len(calm), "calm_ok": good,
            "open": len([r for r in rows if r["result"] == "open"]), "wait": round(sum(late) / float(len(late)), 1) if late else None,
            "chains": [{"title": k, "caught_at": v, "of": len(chains[k]), "story": [a["why"] for a in al if a["chain"] == k][0]} for k, v in first.items()],
            "score": int(round(sc)), "minutes": x["minutes"]}


def view(ref, s):
    x = SHIFTS[ref]
    v: typing.Any = dict(meta(ref) or {}, clock=clock_text(ref, s["clock"]), left=max(0, x["minutes"] - s["clock"]), cost=COST,
             looks=[{"id": a, "t": b} for a, b in LOOKS], reasons=[{"id": a, "t": b} for a, b in REASONS], done=bool(s.get("done")))
    if s.get("done"):
        v["debrief"] = debrief(ref, s)
        return v
    v["alerts"] = []
    for a in alerts_of(ref):
        if a["at"] <= s["clock"]:
            seen = s["looks"].get(a["id"], [])
            v["alerts"].append({"id": a["id"], "title": a["title"], "sev": a["sev"], "line": a["line"], "at": clock_text(ref, a["at"]),
                                "seen": {k: a[k] for k in seen}, "done": (s["acts"].get(a["id"]) or {}).get("do", "")})
    return v


def act(ref, s, action, d):
    if s.get("done"):
        return "This shift is over."
    x, al = SHIFTS[ref], alerts_of(ref)
    here = {a["id"]: a for a in al if a["at"] <= s["clock"]}
    a: typing.Any = here.get(d.get("id"))
    if action in ("look", "close", "escalate"):
        if a is None:
            return "That alert isn't on your desk."
        if a["id"] in s["acts"]:
            return "You have already handled this one."
    if action == "look":
        seen = s["looks"].get(a["id"], [])
        if d.get("what") not in dict(LOOKS):
            return "Choose what to look up."
        if d["what"] in seen:
            return None
        s["looks"] = dict(s["looks"], **{a["id"]: seen + [d["what"]]})
    elif action == "close":
        if d.get("why") not in dict(REASONS):
            return "Choose a reason. The next person on the desk will read it."
        s["acts"] = dict(s["acts"], **{a["id"]: {"do": "close", "why": d["why"], "at": s["clock"]}})
    elif action == "escalate":
        note = str(d.get("note") or "").strip()[:400]
        if len(note) < 15:
            return "Write one sentence: what you saw, and why it worries you."
        s["acts"] = dict(s["acts"], **{a["id"]: {"do": "escalate", "note": note, "at": s["clock"]}})
    elif action == "wait":
        later = [b["at"] for b in al if b["at"] > s["clock"]]
        s["clock"] = min(later) if later else x["minutes"]
    elif action != "end":
        return "That step isn't open right now."
    s["clock"] = min(x["minutes"], s["clock"] + COST.get(action, 0))
    if action == "end" or s["clock"] >= x["minutes"] or len(s["acts"]) == len(al):
        s["done"], s["score"] = True, debrief(ref, s)["score"]
    return None


def problems():
    bad = []
    for ref, x in SHIFTS.items():
        al = alerts_of(ref)
        if len(al) != x["alerts"] or al != alerts_of(ref) or [a for a in al if a["at"] >= x["minutes"]]:
            bad.append("shift %s: %d alerts" % (ref, len(al)))
        if not any(a["at"] == 0 for a in al):
            bad.append("shift %s starts empty" % ref)
    return bad
