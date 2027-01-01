"""Server tests against the strict mock of Anvil (tools/testing/mock).

    python tools/testing/test_server.py          -> prints ALL OK, or the first failure

call(name, ...) runs a server function the way the browser does: by name, with require_user enforced,
and the reply must be JSON (a datetime or a row in a reply fails here, like it would break the page).
Add tests for every new server function: the happy path, bad input, and someone who isn't allowed.
"""
import datetime as dt
import importlib
import json
import os
import pathlib
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
_tmp = pathlib.Path(tempfile.mkdtemp())
shutil.copytree(PROJECT / "server_code", _tmp / "app")
shutil.copy(PROJECT / "client_code" / "redpen.py", _tmp / "app" / "redpen.py")  # a client module the server imports (one package in Anvil)
(_tmp / "app" / "__init__.py").write_text("")
os.environ["ANVIL_APP_YAML"] = str(PROJECT / "anvil.yaml")  # the mock's tables follow the app's own schema
sys.path[:0] = [str(HERE / "mock"), str(_tmp)]
import anvil.server  # noqa: E402
import anvil.users  # noqa: E402
import anvil.secrets  # noqa: E402
anvil.secrets.SECRETS["admin_emails"] = "admin@example.com"  # the App Secret, faked
from anvil.tables import app_tables as T  # noqa: E402

M = {p.stem: importlib.import_module("app." + p.stem) for p in sorted((PROJECT / "server_code").glob("*.py"))}
now = dt.datetime.now(dt.timezone.utc)


def call(name, *args):
    r = anvil.server.call(name, *args)
    json.dumps(r)  # strict: must be JSON-able
    return r


def as_user(row):
    anvil.users.CURRENT[0] = row
    anvil.server.session.use(row.get_id() if row is not None else None)


def denied(name, *args):
    try:
        call(name, *args)
    except anvil.server.PermissionDenied:
        return True
    return False


def ok(r, msg=""):
    assert isinstance(r, dict) and r.get("ok"), (msg, r)
    return r


def bad(r, msg=""):
    assert isinstance(r, dict) and r.get("ok") is False and r.get("error"), (msg, r)
    return r


def person(email, name=None, **kw):
    return T.users.add_row(email=email, enabled=True, signed_up=now, display_name=name, **kw)


# ---------------------------------------------------------------------------------- accounts
admin = person("admin@example.com", "The Admin")
ana = person("a.lima@example.com", "Ana")
bob = person("bob@example.com")

as_user(None)
assert call("get_me") is None
assert denied("update_profile", "X")
as_user(admin)
assert call("get_me")["is_admin"] is True, "ADMIN_EMAILS become admins on first sign-in"
as_user(ana)
me = call("get_me")
assert me["name"] == "Ana" and me["is_admin"] is False
assert ana["last_seen"] is not None
as_user(bob)
assert call("get_me")["name"] == "", "a name is never made from the email address"
bad(call("update_profile", " x "))
assert ok(call("update_profile", "  Bob   Stone "))["me"]["name"] == "Bob Stone"

# ---------------------------------------------------------------------------------- feedback
as_user(None)
bad(call("submit_feedback", "bug", "hi"))
ok(call("submit_feedback", "bug", "The button is broken", "guest@example.com", {"page": "#home", "evil": "x" * 9999}))
fb = T.feedback.search()[0]
assert fb["name"] == "Guest" and fb["email"] == "guest@example.com" and "evil" not in fb["context"] and fb["status"] == "new"
for i in range(4):
    ok(call("submit_feedback", "idea", "Idea number %d" % i))
bad(call("submit_feedback", "idea", "One too many this hour"), "rate limit")
as_user(ana)
ok(call("submit_feedback", "nonsense-kind", "Signed-in feedback"))
assert T.feedback.get(message="Signed-in feedback")["kind"] == "other"
assert denied("list_feedback")
as_user(admin)
lst = call("list_feedback")
assert lst["counts"]["new"] == 6 and len(lst["items"]) == 6
fid = lst["items"][0]["id"]
ok(call("set_feedback_status", fid, "done", "Fixed it"))
assert call("list_feedback", "done")["items"][0]["note"] == "Fixed it"
bad(call("set_feedback_status", fid, "weird"))
bad(call("set_feedback_status", "nope", "done"))
ok(call("delete_feedback", fid))
assert len(call("list_feedback")["items"]) == 5

# ---------------------------------------------------------------------------------- admin
as_user(ana)
for fn, args in [("admin_overview", ()), ("list_users", ()), ("set_admin", (bob.get_id(), True)), ("demo_load", ()), ("demo_remove", ())]:
    assert denied(fn, *args), fn
as_user(admin)
ov = call("admin_overview")
assert ov["users"] == 3 and ov["admins"] == 1 and ov["feedback_new"] == 5 and ov["learners"] == 0
assert len(call("list_users")["users"]) == 3 and len(call("list_users", "bob")["users"]) == 1
ok(call("set_admin", bob.get_id(), True))
assert bob["is_admin"] is True
bad(call("set_admin", admin.get_id(), False), "can't remove your own admin")
ok(call("set_enabled", bob.get_id(), False))
assert bob["enabled"] is False
bad(call("set_enabled", admin.get_id(), False))
ok(call("set_enabled", bob.get_id(), True))
ok(call("set_admin", bob.get_id(), False))
assert bob["is_admin"] is False

# ---------------------------------------------------------------------------------- demo data
K = M["Curriculum"]
as_user(None)
hon = call("get_honour_roll")
assert M["DemoData"].state() == "loaded", "demo loads on first visit"
assert len(hon["items"]) == 5 and all(i["demo"] for i in hon["items"])
as_user(admin)
ok(call("demo_remove"))
assert M["DemoData"].state() == "removed" and not T.users.search(is_demo=True) and not T.credentials.search()
as_user(None)
call("get_honour_roll")
assert M["DemoData"].state() == "removed", "removed demo data doesn't come back by itself"
as_user(admin)
ok(call("demo_load"))
n_creds = len(T.credentials.search())
ok(call("demo_load"))
assert len(T.credentials.search()) == n_creds, "reloading replaces the demo instead of doubling it"
assert call("get_credential", M["DemoData"].FELLOW_CODE)["title"] == "Certified Security Professional"

# ---------------------------------------------------------------------------------- curriculum (public)
assert len(K.TRACKS) == 10 and len(K.MODULES) == 40
for mid, m in K.MODULES.items():
    assert len(m["cards"]) >= 5 and len(m["calls"]) == 3 and len(m["challenge"]["rubric"]) >= 4, mid
    assert all(c in M["content_cases"].CASE_BY_ID for c in m["cases"]), mid
    assert m["fig"] and m["challenge"]["fig"] and len(m["sources"]) >= 2, mid
    assert not m.get("lab") or m["lab"] in M["Labs"].LAB_BY_ID, mid
for t in K.TRACKS:
    assert len(t["capstone"]["rubric"]) >= 4 and t["fig"]
assert len(set(K.CHALLENGES)) == 40 + 10
assert len(K.ITEMS) == sum(len(m["cards"]) + len(m["calls"]) for m in K.MODULES.values())
FIRST_LIB = M["content_library"].RESOURCES[0][0]
# Threat Sense Check: 20 statements, one solid move and one red flag per program
CK = M["Check"]
assert len(CK.ITEM_IDS) == 20 and len(set(CK.ITEM_IDS)) == 20
for t in K.TRACKS:
    mine_items = [K.ITEMS[i] for i in CK.ITEM_IDS if K.ITEMS[i]["track"] == t["id"]]
    assert len(mine_items) == 2 and {bool(i["sound"]) for i in mine_items} == {True, False}, t["id"]
# Report Clinic: the weak drafts grade D, the model answers A or B, every note has a source
RP, SB = importlib.import_module("app.redpen"), M["Studio"]
assert {b["kind"] for b in SB.BRIEFS} == {"finding", "plan"} and len(SB.BRIEF_BY_ID) == len(SB.BRIEFS)
for b in SB.BRIEFS:
    assert b["module"] in K.MODULES, b["id"]
    weak, model = RP.grade(b["kind"], b["start"]), RP.grade(b["kind"], b["model"])
    assert weak["grade"] == "D" and weak["majors"] >= 3, b["id"]
    assert model["grade"] in ("A", "B") and RP.passing(model) and not RP.passing(weak), b["id"]
    for n in weak["notes"] + model["notes"]:
        assert n["source"]["url"].startswith("https://") and n["field_label"], (b["id"], n["id"])
        assert n["module"] is None or n["module"] in K.MODULES, (b["id"], n["module"])
for kind, empty in (("finding", "finding-empty"), ("plan", "plan-empty")):
    for doc in ({}, None, "junk", RP.blank(kind)):
        r = RP.grade(kind, doc)
        assert r["notes"][0]["id"] == empty and r["grade"] == "D" and r["score"] == 0, (kind, doc)
big = RP.clean("finding", {k: "word " * 2000 for k, _l, _h in RP.DOC_FIELDS})
assert set(big) == {k for k, _l, _h in RP.DOC_FIELDS} and all(len(v) <= RP.FIELD_MAX for v in big.values())
assert RP.grade("finding", big)["grade"] != "A"
bigp = RP.clean("plan", {"contain": [{"step": "x" * 999, "owner": 7, "evil": "y"}] * 9, "recover": "nope", "extra": [1]})
assert set(bigp) == {"contain", "eradicate", "recover"} and len(bigp["contain"]) == RP.MAX_CARDS and bigp["recover"] == []
assert len(bigp["contain"][0]["step"]) == RP.CARD_MAX and bigp["contain"][0]["owner"] == "7" and "evil" not in bigp["contain"][0]
wm = SB.BRIEF_BY_ID["portal"]["model"]
assert any(n["id"] == "title-vague" for n in RP.grade("finding", dict(wm, title="Bug in the website"))["notes"])
assert any(n["id"] == "fix-vague" for n in RP.grade("finding", dict(wm, fix="Sanitize your inputs and follow best practices."))["notes"])
assert any(n["id"] == "sev-mismatch" for n in RP.grade("finding", dict(wm, severity="Low. CVSS v4.0 9.3, reachable without an account."))["notes"])
cm = SB.BRIEF_BY_ID["clinic"]["model"]
assert any(n["id"] == "wipe-first" for n in RP.grade("plan", dict(cm, contain=[{"step": "Wipe and reimage every PC", "owner": "Sam", "why": "", "date": "today"}]))["notes"])
md = RP.to_markdown("plan", "Plan", cm, RP.grade("plan", cm), "ask")
assert "## Recover" in md and "Red pen: A" in md and "Report Clinic" in md
# Engagement Day: every pooled challenge exists
for f in M["Loops"].LOOPS.values():
    for _persona, pool in f["rounds"].values():
        assert pool and all(c in K.CHALLENGES for c in pool), pool
# Labs point at real modules that name them
for lab in M["Labs"].LABS:
    assert K.MODULES[lab["module"]].get("lab") == lab["id"], lab["id"]
as_user(None)
cat = call("get_catalog")
assert len(cat["tracks"]) == 10 and "status" not in cat["tracks"][0] and cat["totals"]["items"] == len(K.ITEMS)
tr = ok(call("get_track", "web"))["track"]
assert tr["code"] == "WEB" and len(tr["modules"]) == 4 and "status" not in tr
bad(call("get_track", "nope"))
mod = ok(call("get_module", "web-sqli"))["module"]
assert mod["briefing"] and mod["sources"] and mod["next"]["id"] == "web-xss" and mod["lab"] == "sqli" and mod["reading"] and "status" not in mod
bad(call("get_module", "nope"))
cs = call("get_cases")["cases"]
assert len(cs) >= 20 and any(c["modules"] for c in cs)
assert all(c["sources"] for c in M["content_cases"].CASES)
case = ok(call("get_case", "equifax"))["case"]
assert case["story"] and case["sources"] and case["next"]
bad(call("get_case", "nope"))
for fn, args in [("get_dashboard", ()), ("get_study", ("review",)), ("rate_item", ("fnd-toolkit:c1", True)), ("mark_read", ("fnd-toolkit",)),
                 ("get_challenge", ("ch-fnd-toolkit",)), ("submit_challenge", ("ch-fnd-toolkit", "x" * 50, [True])), ("get_exam", ("core",)),
                 ("submit_exam", ("x", {}, "y", [], True)), ("my_credentials", ()), ("admin_credentials", ()), ("admin_set_revoked", ("x", True)),
                 ("toggle_bookmark", (FIRST_LIB,)), ("save_lab_run", ("sqli", 100)), ("get_plan", ()), ("save_plan", ("new", 5, "pentest")),
                 ("restart_plan", ())]:
    assert denied(fn, *args), fn
nf = call("get_credential", "SOS-NOPE-0000-AAAAAA")
assert nf["found"] is False

# ---------------------------------------------------------------------------------- learning
as_user(ana)
today = dt.date.today().isoformat()
d = call("get_dashboard", today)
assert d["due"] == 0 and d["next"]["id"] == "fnd-toolkit" and d["me"]["rank"]["rank"] == "Script Reader" and len(d["tracks"]) == 10
assert len(d["honour"]) >= 1 and d["case"]["id"]
st = ok(call("get_study", "fnd-toolkit", today))
assert len(st["items"]) == len(K.module_items("fnd-toolkit")) and all(i["box"] is None for i in st["items"])
assert any(i["kind"] == "advice" and "sound" in i for i in st["items"])
bad(call("get_study", "nope"))
bad(call("rate_item", "nope:c1", True))
r1 = ok(call("rate_item", "fnd-toolkit:c1", True, today))
assert r1["box"] == 1 and r1["due"] > today and not r1["module_completed"]
r2 = ok(call("rate_item", "fnd-toolkit:c2", False, today))
assert r2["box"] == 0 and r2["due"] == today
assert ok(call("get_study", "review", today))["items"][0]["id"] == "fnd-toolkit:c2", "a missed card is due today"
ok(call("rate_item", "fnd-toolkit:c1", False, today))
assert T.card_state.get(user=ana, item="fnd-toolkit:c1")["lapses"] == 1
bad(call("mark_read", "nope"))
assert ok(call("mark_read", "fnd-toolkit", today))["first"] is True
assert ok(call("mark_read", "fnd-toolkit", today))["first"] is False
ch = ok(call("get_challenge", "ch-fnd-toolkit"))
assert "model" not in ch["challenge"] and "rubric" not in ch["challenge"] and ch["challenge"]["criteria"] >= 4, "no answers before writing"
assert ch["best"] == 0 and ch["module"]["id"] == "fnd-toolkit"
bad(call("challenge_compare", "ch-fnd-toolkit", "short"))
cmpd = ok(call("challenge_compare", "ch-fnd-toolkit", "I would get the owner's signature and a written scope first."))
assert cmpd["model"] and len(cmpd["rubric"]) == ch["challenge"]["criteria"]
bad(call("get_challenge", "cap-core"), "capstones are only in exams")
bad(call("submit_challenge", "ch-fnd-toolkit", "too short", [True]))
low = ok(call("submit_challenge", "ch-fnd-toolkit", "I would delegate the pricing test and slow down the acquisition.", [True, False, False, False, False], today))
assert low["score"] == 20 and not low["passed"]
hi = ok(call("submit_challenge", "ch-fnd-toolkit", "Pricing test delegated this week; acquisition gets diligence and a board date; commissions wait.", [True, True, True, True, "yes"], today))
assert hi["score"] == 100 and hi["passed"] and not hi["module_completed"], "cards are not all learned yet"
for item in K.module_items("fnd-toolkit"):
    last = ok(call("rate_item", item, True, today))
assert last["module_completed"] and last["module_title"]
assert T.module_progress.get(user=ana, module="fnd-toolkit")["completed_at"] is not None
assert ana["xp"] > 0 and ana["streak"] == 1
assert call("get_me")["xp"] == ana["xp"]
d = call("get_dashboard", today)
assert d["modules_done"] == 1 and d["next"]["id"] == "fnd-net"
assert ok(call("get_module", "fnd-toolkit"))["module"]["status"]["complete"]
assert ok(call("get_track", "fnd"))["track"]["status"]["modules_done"] == 1
assert call("get_dashboard", "1999-01-01")["me"]["xp"] == ana["xp"], "a silly client date falls back to UTC"
as_user(bob)
assert call("get_dashboard", today)["modules_done"] == 0, "progress is per person"

# ---------------------------------------------------------------------------------- exams + credentials
as_user(ana)
locked = ok(call("get_exam", "fnd"))
assert locked["state"] == "locked" and len(locked["missing"]) == 3
bad(call("get_exam", "nope"))
# complete every Foundations module the quick way (read + challenge + learn all)
for mid in K.TRACK_BY_ID["fnd"]["modules"]:
    ok(call("mark_read", mid, today))
    ok(call("submit_challenge", K.MODULES[mid]["challenge"]["id"], "A considered answer that covers the main points well.", [True] * 6, today))
    for item in K.module_items(mid):
        ok(call("rate_item", item, True, today))
ex = ok(call("get_exam", "fnd"))
assert ex["state"] == "ready" and len(ex["items"]) == K.EXAM_ITEMS and "model" not in ex["capstone"] and "rubric" not in ex["capstone"]
assert ok(call("get_exam", "fnd"))["exam_id"] == ex["exam_id"], "an open exam is reused"
ratings = {i["id"]: True for i in ex["items"]}
as_user(bob)
bad(call("submit_exam", ex["exam_id"], ratings, "x" * 100, [True] * 5, True), "someone else's exam")
as_user(ana)
bad(call("submit_exam", ex["exam_id"], ratings, "x" * 100, [True] * 5, False), "honour code")
bad(call("submit_exam", ex["exam_id"], {}, "x" * 100, [True] * 5, True), "every item rated")
bad(call("submit_exam", ex["exam_id"], ratings, "x" * 100, [True] * 5, True), "nothing handed in to compare yet")
bad(call("exam_compare", ex["exam_id"], "short"), "scenario answer")
one = ok(call("exam_compare", ex["exam_id"], "My plan for the first ninety days covers scope, evidence and the people to call. " * 2))
assert one["model"] and one["rubric"] and ok(call("exam_compare", ex["exam_id"], "y" * 200))["answer"] == one["answer"], "the first answer counts"
as_user(bob)
bad(call("exam_compare", ex["exam_id"], "x" * 200), "someone else's exam")
as_user(ana)
half = dict(ratings)
for k in list(half)[:4]:
    half[k] = False
res = ok(call("submit_exam", ex["exam_id"], half, "My plan for the first ninety days covers safety, guidance, the product line and the team." * 2, [True] * 5, True, today))
assert not res["passed"] and res["drill"] == 67 and res["code"] is None
bad(call("submit_exam", ex["exam_id"], ratings, "x" * 100, [True] * 5, True), "already submitted")
assert ok(call("get_exam", "fnd"))["state"] == "cooldown"
assert T.card_state.get(user=ana, item=list(half)[0])["box"] == 0, "missed exam items go back to box 0"
for r in T.exams.search(user=ana):  # pretend the cooldown has passed
    r["finished"] = r["finished"] - dt.timedelta(hours=1)
ex2 = ok(call("get_exam", "fnd"))
assert ex2["state"] == "ready" and ex2["exam_id"] != ex["exam_id"]
ok(call("exam_compare", ex2["exam_id"], "A complete answer to the capstone scenario with priorities and order. " * 2))
res = ok(call("submit_exam", ex2["exam_id"], {i["id"]: True for i in ex2["items"]}, "A complete answer to the capstone scenario with priorities and order." * 2, [True] * 5, True, today))
assert res["passed"] and res["code"].startswith("SOS-FND-") and res["fellow"] is None
assert ok(call("get_exam", "fnd"))["state"] == "certified"
mine = call("my_credentials")
assert len(mine["items"]) == 1 and mine["fellow"]["core"] and not mine["fellow"]["have"]
pub = call("get_credential", res["code"].lower())
assert pub["found"] and pub["holder"] == "Ana" and pub["status"] == "valid" and pub["mine"] and pub["modules"]
assert "email" not in pub
as_user(None)
assert call("get_credential", res["code"])["mine"] is False
# Certified Security Professional: Foundations + five specialist certificates
for track in ("rec", "web", "wsa", "net"):
    Ex = M["Exams"]
    Ex.issue(ana, track, 90)
assert Ex.maybe_fellow(ana) is None, "four specialist certificates are not enough"
Ex.issue(ana, "cld", 90)
assert Ex.maybe_fellow(ana) is not None and K.user_credentials(ana).get("fellow")
assert Ex.maybe_fellow(ana) is None, "only one fellowship"
# honour roll is opt-in
as_user(ana)
assert all(i["name"] != "Ana" for i in call("get_honour_roll")["items"])
me2 = ok(call("update_profile", "Ana Lima", "Backend engineer", True))["me"]
assert me2["title"] == "Backend engineer" and me2["honour_roll"]
assert any(i["name"] == "Ana" for i in call("get_honour_roll")["items"]), "holder name is kept as issued"
# admin: list and revoke
as_user(ana)
assert denied("admin_credentials")
as_user(admin)
lst = call("admin_credentials", "ana")
assert lst["total"] >= 5 and lst["items"][0]["email"] == "a.lima@example.com"
ok(call("admin_set_revoked", res["code"], True))
assert call("get_credential", res["code"])["status"] == "revoked"
bad(call("admin_set_revoked", "nope", True))
ok(call("admin_set_revoked", res["code"], False))
ov = call("admin_overview")
assert ov["credentials"] >= 5 and ov["attempts"] >= 6 and ov["exams"] == 2 and ov["modules_done"] == 4


# ---------------------------------------------------------------------------------- library, labs, plans
LIB = M["content_library"]
assert len(LIB.RESOURCES) >= 60 and len(LIB.RES_BY_ID) == len(LIB.RESOURCES), "resource ids are unique"
assert all(r[3] in LIB.KINDS and r[4] in ("free", "paid") and r[5].startswith("https://") for r in LIB.RESOURCES)
valid_tracks = {t["id"] for t in K.TRACKS} | {"start"}
assert all(set(r[6]) <= valid_tracks for r in LIB.RESOURCES)
for t in K.TRACKS:
    assert any(t["id"] in r[6] for r in LIB.RESOURCES), "every program has reading: " + t["id"]
as_user(None)
lib = call("get_library")
assert lib["items"] and lib["saved"] == [] and not lib["signed_in"] and len(lib["tracks"]) == 10
as_user(ana)
assert ok(call("toggle_bookmark", FIRST_LIB))["saved"] is True
assert call("get_library")["saved"] == [FIRST_LIB]
assert ok(call("toggle_bookmark", FIRST_LIB))["saved"] is False
bad(call("toggle_bookmark", "nope"))
as_user(bob)
assert call("get_library")["saved"] == [], "reading lists are per person"

as_user(None)
labs = call("get_labs")
assert len(labs["labs"]) == 6 and all(x["best"] is None and x["module_title"] for x in labs["labs"])
assert ok(call("get_lab", "sqli"))["lab"]["track"] == "web"
bad(call("get_lab", "nope"))
as_user(ana)
xp0 = ana["xp"]
r = ok(call("save_lab_run", "sqli", 100, {"seq": True, "k": 60, "junk": {"nested": 1}}, today))
assert r["first"] and r["xp_gained"] == M["Labs"].LAB_XP and ana["xp"] == xp0 + M["Labs"].LAB_XP
assert T.lab_runs.search(user=ana)[0]["detail"] == {"seq": True, "k": 60}, "only simple values are kept"
assert ok(call("save_lab_run", "sqli", "250"))["first"] is False
assert max(x["score"] for x in T.lab_runs.search(user=ana)) == 100, "scores are capped at 100"
bad(call("save_lab_run", "nope", 100))
bad(call("save_lab_run", "unit", "lots"))
assert ok(call("get_lab", "sqli"))["lab"]["best"] == 100

as_user(bob)
pl = call("get_plan")
assert pl["plan"] is None and pl["schedule"] is None and len(pl["options"]["backgrounds"]) == 5
bad(call("save_plan", "astronaut", 5, "pentest"))
bad(call("save_plan", "new", 7, "pentest"))
bad(call("save_plan", "new", 5, "fame"))
pl = ok(call("save_plan", "new", 5, "pentest", today))
sch = pl["schedule"]
assert pl["plan"]["goal"] == "pentest" and sch["total_steps"] == 40 + 10 and sch["done_steps"] == 0 and sch["weeks"][0]["current"]
assert sch["weeks"][0]["steps"][0]["id"] == "fnd-toolkit" and sch["next"]["id"] == "fnd-toolkit"
assert all(w["minutes"] <= 5 * 60 or len(w["steps"]) == 1 for w in sch["weeks"]), "weeks fit the hours"
assert sch["warmup"], "warm-up resources for the background"
slow = ok(call("save_plan", "new", 3, "pentest", today))["schedule"]
assert slow["total_weeks"] > sch["total_weeks"], "fewer hours = more weeks"
lead = ok(call("save_plan", "lead", 5, "lead", today))["schedule"]
order = [s["track_id"] for w in lead["weeks"] for s in w["steps"]]
assert order.index("pro") < order.index("net"), "stepping up to lead puts the profession program early"
assert call("get_dashboard", today)["plan"]["week"]["n"] == 1
ok(call("restart_plan", today))
as_user(ana)
assert call("get_dashboard", today)["plan"] is None, "plans are per person"
bad(call("restart_plan", today), "no plan yet")
ok(call("save_plan", "it", 8, "defend", today))
done_plan = call("get_plan")["schedule"]
assert done_plan["done_steps"] >= 5, "progress already made counts (4 modules + the Foundations exam)"

# ---------------------------------------------------------------------------------- Report Clinic (studio docs)
as_user(None)
sb = call("get_studio_briefs")["briefs"]
assert [x["id"] for x in sb] == [b["id"] for b in SB.BRIEFS] and all("model" not in x and x["module_title"] for x in sb)
for fn, args in [("save_studio_doc", (None, "portal", {})), ("list_studio_docs", ()), ("get_studio_doc", ("x",)),
                 ("delete_studio_doc", ("x",))]:
    assert denied(fn, *args), fn
as_user(bob)
assert call("list_studio_docs")["items"] == []
bad(call("save_studio_doc", None, "nope", {}), "unknown brief")
bad(call("save_studio_doc", None, "portal", SB.BRIEF_BY_ID["portal"]["start"]), "the untouched draft")
xp0 = bob["xp"] or 0
weak = dict(SB.BRIEF_BY_ID["portal"]["start"], title="Hello")
r = ok(call("save_studio_doc", None, "portal", weak, "My try", today))
assert r["result"]["grade"] in ("C", "D") and r["xp_gained"] == 0 and r["doc"]["brief_data"]["model"]
did = r["doc"]["id"]
r = ok(call("save_studio_doc", did, "portal", dict(SB.BRIEF_BY_ID["portal"]["model"], evil="x" * 9999), "x" * 500, today))
assert r["doc"]["id"] == did and r["result"]["grade"] in ("A", "B") and r["xp_gained"] == SB.XP_FIRST_B
assert len(r["doc"]["title"]) <= 120 and "evil" not in T.studio_docs.get_by_id(did)["doc"]
assert bob["xp"] == xp0 + SB.XP_FIRST_B
assert ok(call("save_studio_doc", did, "portal", SB.BRIEF_BY_ID["portal"]["model"], None, today))["xp_gained"] == 0, "XP once"
pid = ok(call("save_studio_doc", None, "clinic", SB.BRIEF_BY_ID["clinic"]["model"], "Plan", today))["doc"]["id"]
assert T.studio_docs.get_by_id(pid)["kind"] == "plan"
lst = call("list_studio_docs")["items"]
assert len(lst) == 2 and {x["id"] for x in lst} == {did, pid} and "doc" not in lst[0]
assert ok(call("get_studio_doc", did))["doc"]["doc"]["title"] == SB.BRIEF_BY_ID["portal"]["model"]["title"]
bad(call("get_studio_doc", "nope"))
as_user(ana)
assert call("list_studio_docs")["items"] == [], "docs are per person"
bad(call("get_studio_doc", did), "someone else's doc")
bad(call("delete_studio_doc", did), "someone else's doc")
bad(call("save_studio_doc", did, "portal", SB.BRIEF_BY_ID["portal"]["model"]), "someone else's doc")
as_user(bob)
ok(call("delete_studio_doc", did))
bad(call("get_studio_doc", did))
assert len(call("list_studio_docs")["items"]) == 1

# ---------------------------------------------------------------------------------- practice (Range.py and its engines)
RG = M["Range"]
for e in list(RG.ENGINES.values()) + [M["range_kit"]]:
    assert not e.problems(), e.problems()


def step(kind, ref, action, data=None):
    return ok(call("range_act", kind, ref, action, data, today), (kind, ref, action))


as_user(None)
hub = call("practice_hub")
assert len(hub["machines"]) == 8 and hub["summary"]["next"]["href"] == "#permission" and not any(c["locked"] for c in hub["machines"])
assert ok(call("range_open", "machines", "shares"))["lock"] == "permission", "the lesson comes first"
bad(call("range_act", "machines", "shares", "open"))
bad(call("range_open", "machines", "nope"))
bad(call("range_open", "nope", "x"))
v = ok(call("range_open", "permission", "lesson"))["view"]
assert "why" not in json.dumps(v["cases"]) and "right" not in v["cases"][0]
for i, c in enumerate(M["range_permission"].CASES):
    r = step("permission", "lesson", "answer", {"i": i, "yes": c[1]})
assert r["finished"] and r["view"]["done"] and r["xp"] == 0, "visitors finish it too, without XP"
bad(call("range_act", "permission", "lesson", "answer", {"i": 0, "yes": True}))
v = ok(call("range_open", "machines", "shares"))["view"]
assert "panels" not in v
v = step("machines", "shares", "open")["view"]
flat = json.dumps(v)
assert "findings" not in v and M["range_machines"].MACHINE_BY_ID["shares"]["findings"][0]["why"] not in flat and "settings" not in v, "no verdicts before the hand-in"
bad(call("range_act", "machines", "shares", "flag", {"row": "zz", "sev": "High", "note": "x" * 30}))
bad(call("range_act", "machines", "shares", "flag", {"row": "s1", "sev": "High", "note": "short"}))
bad(call("range_act", "machines", "shares", "hand_in"))
for m in M["range_machines"].MACHINES:   # every machine from start to finish, once perfectly
    step("machines", m["id"], "open") if m["id"] != "shares" else None
    for f in m["findings"]:
        step("machines", m["id"], "flag", {"row": f["rows"][0], "sev": f["sev"], "note": "Someone could read or change everything here."})
    if m["id"] == "shares":
        step("machines", "shares", "flag", {"row": "n1", "sev": "Low", "note": "The archive next door looks open as well."})
    v = step("machines", m["id"], "hand_in")["view"]
    assert all(f["found"] for f in v["found"]) and len(v["wrong"]) == (1 if m["id"] == "shares" else 0)
    r = step("machines", m["id"], "recheck", {"conf": {}})
    assert not r["finished"] and any(not c["ok"] for c in r["view"]["checks"])
    keys = {s[0]: [o[0] for o in s[2]] for s in m["settings"]}
    good = {k: next(o for o in opts if all(o in c[4][k] for c in m["checks"] if k in c[4])) for k, opts in keys.items()}
    r = step("machines", m["id"], "recheck", {"conf": dict(good, evil="x")})
    assert r["finished"] and all(c["ok"] for c in r["view"]["checks"]) and "PASS" in r["view"]["report"] and 60 <= r["view"]["score"] <= 100, m["id"]
assert call("practice_hub")["summary"]["count"]["machines"] == 8
# joining the account
cleo = person("cleo@example.com", "Cleo")
guest = dict(anvil.server.session.get("practice"))
as_user(cleo)
anvil.server.session["practice"] = guest
assert ok(call("claim_practice"))["claimed"] == 9 and call("get_dashboard", today)["practice"]["count"]["machines"] == 8
assert ok(call("claim_practice"))["claimed"] == 0
as_user(ana)
assert call("get_dashboard", today)["practice"]["total"] == 0, "practice is per person"
# alert desk: escalate everything real, close everything harmless
for ref in ("a1", "long-2"):
    al = {a["id"]: a for a in M["range_shift"].alerts_of(ref)}
    v = ok(call("range_open", "shift", ref))["view"]
    assert v["alerts"] and all("real" not in a and "why" not in a for a in v["alerts"])
    bad(call("range_act", "shift", ref, "close", {"id": "n%d" % len(al), "why": "noise"}), "not on the desk yet")
    step("shift", ref, "look", {"id": v["alerts"][0]["id"], "what": "who"})
    r = None
    for _ in range(200):
        v = ok(call("range_open", "shift", ref))["view"]
        if v["done"]:
            break
        todo = [a for a in v["alerts"] if not a["done"]]
        if not todo:
            r = step("shift", ref, "wait")
            continue
        a = al[todo[0]["id"]]
        r = step("shift", ref, "escalate", {"id": a["id"], "note": "This doesn't fit the person or the calendar."}) if a["real"] else step("shift", ref, "close", {"id": a["id"], "why": a["reason"]})
    d = ok(call("range_open", "shift", ref))["view"]["debrief"]
    assert d["score"] >= 60 and d["false"] == 0 and len(d["rows"]) == len(al) and d["chains"], (ref, d["score"])
assert r["finished"] and r["xp"] == RG.XP["shift"]
r = step("shift", "a1", "restart")
assert not r["view"]["done"] and call("practice_hub")["shift"][0]["best"] is not None, "a new try keeps the old result"
# office
O = M["range_office"]
v = ok(call("range_open", "office", "office"))["view"]
assert v["left"] == 100 and v["open"] == 8 and v["way"][-1] == "backup"
assert step("office", "office", "hint")["view"]["hint"]["id"] == "mfa_mail"
bad(call("range_act", "office", "office", "finish"))
step("office", "office", "set", {"plan": [m[0] for m in O.MEASURES] + ["junk", 7]})
bad(call("range_act", "office", "office", "finish"), "over budget")
best = ["mfa_mail", "mfa_gate", "updates", "copy", "guest", "callback", "filter", "vault", "hour"]
step("office", "office", "set", {"plan": best})
r = step("office", "office", "finish")
assert r["view"]["left"] == O.BEST and r["view"]["report"] and call("my_office")["mine"], "BEST matches the best plan"
assert T.practice_runs.search(user=ana, kind="office")[0]["score"] == 100
ex = call("office_example")["plans"]
assert [p["open"] for p in ex] == sorted([p["open"] for p in ex], reverse=True)
# inbox, logs, stories, route
for ref in ("morning", "afternoon"):
    v = ok(call("range_open", "inbox", ref))["view"]
    assert len(v["messages"]) == 10 and not any("clues" in m or "bad" in m for m in v["messages"])
    bad(call("range_act", "inbox", ref, "decide", {"id": v["messages"][0]["id"], "bad": True, "marks": []}))
    for m in v["messages"]:
        t = M["range_inbox"].BY_ID[m["id"]]
        r = step("inbox", ref, "decide", {"id": m["id"], "bad": t[8], "marks": list(t[9]) + ["nope"]})
    assert r["finished"] and r["view"]["right"] == 10 and r["view"]["clues"] == r["view"]["clues_of"]
for d in M["range_logs"].DRILLS:
    v = ok(call("range_open", "logs", d[0]))["view"]
    assert "why" not in v and "right" not in v and sorted(o["i"] for o in v["options"]) == list(range(len(d[5])))
    r = step("logs", d[0], "pick", {"i": d[6]})
    assert r["finished"] and r["view"]["why"]
bad(call("range_act", "logs", "spray", "pick", {"i": 0}))
PV = M["range_prove"]
for lab in PV.LABS:
    assert M["Labs"].LAB_BY_ID[lab]
    v = ok(call("range_open", "prove", lab))["view"]
    assert not any(f["text"] for f in v["fixes"]) and not v["done"]
    bad(call("range_act", "prove", lab, "recheck", {"fixes": ["junk"]}))
    r = step("prove", lab, "recheck", {"fixes": [v["fixes"][-1]["id"]]})
    assert not r["finished"], "one half repair never closes it"
    r = step("prove", lab, "recheck", {"fixes": PV.solution(lab)})
    assert r["finished"] and "Retest note" in r["view"]["note"]
st = call("list_stories")
assert len(st["stories"]) == 12 and st["now"] in [x["id"] for x in st["stories"]]
v = ok(call("range_open", "stories", st["now"]))["view"]
assert "effects" not in v and v["sources"]
assert step("stories", st["now"], "pick", {"i": 1})["view"]["effects"]
v = step("route", "admin", "have", {"ids": ["patch", "backup", "tickets", "junk"]})["view"]
assert len(v["cards"]) == 3 and all(c["outline"] is None for c in v["cards"]) and v["match"][0]["have"] >= 1
bad(call("range_act", "route", "admin", "note", {"id": "patch", "note": "short"}))
for t in ("patch", "backup", "tickets"):
    r = step("route", "admin", "note", {"id": t, "note": "We had 40 servers and one evening, so I started outside."})
assert r["finished"] and r["view"]["sheet"].count("My example") == 3
kit = ok(call("kit_build", "Halden Print", "Tom, extension 40", "2027-01-14"))
assert "Halden Print" in kit["docs"][0]["text"] and "14 January 2027" in kit["docs"][0]["text"] and len(kit["cards"]) == 8
ok(call("kit_build", "", "", "not a date"))
assert call("kit_outline")["open"] is True, "everything is open until the sale starts"
# with the sale on, new accounts meet the lock; accounts from before keep everything
LT = M["Lifetime"]
keep = (LT.gate_on, LT.unlocked)
LT.gate_on = lambda s=None: True
LT.unlocked = lambda user=None, s=None, was_free=False: was_free and user["email"] == "a.lima@example.com"
dan = person("dan@example.com", "Dan")
as_user(dan)
assert ok(call("range_open", "machines", "remote"))["lock"] == "lifetime" and ok(call("range_open", "shift", "long-1"))["lock"] == "lifetime"
bad(call("range_act", "shift", "long-1", "wait"))
bad(call("kit_build", "x", "y", ""))
assert ok(call("range_open", "machines", "shares"))["lock"] == "permission" and [c["locked"] for c in call("practice_hub")["machines"]].count(True) == 5
as_user(ana)
assert ok(call("range_open", "shift", "long-1"))["lock"] == "" and call("kit_outline")["open"]
LT.gate_on, LT.unlocked = keep

# ---------------------------------------------------------------------------------- Privacy & Terms
if "legal_server" in M:
    as_user(ana)
    st = call("legal_state")
    assert st["signedIn"] and st["accepted_version"] is None
    ok(call("legal_accept", st["version"], "signup"))
    assert ana["legal_source"] == "signup" and call("legal_state")["accepted_version"] == st["version"]

# ---------------------------------------------------------------------------------- every callable is covered by a permission check
# A callable that changes data without require_user / a C.require_* check is a security hole. List the public ones here.
PUBLIC = {"range_open", "range_act", "practice_hub", "list_stories", "office_example", "my_office", "kit_outline", "kit_build", "log_client_error", "session_ping", "get_me", "submit_feedback", "legal_state", "legal_accept", "get_catalog", "get_track", "get_module", "get_cases",
          "get_case", "get_honour_roll", "get_credential", "get_library", "get_labs", "get_lab",
          "get_check", "reveal_check", "save_check", "get_check_result", "get_studio_briefs",
          "lifetime_status", "lifetime_confirm", "subscription_status", "subscription_confirm", "items_status", "items_checkout", "items_confirm", "recordings_page", "recordings_all", "recording_link", "principle_for", "principles_all",}
for name, (f, need) in sorted(anvil.server.CALLABLES.items()):
    if name in PUBLIC:
        continue
    assert need, "%s is callable by anyone: add require_user=True (or list it in PUBLIC in test_server.py)" % name

print("ALL OK (%d server functions)" % len(anvil.server.CALLABLES))
