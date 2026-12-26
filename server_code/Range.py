"""Practice: one small server for every exercise (machines, permission lesson, alert desk, office, inbox, logs, stories, route) and the staff kit.

Each exercise is an engine module with the same functions: refs(), free(ref), meta(ref), start(ref), view(ref, state), act(ref, state, action, data)
and problems() for the tests. The state is a small dict. Members' states live in the practice_runs table, visitors' in their server session until
they sign in (claim_practice). The truth stays here: view() decides what the page may see, act() returns an error text or None.
"""
import datetime as dt
import typing

import anvil.server
from anvil.tables import app_tables

from . import common as C
from . import Learning as L
from . import Lifetime
from . import Machines, range_inbox, range_kit, range_logs, range_office, range_permission, range_prove, range_route, range_shift, range_stories

ENGINES: typing.Any = {"machines": Machines, "permission": range_permission, "shift": range_shift, "office": range_office, "inbox": range_inbox,
                       "logs": range_logs, "stories": range_stories, "route": range_route, "prove": range_prove}
XP = {"machines": 40, "permission": 15, "shift": 30, "office": 20, "inbox": 15, "logs": 5, "stories": 5, "route": 20, "prove": 10}
FEATURE = {"machines": "Practice machine", "shift": "Long alert shift", "kit": "Staff training kit"}
SESSION = "practice"


def _paid_for(me):
    """Accounts from before the sale started keep everything that was free then (was_free)."""
    return me is not None and Lifetime.unlocked(me, was_free=True)


def _guest():
    return dict(anvil.server.session.get(SESSION) or {})


def _row(me, kind, ref):
    rows = [r for r in app_tables.practice_runs.search(user=me, kind=kind, ref=ref)]
    return max(rows, key=lambda r: r["created"]) if rows else None


def _load(me, kind, ref):
    if me is None:
        return _guest().get(kind + "/" + ref)
    r = _row(me, kind, ref)
    return dict(r["state"] or {}) if r is not None else None


def _save(me, kind, ref, state, fresh=False):
    if me is None:
        g = _guest()
        g[kind + "/" + ref] = state
        typing.cast(dict, anvil.server.session)[SESSION] = g
        return
    r = None if fresh else _row(me, kind, ref)
    if r is None:
        r = app_tables.practice_runs.add_row(user=me, kind=kind, ref=ref, state=state, score=None, created=C.now(), finished=None, is_demo=False)
    r["state"] = state
    if state.get("done"):
        r["score"] = state.get("score")
        r["finished"] = r["finished"] or C.now()


def _done(me):
    """{"kind/ref": best score} of everything this person has finished."""
    out: dict = {}
    if me is None:
        return {k: int(s.get("score") or 0) for k, s in _guest().items() if s.get("done")}
    for r in app_tables.practice_runs.search(user=me):
        if r["finished"]:
            k = r["kind"] + "/" + r["ref"]
            out[k] = max(out.get(k, 0), int(r["score"] or 0))
    return out


def _lock(me, kind, ref):
    """Why this can't be opened: "" | "permission" (the lesson comes first) | "lifetime"."""
    e = ENGINES[kind]
    if not e.free(ref) and not _paid_for(me):
        if Lifetime.gate_on():
            return "lifetime"
    if e.NEEDS_PERMISSION and "permission/lesson" not in _done(me):
        return "permission"
    return ""


def _find(kind, ref):
    return kind in ENGINES and isinstance(ref, str) and ref in ENGINES[kind].refs()


def _view(me, kind, ref, s):
    v = ENGINES[kind].view(ref, s)
    v.update(kind=kind, ref=ref, signed_in=me is not None)
    return v


@anvil.server.callable
def range_open(kind, ref):
    """The exercise as the page may see it now: the running state, or a new one."""
    if not _find(kind, ref):
        return C.fail("That exercise doesn't exist.")
    me = C.me()
    lock = _lock(me, kind, ref)
    if lock:
        return C.ok(lock=lock, meta=ENGINES[kind].meta(ref), kind=kind, feature=FEATURE.get(kind, ""))
    s = _load(me, kind, ref)
    return C.ok(lock="", view=_view(me, kind, ref, s if s else ENGINES[kind].start(ref)))


@anvil.server.callable
def range_act(kind, ref, action, data=None, client_day=None):
    """One step in an exercise. Reply: {"view"} plus "xp" the first time it is finished."""
    if not _find(kind, ref):
        return C.fail("That exercise doesn't exist.")
    me = C.me()
    if _lock(me, kind, ref):
        return C.fail("This exercise isn't open yet.")
    if C.rate_limited("range", 900, 3600):
        return C.fail("That's a lot of steps in one hour. Take a short break.")
    e = ENGINES[kind]
    s = _load(me, kind, ref)
    if action == "restart":
        s = e.start(ref)
        _save(me, kind, ref, s, fresh=True)
        return C.ok(view=_view(me, kind, ref, s))
    s = s if s else e.start(ref)
    before = bool(s.get("done"))
    first = not before and (kind + "/" + ref) not in _done(me)
    problem = e.act(ref, s, str(action), data if isinstance(data, dict) else {})
    if problem:
        return C.fail(problem)
    _save(me, kind, ref, s)
    gained = 0
    if s.get("done") and first and me is not None:
        gained = XP[kind]
        L.add_xp(me, gained, L.today(client_day))
    return C.ok(view=_view(me, kind, ref, s), xp=gained, finished=bool(s.get("done")) and not before)


@anvil.server.callable(require_user=True)
def claim_practice():
    """After signing in: what this browser finished as a visitor joins the account (only where the account has nothing yet)."""
    return C.ok(claimed=claim(C.require_user()))


def claim(me):
    n = 0
    for key, s in _guest().items():
        kind, ref = key.split("/", 1)
        if _find(kind, ref) and _row(me, kind, ref) is None and (ENGINES[kind].free(ref) or _paid_for(me)):
            _save(me, kind, ref, s, fresh=True)
            n += 1
    if n or _guest():
        typing.cast(dict, anvil.server.session)[SESSION] = {}
    return n


def _cards(me, kind, done):
    e, open_all = ENGINES[kind], not Lifetime.gate_on() or _paid_for(me)
    return [dict(e.meta(r), kind=kind, href="#%s/%s" % (kind, r), best=done.get(kind + "/" + r), paid=not e.free(r), locked=not e.free(r) and not open_all) for r in e.refs()]


def summary(me):
    """Totals and one suggested next step (Home and the practice page)."""
    done = _done(me)
    n = {k: len([1 for d in done if d.startswith(k + "/")]) for k in ENGINES}
    if not n["permission"]:
        step = ("#permission", "Start with permission", "Ten minutes: who may allow a test, what the paper says, and six cases to decide. Then the practice machines open.")
    elif not n["machines"]:
        step = ("#machines/shares", "Inspect your first practice machine", "The file server at Larkfield Vets. Read its settings, write what you find, repair it and prove it.")
    elif not n["shift"]:
        step = ("#shift/a1", "Take the early desk", "30 simulated minutes, ten alerts. Close the harmless ones, escalate what is real.")
    elif not n["office"]:
        step = ("#office", "Harden a small office", "3,500 euros and 40 hours for 20 people. Which doors do you close first?")
    else:
        left = [c for c in _cards(me, "machines", done) + _cards(me, "shift", done) if c["best"] is None and not c["locked"]]
        d = range_logs.today_ref()
        step = (left[0]["href"], left[0]["title"], left[0]["line"]) if left else ("#logs/" + d, "Today's log drill", "Two minutes, one log, one question.")
    return {"count": n, "of": {k: len(e.refs()) for k, e in ENGINES.items()}, "total": len(done), "next": {"href": step[0], "title": step[1], "text": step[2]}}


@anvil.server.callable
def practice_hub():
    me = C.me()
    done = _done(me)
    out = {k: _cards(me, k, done) for k in ("machines", "shift", "logs", "inbox")}
    st = range_stories.month_ref()
    return dict(out, summary=summary(me), kit_open=not Lifetime.gate_on() or _paid_for(me), today_log=dict(range_logs.meta(range_logs.today_ref()) or {}, best=done.get("logs/" + range_logs.today_ref())),
                story=range_stories.meta(st), signed_in=me is not None, permission="permission/lesson" in done, office=done.get("office/office"), route=done.get("route/admin"))


@anvil.server.callable
def list_stories():
    done = _done(C.me())
    return {"now": range_stories.month_ref(), "stories": [dict(m, read="stories/" + m["id"] in done) for m in _cards(None, "stories", done)]}


@anvil.server.callable
def office_example():
    """Three finished plans for the picture on the landing page: today, after twelve hours of work, after a month."""
    return {"firm": range_office.FIRM["name"], "plans": range_office.examples()}


@anvil.server.callable
def my_office():
    """The member's own office as it stands (Home); the untouched office when there is none yet."""
    s = _load(C.me(), "office", "office") or {}
    return dict(range_office.result(s.get("plan") or []), mine=bool(s.get("plan")))


# ---- the staff kit: the outline is for everyone, the documents belong to lifetime access
@anvil.server.callable
def kit_outline():
    me = C.me()
    return {"agenda": range_kit.outline(), "sources": [list(s) for s in range_kit.SOURCES], "cards": len(range_kit.CARDS),
            "open": not Lifetime.gate_on() or _paid_for(me), "signed_in": me is not None}


@anvil.server.callable
def kit_build(org="", contact="", date=""):
    me = C.me()
    if Lifetime.gate_on() and not _paid_for(me):
        return C.fail("The full kit is part of lifetime access.")
    try:
        when = dt.date.fromisoformat(str(date or "")[:10])
        day = "%d %s" % (when.day, when.strftime("%B %Y"))
    except ValueError:
        day = ""
    return C.ok(**range_kit.build(C.text(org, 80), C.text(contact, 80), day))
