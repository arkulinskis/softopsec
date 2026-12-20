"""Report Clinic (#studio): rule-based margin notes on a penetration test finding or an incident runbook.

The rules live in client_code/redpen.py (pure Python, shared): the browser marks a draft instantly and "My own" mode
never calls the server. Practice briefs are fictional situations with a weak first draft; members save their rewrite
(save_studio_doc rescores it with the same rules, so a tampered score is ignored) and then see the model answer.
+10 XP the first time a doc earns a B or better.

Table studio_docs: user, kind ("finding" | "plan"), brief, title, doc (obj), score, grade, created, updated,
xp_awarded, is_demo. Only the owner can list, open or delete their docs.
"""
import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

from . import common as C
from . import Curriculum as K
from . import redpen

MAX_DOCS = 60
XP_FIRST_B = 10

# Practice briefs: a fictional situation, the first (weak) draft to red-pen, and the model answer (shown only after a
# member saves their version). The weak drafts must grade D and the models A or B (tools/testing/test_server.py checks).
BRIEFS: list = [
    {
        "id": "portal", "kind": "finding", "module": "web-sqli", "title": "The dental portal login",
        "situation": "You are on an authorized web application test of Brightwater Dental, a fictional 12-person clinic. "
                     "On 9 December at 14:20 UTC you confirmed that the staff portal's login form at "
                     "https://portal.brightwater.example/login builds its database query from the username field: "
                     "a crafted username signed you in as the administrator without a password. From there you opened "
                     "one patient record (about 4,800 patients are in the system) to confirm the impact, took a "
                     "screenshot, and stopped. A colleague wrote the first draft of the finding in a hurry.",
        "ask": "Rewrite the finding so the clinic's outsourced developer can reproduce it, fix it this week and verify the fix.",
        "start": {
            "title": "CRITICAL SECURITY ISSUE!!!",
            "severity": "Critical",
            "asset": "The website",
            "evidence": "I hacked the login and dumped the whole patient database.",
            "impact": "Hackers could destroy everything.",
            "fix": "Sanitize your inputs and use a WAF.",
            "refs": "",
        },
        "model": {
            "title": "SQL injection in the staff portal login form (username field)",
            "severity": "Critical. CVSS v4.0 9.3 (AV:N/AC:L/AT:N/PR:N/UI:N/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N). Reachable from the "
                        "internet without an account, and it exposes patient health records.",
            "asset": "https://portal.brightwater.example/login, POST parameter username (portal version 3.2)",
            "evidence": "1. Open the login page in a clean browser session.\n2. Enter the crafted username from Appendix A and "
                        "any password.\n3. The portal signs you in as admin (screenshot A1, 9 December 14:20 UTC).\n4. One "
                        "patient record was opened to confirm access (screenshot A2), then testing of this issue stopped. "
                        "The full request and response are saved in Appendix A.",
            "impact": "Anyone on the internet can act as the clinic administrator: read and change the records of about "
                      "4,800 patients, including health data, which would be a reportable breach under the clinic's "
                      "privacy obligations.",
            "fix": "Replace the string-built login query with a parameterized query (prepared statement) and run the "
                   "portal under a least-privilege database account. Owner: the portal developer. Verify with a retest of "
                   "the same input and a unit test that submits quote characters in the username.",
            "refs": "CWE-89 (SQL Injection); OWASP SQL Injection Prevention Cheat Sheet; OWASP Top 10 2025 A05 Injection.",
        },
    },
    {
        "id": "invoices", "kind": "finding", "module": "wsa-access", "title": "The invoice API",
        "situation": "On an authorized test of Oakline Office Supply's customer portal, a fictional business supplier, you "
                     "were given two test accounts. Signed in as test customer A, you changed the invoice number in the "
                     "request GET /api/v1/invoices/{id} from your own invoice to the next number and received test "
                     "customer B's invoice: name, delivery address, items and total. Invoice numbers are sequential and "
                     "about 210,000 invoices exist. A junior colleague then pulled far more invoices than needed and drafted the finding.",
        "ask": "Rewrite it as a finding the engineering manager will prioritise and the developer can fix and verify.",
        "start": {
            "title": "Bug in API",
            "severity": "High",
            "asset": "API",
            "evidence": "Changed the number and it worked, so I downloaded all the invoices to show how bad it is.",
            "impact": "Bad things.",
            "fix": "Be more careful with security and follow best practices.",
            "refs": "",
        },
        "model": {
            "title": "Missing object-level authorization check on GET /api/v1/invoices/{id} (IDOR)",
            "severity": "High. CVSS v4.0 7.1 (AV:N/AC:L/AT:N/PR:L/UI:N/VC:H/VI:N/VA:N/SC:N/SI:N/SA:N). Any signed-in "
                        "customer can read every other customer's invoices.",
            "asset": "https://portal.oakline.example/api/v1/invoices/{id}, path parameter id (API build 2026.11)",
            "evidence": "1. Sign in as test customer A and open your own invoice.\n2. Repeat the same request with the id "
                        "of an invoice owned by test customer B.\n3. The API returns HTTP 200 with customer B's invoice "
                        "(request and response in Appendix B, 11 December 10:05 UTC).\nOnly the two test accounts' "
                        "invoices were requested.",
            "impact": "Any customer account can read the names, delivery addresses and orders on about 210,000 "
                      "invoices, because the ids are sequential. That is personal data of other customers and a privacy "
                      "breach the company would have to assess for notification.",
            "fix": "Add a server-side ownership check: look the invoice up by id AND the caller's customer id, deny by "
                   "default, and return 404 for invoices that belong to someone else. Apply the same check to every "
                   "endpoint that takes an object id. Owner: the API team. Verify with a retest using both test accounts "
                   "and an automated test that requests another customer's invoice.",
            "refs": "CWE-639 (Authorization Bypass Through User-Controlled Key); OWASP API Security Top 10 2023 API1 "
                    "BOLA; OWASP Authorization Cheat Sheet.",
        },
    },
    {
        "id": "clinic", "kind": "plan", "module": "dfn-ir", "title": "Monday morning ransomware",
        "situation": "Lakeside Physio, a fictional group of three physiotherapy clinics with 40 staff, opens on Monday at "
                     "07:10 to find the shared file server and two front-desk PCs encrypted, with a ransom note on screen. "
                     "Patient booking runs on the file server. The practice manager, Amira Haddad, calls you, their "
                     "outsourced IT security lead. Their cyber insurance requires notice within 24 hours. Nightly backups "
                     "go to a NAS on the same network, and there is a weekly offline copy. The first plan someone wrote "
                     "fits on a sticky note.",
        "ask": "Turn it into an incident runbook: contain, eradicate, recover, with a named owner, a deadline and a reason "
               "for every step.",
        "start": {
            "contain": [{"step": "Wipe and reinstall all the computers", "owner": "IT", "why": "", "date": "ASAP"}],
            "eradicate": [{"step": "Run antivirus", "owner": "", "why": "", "date": ""}],
            "recover": [{"step": "Restore from backup", "owner": "IT", "why": "", "date": ""}],
        },
        "model": {
            "contain": [{"step": "Isolate the file server and both PCs with EDR network isolation; disable the accounts "
                                 "seen in the ransom activity",
                         "owner": "You (IT security lead)",
                         "why": "Stops the spread to the other clinics while keeping the machines running for evidence",
                         "date": "Within 30 minutes, by 07:45; isolation confirmed in the EDR console"},
                        {"step": "Capture memory and disk images of the server and one PC, and export firewall and VPN "
                                 "logs before anything is wiped",
                         "owner": "You + the insurer's forensic firm",
                         "why": "Preserves the evidence of how they got in, which the insurer and any regulator will ask for",
                         "date": "By 12:00 Monday; hashes recorded for chain of custody"},
                        {"step": "Call the insurer's hotline, legal counsel and the privacy officer; start the notification "
                                 "clock for patient data",
                         "owner": "Amira Haddad (practice manager)",
                         "why": "The policy needs notice within 24 hours; patient data may trigger regulator notification",
                         "date": "Insurer by 09:00 Monday; notification decision within 72 hours"}],
            "eradicate": [{"step": "Find and close the initial access: check the VPN and remote desktop logs, patch or "
                                   "disable the entry point, remove persistence such as scheduled tasks",
                           "owner": "Forensic lead + you",
                           "why": "Removing the malware without closing the way in invites a second attack",
                           "date": "By Tuesday 18:00; root cause written in the incident log"},
                          {"step": "Reset every password and remote access credential, including service accounts, "
                                   "and turn on MFA for remote access",
                           "owner": "You",
                           "why": "Assume every credential on those machines is stolen",
                           "date": "By Tuesday 20:00; reset list signed off"}],
            "recover": [{"step": "Restore the booking data from the weekly offline backup, scanned and verified as clean "
                                 "before it goes back on the network",
                         "owner": "You + Amira Haddad",
                         "why": "The NAS backups sat on the same network and may be encrypted or tampered with",
                         "date": "Booking back online by Wednesday 08:00; test bookings checked"},
                        {"step": "Extra monitoring and EDR alert review for 30 days, then a lessons learned review",
                         "owner": "You",
                         "why": "Attackers often return; the review is where the next incident gets prevented",
                         "date": "Daily alert review to 31 January; review meeting on 6 January"}],
        },
    },
]
BRIEF_BY_ID = {b["id"]: b for b in BRIEFS}


def brief_public(b, with_model=False):
    m = K.MODULES.get(b["module"])
    out = {"id": b["id"], "kind": b["kind"], "title": b["title"], "situation": b["situation"], "ask": b["ask"],
           "start": b["start"], "module": b["module"], "module_title": m["title"] if m else ""}
    if with_model:
        out["model"] = b["model"]
        out["model_result"] = redpen.grade(b["kind"], b["model"])
    return out


def _doc_public(row, full=False):
    out = {"id": row.get_id(), "kind": row["kind"], "brief": row["brief"], "title": row["title"], "score": int(row["score"] or 0),
           "grade": row["grade"], "updated": C.iso(row["updated"]), "created": C.iso(row["created"])}
    if full:
        out["doc"] = row["doc"]
        b = BRIEF_BY_ID.get(row["brief"])
        out["brief_data"] = brief_public(b, with_model=True) if b else None
    return out


def _own(doc_id, me):
    row = C.row_by_id(app_tables.studio_docs, doc_id)
    if row is None or row["user"] != me:
        return None
    return row


@anvil.server.callable
def get_studio_briefs():
    """Public: the practice briefs (situation, ask, the draft to red-pen), without their model answers."""
    return {"briefs": [brief_public(b) for b in BRIEFS]}


@anvil.server.callable(require_user=True)
def save_studio_doc(doc_id, brief_id, doc, title=None, client_day=None):
    """Save (or update) the member's practice doc for a brief. Rescored here; returns the model answer too."""
    me = C.require_user()
    b = BRIEF_BY_ID.get(brief_id)
    if b is None:
        return C.fail("That practice brief doesn't exist.")
    kind = b["kind"]
    clean = redpen.clean(kind, doc)
    if clean == redpen.clean(kind, b["start"]):
        return C.fail("That's still the company's draft. Rewrite it first, then save.")
    if C.rate_limited("studio_save", 40, 3600):
        return C.fail("That's a lot of saves in one hour. Take a break and come back.")
    result = redpen.grade(kind, clean)
    title = C.text(title, 120) or b["title"]
    row = _own(doc_id, me) if doc_id else None
    if doc_id and row is None:
        return C.fail("That document isn't yours, or it was deleted.")
    if row is None:
        if len(app_tables.studio_docs.search(user=me)) >= MAX_DOCS:
            return C.fail("You have %d saved documents. Delete a few first." % MAX_DOCS)
        row = app_tables.studio_docs.add_row(user=me, kind=kind, brief=brief_id, title=title, doc=clean, score=result["score"],
                                             grade=result["grade"], created=C.now(), updated=C.now(), xp_awarded=False,
                                             is_demo=False)
    else:
        row.update(title=title, doc=clean, score=result["score"], grade=result["grade"], updated=C.now())
    gained = 0
    if redpen.passing(result) and not row["xp_awarded"]:
        from .Learning import add_xp, today
        row["xp_awarded"] = True
        add_xp(me, XP_FIRST_B, today(client_day))
        gained = XP_FIRST_B
    return C.ok(doc=_doc_public(row, full=True), result=result, xp_gained=gained)


@anvil.server.callable(require_user=True)
def list_studio_docs():
    me = C.require_user()
    rows = app_tables.studio_docs.search(tables.order_by("updated", ascending=False), user=me)
    return {"items": [_doc_public(r) for r in rows]}


@anvil.server.callable(require_user=True)
def get_studio_doc(doc_id):
    me = C.require_user()
    row = _own(doc_id, me)
    if row is None:
        return C.fail("That document isn't yours, or it was deleted.")
    return C.ok(doc=_doc_public(row, full=True))


@anvil.server.callable(require_user=True)
def delete_studio_doc(doc_id):
    me = C.require_user()
    row = _own(doc_id, me)
    if row is None:
        return C.fail("That document isn't yours, or it was deleted.")
    row.delete()
    return C.ok()
