"""Labs: hands-on simulators that run in the browser (theme/assets/px-labs.js). The server lists them and records runs.

A lab run is saved when the learner reaches the lab's goal (the engine decides; score 0-100). The first completed run
of each lab gives LAB_XP. Labs work for visitors too; only members' runs are saved.
"""
import anvil.server
from anvil.tables import app_tables

from . import common as C
from . import Curriculum as K
from . import Learning as L

LAB_XP = 15

LABS = [
    {"id": "hash", "title": "Crack-time calculator", "module": "fnd-crypto", "fig": "hash", "minutes": 8,
     "blurb": "A million stolen password hashes and an eight-GPU cracking rig. Choose how passwords are stored and what the rules are, and see how long the table survives.",
     "goal": "Make brute force take 100+ years per password and a wordlist run over every account take a year or more."},
    {"id": "scan", "title": "Network recon terminal", "module": "rec-scan", "fig": "scan", "minutes": 12,
     "blurb": "A simulated Nmap terminal and an office network that is supposed to be fully documented. Sweep it, map it, and find the service nobody remembers.",
     "goal": "Find the forgotten service on a non-standard port and identify it with version detection, without leaving the scope."},
    {"id": "sqli", "title": "SQL injection login", "module": "web-sqli", "fig": "sqli", "minutes": 10,
     "blurb": "A dental clinic's staff portal builds its login query from your input. Watch the query change as you type, get in as admin, then switch on the fix.",
     "goal": "Sign in as admin without the password, then show that a parameterized query stops the exact same input."},
    {"id": "xss", "title": "Stored XSS comment box", "module": "web-xss", "fig": "xss", "minutes": 10,
     "blurb": "A patient forum shows every comment to the nurses who moderate it. Prove a script would run in their browsers, then fix the output.",
     "goal": "Make the harmless alert(1) proof run, then show that output encoding neutralises the same input."},
    {"id": "idor", "title": "Broken access control API", "module": "wsa-access", "fig": "idor", "minutes": 8,
     "blurb": "A customer portal's invoice API takes the invoice number from the URL. Find out whether it checks that the invoice is yours.",
     "goal": "Read another customer's invoice, then show that a server-side ownership check returns 404 for the same request."},
    {"id": "jwt", "title": "JWT forgery", "module": "wsa-api", "fig": "jwt", "minutes": 12,
     "blurb": "Decode a JSON Web Token, change your role, and see which server configurations believe you. Then harden the server.",
     "goal": "Reach the admin endpoint with a forged token on the legacy server, then show the hardened server rejects it."},
]
LAB_BY_ID = {x["id"]: x for x in LABS}


def lab_public(x):
    m = K.MODULES.get(x["module"])
    return dict(x, module_title=m["title"] if m else "", track=m["track"] if m else "",
                track_title=K.TRACK_BY_ID[m["track"]]["title"] if m else "")


@anvil.server.callable
def get_labs():
    me = C.me()
    best = {}
    if me is not None:
        for r in app_tables.lab_runs.search(user=me):
            best[r["lab"]] = max(best.get(r["lab"], 0), int(r["score"] or 0))
    out = []
    for x in LABS:
        d = lab_public(x)
        d["best"] = best.get(x["id"]) if me is not None else None
        out.append(d)
    return {"labs": out, "signed_in": me is not None}


@anvil.server.callable
def get_lab(lab_id):
    x = LAB_BY_ID.get(lab_id)
    if x is None:
        return C.fail("That lab doesn't exist.")
    me = C.me()
    d = lab_public(x)
    d["best"] = None
    if me is not None:
        scores = [int(r["score"] or 0) for r in app_tables.lab_runs.search(user=me, lab=lab_id)]
        d["best"] = max(scores) if scores else None
    others = [lab_public(y) for y in LABS if y["id"] != lab_id]
    return C.ok(lab=d, others=others, signed_in=me is not None)


@anvil.server.callable(require_user=True)
def save_lab_run(lab_id, score, detail=None, client_day=None):
    me = C.require_user()
    if lab_id not in LAB_BY_ID:
        return C.fail("That lab doesn't exist.")
    try:
        score = max(0, min(100, int(score)))
    except (TypeError, ValueError):
        return C.fail("The lab score must be a number.")
    if C.rate_limited("lab", 60, 3600):
        return C.fail("That's a lot of lab runs in one hour. Take a short break.")
    clean: dict = {}
    if isinstance(detail, dict):
        for k, v in list(detail.items())[:12]:
            if isinstance(v, (int, float, bool)):
                clean[str(k)[:40]] = v
            elif isinstance(v, str):
                clean[str(k)[:40]] = v[:200]
    first = len(app_tables.lab_runs.search(user=me, lab=lab_id)) == 0
    app_tables.lab_runs.add_row(user=me, lab=lab_id, score=score, detail=clean, created=C.now(), is_demo=False)
    gained = LAB_XP if first else 2
    L.add_xp(me, gained, L.today(client_day))
    return C.ok(first=first, xp_gained=gained, xp=me["xp"])
