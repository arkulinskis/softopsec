"""Red Pen: rule-based margin notes on a penetration test finding or an incident runbook (Report Clinic, #studio).

Pure Python with no imports, so the SAME rules run in the browser (instant notes; "My own" mode never calls the
server) and on the server (Studio.save_studio_doc rescores what it stores). No AI: every note is a rule with a
source. Keep it Skulpt-safe: no re, no comprehension variables named like module-level names.

    blank(kind)                 an empty doc: "finding" = {field: text}, "plan" = {"contain"|"eradicate"|"recover": [card]}
    clean(kind, doc)            the doc trimmed to the known fields and lengths (server and client both use it)
    grade(kind, doc)            {"score": 0-100, "grade": "A".."D", "notes": [note], "majors", "minors"}
                                note = {"id", "level": "major"|"minor"|"good", "field", "field_label", "title", "text",
                                        "source": {"label", "url"}, "module": module id or None}
    to_markdown(kind, title, doc, result, brief=None)   the doc + its notes as Markdown (download, print)
"""

DOC_FIELDS = [
    ("title", "Finding title", "Name the weakness and where it is: 'SQL injection in the staff portal login form'. Not 'Security issue'."),
    ("severity", "Severity and why", "A rating (Critical, High, Medium, Low) with the CVSS v4.0 score or vector, and one line of business context."),
    ("asset", "Affected asset", "The exact host, URL, endpoint, parameter or software version, so nobody fixes the wrong thing."),
    ("evidence", "Evidence and steps to reproduce", "Numbered steps a developer can follow, the test account used, the date and time, and where the screenshots or requests are."),
    ("impact", "Impact", "What an attacker could actually do, in business terms: whose data, how much of it, which actions."),
    ("fix", "Remediation", "The specific fix (parameterized queries, a server-side ownership check), who should do it, and how to verify it."),
    ("refs", "References", "The CWE id and an OWASP or vendor page, so the developer can learn the whole class of bug."),
]
PLAN_COLS = [("contain", "Contain"), ("eradicate", "Eradicate"), ("recover", "Recover")]
CARD_FIELDS = [("step", "What happens"), ("owner", "Who owns it"), ("why", "Why it matters"),
               ("date", "Deadline, and the proof it's done")]
MAX_CARDS = 4
FIELD_MAX = 1500
CARD_MAX = 300

SRC = {
    "wstg": {"label": "OWASP Web Security Testing Guide: Reporting",
             "url": "https://owasp.org/www-project-web-security-testing-guide/latest/5-Reporting/"},
    "cvss": {"label": "FIRST: CVSS v4.0 Specification Document", "url": "https://www.first.org/cvss/v4.0/specification-document"},
    "cwe": {"label": "MITRE: Common Weakness Enumeration (CWE)", "url": "https://cwe.mitre.org/"},
    "sqli": {"label": "OWASP Cheat Sheet: SQL Injection Prevention",
             "url": "https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html"},
    "authz": {"label": "OWASP Cheat Sheet: Authorization",
              "url": "https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html"},
    "nist115": {"label": "NIST SP 800-115: Technical Guide to Information Security Testing and Assessment",
                "url": "https://csrc.nist.gov/pubs/sp/800/115/final"},
    "nist61": {"label": "NIST SP 800-61 Rev. 3: Incident Response Recommendations (2025)",
               "url": "https://csrc.nist.gov/pubs/sp/800/61/r3/final"},
    "cisa": {"label": "CISA and partners: #StopRansomware Guide", "url": "https://www.cisa.gov/stopransomware/ransomware-guide"},
    "gdpr": {"label": "GDPR Article 33: Notification of a personal data breach", "url": "https://gdpr-info.eu/art-33-gdpr/"},
}

RATINGS = ["critical", "high", "medium", "moderate", "low", "informational", "info"]
VAGUE_TITLE = ["issue", "issues", "vulnerability", "vulnerabilities", "problem", "problems", "bug", "bugs", "risk", "finding",
               "security", "hack", "hacked", "flaw", "weakness"]
CLASS_WORDS = ["sql injection", "sqli", "injection", "cross site scripting", "xss", "idor", "access control", "authorization",
               "authorisation", "authentication", "ssrf", "csrf", "request forgery", "traversal", "upload", "deserialization",
               "jwt", "token", "session", "password", "credential", "credentials", "privilege", "escalation", "misconfiguration",
               "misconfigured", "exposed", "exposure", "disclosure", "outdated", "unpatched", "end of life", "default",
               "unauthenticated", "missing", "weak", "redirect", "cors", "mfa", "kerberoast", "kerberoasting", "smb", "signing",
               "bucket", "secret", "secrets", "hardcoded", "enumeration", "rate limiting", "brute force", "clickjacking"]
LOCATORS = ["/", "http", "https", ":", "endpoint", "parameter", "param", "field", "form", "page", "host", "server", "version",
            "port", "api", "url", "login", "portal", "domain", "bucket", "repository", "repo", "service"]
EVIDENCE_WORDS = ["screenshot", "screenshots", "request", "requests", "response", "responses", "log", "logs", "timestamp",
                  "utc", "appendix", "figure", "captured", "recorded", "status", "200", "403", "404", "http", "test account",
                  "account", "burp", "evidence", "video", "output", "saved"]
TOO_FAR = ["dumped", "dump", "downloaded all", "download all", "exfiltrated", "entire database", "whole database",
           "all records", "all patients", "all customers", "every record", "deleted", "changed the password of",
           "kept a copy", "copied the database", "copied all"]
BUSINESS_WORDS = ["customer", "customers", "patient", "patients", "client", "clients", "record", "records", "data",
                  "personal", "payment", "payments", "invoice", "invoices", "account", "accounts", "admin", "revenue",
                  "money", "outage", "downtime", "regulator", "gdpr", "hipaa", "pci", "fine", "reputation", "privacy",
                  "address", "addresses", "names", "staff", "employees", "orders", "health"]
HYPE = ["destroy everything", "catastrophic", "anyone can hack", "total compromise", "complete disaster", "the end of",
        "hackers could do anything", "do anything", "everything is at risk", "game over", "nightmare", "very very"]
VAGUE_FIX = ["sanitize", "sanitise", "sanitize input", "validate input", "be careful", "be more careful", "best practices",
             "best practice", "patch everything", "install antivirus", "antivirus", "train developers", "more secure",
             "improve security", "fix the bug", "fix it"]
SPECIFIC_FIX = ["parameterized", "parameterised", "prepared statement", "prepared statements", "bound parameter",
                "bind", "output encoding", "encode", "encoding", "content security policy", "csp", "ownership", "owner check",
                "authorization check", "authorisation check", "server side check", "server side", "upgrade", "update to",
                "version", "mfa", "rotate", "disable", "remove", "restrict", "allowlist", "allow list", "least privilege",
                "bcrypt", "argon2", "httponly", "samesite", "imdsv2", "pin the algorithm", "algorithm", "lookup", "query by",
                "deny by default", "orm", "patch", "firewall rule", "bind to localhost", "require authentication"]
WAF_WORDS = ["waf", "web application firewall"]
VERIFY_WORDS = ["retest", "re test", "verify", "verified", "confirm", "test", "tests", "regression", "unit test", "check that"]
BUZZWORDS = ["military grade", "unhackable", "bulletproof", "next generation", "cutting edge", "world class", "best in class",
             "state of the art", "100% secure", "fully secure", "hack proof", "sophisticated", "leverage", "synergy",
             "robust", "seamless", "holistic", "industry leading"]
BLAME = ["incompetent", "stupid", "lazy", "careless", "obviously", "anyone could see", "amateur", "terrible", "idiot",
         "should have known", "embarrassing"]

VAGUE_OWNERS = ["it", "everyone", "team", "the team", "we", "us", "someone", "all", "staff", "tbd", "tbc", "whoever"]
TIME_WORDS = ["hour", "hours", "minute", "minutes", "min", "today", "tonight", "tomorrow", "day", "days", "by", "am", "pm", "utc",
              "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday", "t+", "within", "noon",
              "midnight", "week", "end of day", "eod"]
WIPE_WORDS = ["wipe", "wiped", "reimage", "re image", "format", "reinstall", "re install", "delete", "deleted", "erase"]
PRESERVE_WORDS = ["image", "snapshot", "memory", "capture", "preserve", "evidence", "logs", "forensic", "forensics",
                  "copy of the disk", "disk image", "chain of custody"]
CONTAIN_WORDS = ["isolate", "isolated", "disconnect", "disconnected", "segment", "block", "blocked", "disable", "disabled",
                 "quarantine", "revoke", "revoked", "suspend", "pull the network", "edr", "contain"]
ROOT_WORDS = ["root cause", "initial access", "way in", "entry point", "patch", "patched", "vulnerability", "vpn",
              "credential", "credentials", "persistence", "backdoor", "scheduled task", "scheduled tasks", "account",
              "accounts", "phishing", "rdp", "mfa", "web shell", "webshell"]
RESET_WORDS = ["reset", "rotate", "rotated", "krbtgt", "password", "passwords", "keys", "tokens", "secrets", "certificates"]
BACKUP_WORDS = ["backup", "backups", "restore", "restored"]
CLEAN_BACKUP = ["clean", "offline", "immutable", "verified", "verify", "tested", "test", "scan", "scanned", "known good",
                "before the intrusion", "integrity"]
MONITOR_WORDS = ["monitor", "monitoring", "watch", "alert", "alerts", "hunt", "hunting", "detection", "detections", "edr"]
NOTIFY_WORDS = ["legal", "counsel", "lawyer", "regulator", "regulators", "notify", "notification", "notifications", "gdpr",
                "72", "sec", "8 k", "insurer", "insurance", "law enforcement", "fbi", "police", "ncsc", "cisa",
                "customers", "patients", "communications", "comms", "privacy officer", "board"]
PAY_WORDS = ["pay the ransom", "pay ransom", "paying the ransom", "pay them", "bitcoin", "negotiate with"]
PAY_CHECK = ["legal", "counsel", "ofac", "sanctions", "law enforcement", "fbi", "insurer"]
LESSONS_WORDS = ["lessons", "lessons learned", "post incident", "post-incident", "review", "retrospective", "after action",
                 "debrief"]
LEVEL_COST = {"major": 16, "minor": 7, "good": 0}


# ------------------------------------------------------------------------------------------- text helpers
def _s(v, limit):
    s = "" if v is None else str(v)
    s = s.replace("\r\n", "\n").strip()
    return s[:limit]


def _norm(text):
    """Lower case, punctuation (incl. hyphens and apostrophes) to spaces, padded: ' don t miss '."""
    out = []
    for ch in (text or "").lower():
        if ch.isalnum() or ch in "%$#":
            out.append(ch)
        else:
            out.append(" ")
    return " " + " ".join("".join(out).split()) + " "


def _words(text):
    return _norm(text).split()


def _has_phrase(norm, phrases):
    found = []
    for ph in phrases:
        if (" " + _norm(ph).strip() + " ") in norm and ph not in found:
            found.append(ph)
    return found


def _count_phrase(norm, phrases):
    n = 0
    for ph in phrases:
        key = " " + _norm(ph).strip() + " "
        start = 0
        while True:
            at = norm.find(key, start)
            if at < 0:
                break
            n += 1
            start = at + len(key) - 1
    return n


def _has_word(words, vocab):
    for w in words:
        if w in vocab:
            return True
    return False


def _has_digit(text):
    for ch in text or "":
        if ch.isdigit():
            return True
    return False


def _sentences(text):
    out = []
    cur = []
    for ch in (text or "").replace("\n", " . "):
        if ch in ".!?":
            s = "".join(cur).strip()
            if s:
                out.append(s)
            cur = []
        else:
            cur.append(ch)
    s = "".join(cur).strip()
    if s:
        out.append(s)
    return out


def _letters_upper(text):
    """True when the text has 4+ letters and every letter is a capital (SHOUTING)."""
    n = 0
    for ch in text or "":
        if ch.isalpha():
            n += 1
            if ch != ch.upper():
                return False
    return n >= 4


# ------------------------------------------------------------------------------------------- docs
def blank(kind):
    if kind == "plan":
        return {"contain": [blank_card()], "eradicate": [blank_card()], "recover": [blank_card()]}
    out = {}
    for key, _label, _hint in DOC_FIELDS:
        out[key] = ""
    return out


def blank_card():
    return {"step": "", "owner": "", "why": "", "date": ""}


def _card_empty(card):
    for key, _label in CARD_FIELDS:
        if card.get(key):
            return False
    return True


def clean(kind, doc):
    doc = doc if isinstance(doc, dict) else {}
    if kind == "plan":
        out = {}
        for col, _label in PLAN_COLS:
            raw = doc.get(col)
            cards = list(raw) if isinstance(raw, (list, tuple)) else []
            kept = []
            for card in cards[:MAX_CARDS]:
                card = card if isinstance(card, dict) else {}
                c = {}
                for key, _l in CARD_FIELDS:
                    c[key] = _s(card.get(key), CARD_MAX)
                kept.append(c)
            out[col] = kept
        return out
    out = {}
    for key, _label, _hint in DOC_FIELDS:
        out[key] = _s(doc.get(key), FIELD_MAX)
    return out


def _label(kind, field):
    if kind == "plan":
        for col, label in PLAN_COLS:
            if col == field:
                return label
        return "Whole runbook"
    for key, label, _hint in DOC_FIELDS:
        if key == field:
            return label
    return "Whole finding"


def _note(kind, nid, level, field, title, text, src, module=None):
    return {"id": nid, "level": level, "field": field, "field_label": _label(kind, field), "title": title,
            "text": text, "source": dict(SRC[src]) if src else None, "module": module}


def _join(items):
    items = list(items)
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


def _plural(n, word, many=None):
    return "%d %s" % (n, word if n == 1 else (many or word + "s"))


def _quoted(items, n):
    return _join(["'" + x + "'" for x in items[:n]])


def _scores(text):
    """Every number shaped like a CVSS score (0.0 to 10.0, one decimal) in the text."""
    out = []
    t = (text or "") + " "
    i = 0
    while i < len(t) - 2:
        if t[i].isdigit() and (i == 0 or not (t[i - 1].isdigit() or t[i - 1] in "vV.")):  # skip the "4.0" in "CVSS v4.0"
            j = i
            while j < len(t) and t[j].isdigit():
                j += 1
            if j < len(t) - 1 and t[j] == "." and t[j + 1].isdigit() and not (j + 2 < len(t) and t[j + 2].isdigit()):
                v = float(t[i:j + 2])
                if 0 <= v <= 10:
                    out.append(v)
                i = j + 2
                continue
            i = j
        i += 1
    return out


def _band(score):
    if score >= 9.0:
        return "critical"
    if score >= 7.0:
        return "high"
    if score >= 4.0:
        return "medium"
    if score > 0:
        return "low"
    return "none"


def _steps(text):
    """How many reproduction steps: numbered lines, or sentences when there are no numbers."""
    n = 0
    for line in (text or "").split("\n"):
        st = line.strip()
        if len(st) > 1 and st[0].isdigit() and (st[1] in ".)" or (st[1].isdigit() and len(st) > 2 and st[2] in ".)")):
            n += 1
    return n if n else len(_sentences(text))


# ------------------------------------------------------------------------------------------- rules: a finding
def _finding_notes(doc):
    k = "finding"
    notes = []
    filled = 0
    for key, _l, _h in DOC_FIELDS:
        if doc.get(key):
            filled += 1
    if filled == 0:
        return [_note(k, "finding-empty", "major", "", "Nothing written yet",
                      "Start with the title: the weakness and where it lives.", "wstg")]
    allnorm = _norm(" ".join([doc.get(key) or "" for key, _l, _h in DOC_FIELDS]))

    title = doc.get("title") or ""
    tn = _norm(title)
    if not title:
        notes.append(_note(k, "title-empty", "major", "title", "No title",
                           "The title is what a busy engineering manager reads in the findings table. Name the weakness and where it is.",
                           "wstg", "pro-report"))
    else:
        cls = _has_phrase(tn, CLASS_WORDS)
        if not cls:
            notes.append(_note(k, "title-vague", "major", "title", "The title doesn't say what's wrong",
                               "'%s' could be any finding. Name the class of weakness (SQL injection, missing authorization "
                               "check, outdated software) so it can be sorted, tracked and fixed." % title[:60], "wstg", "pro-report"))
        if "!" in title or _letters_upper(title):
            notes.append(_note(k, "title-shout", "minor", "title", "Shouting",
                               "Capitals and exclamation marks read as panic, not severity. The rating carries the urgency.",
                               "wstg", "pro-report"))
        if len(title) > 110:
            notes.append(_note(k, "title-long", "minor", "title", "Title too long",
                               "Keep the title to one line; the detail goes in the body.", "wstg"))
        if cls and ("/" in title or _has_phrase(tn, LOCATORS)) and "!" not in title:
            notes.append(_note(k, "title-good", "good", "title", "A title that sorts itself",
                               "The weakness and its location in one line: developers know at a glance whether it's theirs.",
                               "wstg"))

    sev = doc.get("severity") or ""
    sn = _norm(sev)
    if not sev:
        notes.append(_note(k, "sev-empty", "major", "severity", "No severity",
                           "Without a rating nobody knows whether to fix this today or next quarter.", "cvss", "rec-vuln"))
    else:
        rating = None
        for r in RATINGS:
            if (" " + r + " ") in sn:
                rating = "medium" if r == "moderate" else ("informational" if r == "info" else r)
                break
        scores = _scores(sev)
        has_vector = "av:" in sev.lower() or "cvss" in sn
        if rating is None:
            notes.append(_note(k, "sev-norating", "major", "severity", "No rating",
                               "Say Critical, High, Medium or Low, so the finding lands in the right queue.", "cvss", "rec-vuln"))
        if not scores and not has_vector:
            notes.append(_note(k, "sev-nocvss", "minor", "severity", "No score or vector",
                               "Add the CVSS v4.0 vector and score. Clients compare findings across testers and years, and "
                               "the vector shows your reasoning.", "cvss", "pro-report"))
        if rating and scores and rating in ("critical", "high", "medium", "low") and _band(scores[0]) != rating:
            notes.append(_note(k, "sev-mismatch", "minor", "severity", "Rating and score disagree",
                               "A CVSS score of %.1f is %s in CVSS v4.0, but the rating says %s. If business context "
                               "changes the rating, say why in one line." % (scores[0], _band(scores[0]), rating), "cvss", "pro-report"))
        if len(_words(sev)) < 4:
            notes.append(_note(k, "sev-nowhy", "minor", "severity", "No reason given",
                               "One line of context: is it reachable from the internet, does it need an account, what data sits behind it?",
                               "cvss", "pro-report"))
        elif rating and (scores or has_vector):
            notes.append(_note(k, "sev-good", "good", "severity", "Rated and reasoned",
                               "A rating, a score and the reason: the client can challenge it on facts.", "cvss"))

    asset = doc.get("asset") or ""
    if not asset:
        notes.append(_note(k, "asset-empty", "major", "asset", "No affected asset",
                           "Which host, URL, endpoint or version? Teams fix the wrong server when this is missing.", "wstg", "pro-report"))
    elif not ("/" in asset or "." in asset or ":" in asset or _has_phrase(_norm(asset), LOCATORS)):
        notes.append(_note(k, "asset-vague", "minor", "asset", "Not specific enough",
                           "'%s' doesn't point at one thing. Give the URL and parameter, or the host and port, or the version." % asset[:50],
                           "wstg", "pro-report"))

    ev = doc.get("evidence") or ""
    en = _norm(ev)
    if not ev:
        notes.append(_note(k, "ev-empty", "major", "evidence", "No evidence",
                           "A finding nobody can reproduce gets closed as 'could not reproduce'. Give the steps and the proof.",
                           "nist115", "pro-report"))
    else:
        far = _has_phrase(en, TOO_FAR)
        if far:
            notes.append(_note(k, "ev-toofar", "major", "evidence", "The proof went further than needed",
                               "%s: prove the weakness with the smallest possible example (one record, a test account), then "
                               "stop and tell the client. Taking or changing real data goes beyond the rules of engagement."
                               % _quoted(far, 2).capitalize(), "nist115", "rec-method"))
        if _steps(ev) < 2:
            notes.append(_note(k, "ev-steps", "minor", "evidence", "Not enough steps to reproduce",
                               "Number the steps a developer can follow from a clean browser: which account, which page, what you "
                               "changed, what came back.", "wstg", "pro-report"))
        if not _has_phrase(en, EVIDENCE_WORDS):
            notes.append(_note(k, "ev-noproof", "minor", "evidence", "No proof attached",
                               "Point to the request and response, a screenshot or a log line, with the date and time in UTC.",
                               "nist115", "pro-report"))
        elif not far and _steps(ev) >= 2:
            notes.append(_note(k, "ev-good", "good", "evidence", "Reproducible",
                               "Numbered steps and attached proof: the developer can see it for themselves.", "wstg"))

    imp = doc.get("impact") or ""
    im = _norm(imp)
    if not imp:
        notes.append(_note(k, "impact-empty", "major", "impact", "No impact",
                           "Leaders act on what it means for the business, not on the bug class.", "wstg", "pro-report"))
    else:
        hype = _has_phrase(im, HYPE)
        if hype:
            notes.append(_note(k, "impact-hype", "minor", "impact", "Hype instead of facts",
                               "%s overstates it and costs you credibility. Say exactly what an attacker could reach." % _quoted(hype, 2).capitalize(),
                               "wstg", "pro-report"))
        if not _has_word(_words(imp), BUSINESS_WORDS):
            notes.append(_note(k, "impact-tech", "minor", "impact", "Impact in technical terms only",
                               "Translate it: whose data, how many records, which action as which user.", "wstg", "pro-report"))
        elif _has_digit(imp) and not hype:
            notes.append(_note(k, "impact-good", "good", "impact", "Impact a leader understands",
                               "Business terms and a number: this is the line that gets the fix scheduled.", "wstg"))

    fix = doc.get("fix") or ""
    fn = _norm(fix)
    if not fix:
        notes.append(_note(k, "fix-empty", "major", "fix", "No remediation",
                           "A finding without a fix is a complaint. Say what to change and how to check it worked.", "wstg", "pro-report"))
    else:
        specific = _has_phrase(fn, SPECIFIC_FIX)
        vague = _has_phrase(fn, VAGUE_FIX)
        if not specific:
            notes.append(_note(k, "fix-vague", "major", "fix", "The fix is too vague",
                               ("%s doesn't tell a developer what to change. " % _quoted(vague, 2).capitalize() if vague else "") +
                               "Name the control: parameterized queries, a server-side ownership check, the patched version.",
                               "sqli", "pro-report"))
        if _has_phrase(fn, WAF_WORDS) and not specific:
            notes.append(_note(k, "fix-waf", "minor", "fix", "A WAF is a layer, not the fix",
                               "A web application firewall can be bypassed. Fix the code; keep the WAF as defense in depth.",
                               "sqli", "web-sqli"))
        if not _has_phrase(fn, VERIFY_WORDS):
            notes.append(_note(k, "fix-noverify", "minor", "fix", "No way to verify",
                               "Say how to confirm the fix (a retest, a unit test that tries the same input).", "wstg", "pro-report"))
        elif specific:
            notes.append(_note(k, "fix-good", "good", "fix", "A fix a developer can ship",
                               "A named control and a way to verify it: this finding will actually close.", "authz"))

    refs = doc.get("refs") or ""
    if not refs:
        notes.append(_note(k, "refs-empty", "minor", "refs", "No references",
                           "Add the CWE id and an OWASP page, so the team can find the same bug elsewhere in the code.", "cwe", "pro-report"))
    elif "cwe" in _norm(refs) or "owasp" in _norm(refs):
        notes.append(_note(k, "refs-good", "good", "refs", "Linked to the class of bug",
                           "A CWE or OWASP reference lets the team hunt for the same pattern everywhere.", "cwe"))

    buzz = _has_phrase(allnorm, BUZZWORDS)
    if buzz:
        notes.append(_note(k, "buzz", "minor", "", "Marketing words",
                           "Words with no content in a report: %s." % _quoted(buzz, 4), "wstg"))
    blame = _has_phrase(allnorm, BLAME)
    if blame:
        notes.append(_note(k, "blame", "minor", "", "Keep it blameless",
                           "%s puts people on the defensive. Describe the code and the fix, not the people." % _quoted(blame, 2).capitalize(),
                           "wstg", "pro-report"))
    return notes


# ------------------------------------------------------------------------------------------- rules: an incident runbook
def _plan_notes(doc):
    k = "plan"
    notes = []
    cols = {}
    total = 0
    for col, _label in PLAN_COLS:
        kept = []
        for card in doc.get(col) or []:
            if not _card_empty(card):
                kept.append(card)
        cols[col] = kept
        total += len(kept)
    if total == 0:
        return [_note(k, "plan-empty", "major", "", "Nothing written yet",
                      "Start with Contain: what do you do in the first hour?", "nist61")]
    allnorm = ""
    colnorm = {}
    for col, _label in PLAN_COLS:
        t = ""
        for card in cols[col]:
            for key, _l in CARD_FIELDS:
                t += " " + (card.get(key) or "")
        colnorm[col] = _norm(t)
        allnorm += colnorm[col]

    for col, label in PLAN_COLS:
        if not cols[col]:
            notes.append(_note(k, "col-empty-" + col, "major", col, "Nothing under %s" % label,
                               "Every incident needs all three: stop the spread, remove the cause, get back to normal safely.",
                               "nist61", "dfn-ir"))

    no_owner, vague_owner, no_time = 0, 0, 0
    for col, _label in PLAN_COLS:
        for card in cols[col]:
            owner = (card.get("owner") or "").strip()
            if not owner:
                no_owner += 1
            elif _norm(owner).strip() in VAGUE_OWNERS:
                vague_owner += 1
            if not _has_word(_words(card.get("date") or ""), TIME_WORDS) and not _has_digit(card.get("date") or ""):
                no_time += 1
    if no_owner:
        notes.append(_note(k, "no-owner", "major", "", "Steps with no owner",
                           "%s ha%s nobody's name on it. In an incident, a step without an owner doesn't happen."
                           % (_plural(no_owner, "step"), "s" if no_owner == 1 else "ve"), "nist61", "dfn-ir"))
    if vague_owner:
        notes.append(_note(k, "vague-owner", "minor", "", "Owners that are groups",
                           "'IT' or 'the team' isn't an owner. Name a person or a role (the on-call engineer, the practice manager).",
                           "nist61", "dfn-ir"))
    if no_time:
        notes.append(_note(k, "no-time", "minor", "", "Steps with no deadline",
                           "%s ha%s no time. Incidents run on the clock: 'within 1 hour', 'by 18:00 UTC'."
                           % (_plural(no_time, "step"), "s" if no_time == 1 else "ve"), "nist61", "dfn-ir"))

    cn = colnorm["contain"]
    if cols["contain"]:
        wipe = _has_phrase(cn, WIPE_WORDS)
        keep = _has_phrase(cn, PRESERVE_WORDS)
        if wipe and not keep:
            notes.append(_note(k, "wipe-first", "major", "contain", "Evidence destroyed before anyone looked",
                               "%s before capturing memory, disk images and logs destroys the evidence you need to find the way "
                               "in, and what your insurer and regulator will ask for." % _quoted(wipe, 1).capitalize(), "nist61", "dfn-ir"))
        if not _has_phrase(cn, CONTAIN_WORDS):
            notes.append(_note(k, "no-isolate", "major", "contain", "Nothing actually contains it",
                               "Isolate the affected machines (EDR network isolation or unplug), disable the accounts in use, block what you know.",
                               "cisa", "dfn-ir"))
        elif keep:
            notes.append(_note(k, "contain-good", "good", "contain", "Contain and preserve",
                               "Isolated, with the evidence kept: you can stop the spread and still find out how it started.", "cisa"))

    en = colnorm["eradicate"]
    if cols["eradicate"]:
        if not _has_phrase(en, ROOT_WORDS):
            notes.append(_note(k, "no-root", "major", "eradicate", "The way in is still open",
                               "Removing malware isn't eradication. Find and close the initial access (the unpatched VPN, the "
                               "phished account) and every persistence mechanism, or they walk back in.", "nist61", "dfn-ir"))
        if not _has_phrase(en, RESET_WORDS):
            notes.append(_note(k, "no-reset", "minor", "eradicate", "Credentials not reset",
                               "Assume every password and key the attacker could see is stolen: reset them, including service accounts.",
                               "cisa", "dfn-ir"))
        elif _has_phrase(en, ROOT_WORDS):
            notes.append(_note(k, "erad-good", "good", "eradicate", "Root cause and credentials",
                               "The way in closed and the stolen keys made useless.", "nist61"))

    rn = colnorm["recover"]
    if cols["recover"]:
        if _has_phrase(rn, BACKUP_WORDS) and not _has_phrase(rn, CLEAN_BACKUP):
            notes.append(_note(k, "dirty-backup", "major", "recover", "Restoring an unchecked backup",
                               "Backups can hold the attacker's foothold, or be encrypted too. Restore from an offline or immutable "
                               "copy from before the intrusion, and scan it first.", "cisa", "dfn-ir"))
        if not _has_phrase(rn, MONITOR_WORDS):
            notes.append(_note(k, "no-monitor", "minor", "recover", "No watching after recovery",
                               "Attackers often come back. Add extra monitoring and a hunt for the same techniques for the weeks after.",
                               "nist61", "dfn-hunt"))

    if not _has_phrase(allnorm, NOTIFY_WORDS):
        notes.append(_note(k, "no-notify", "major", "", "Nobody is told",
                           "Legal, the insurer and possibly regulators and patients or customers. GDPR gives 72 hours from awareness "
                           "to notify the supervisory authority; other rules have their own clocks.", "gdpr", "dfn-ir"))
    else:
        notes.append(_note(k, "notify-good", "good", "", "Notification planned",
                           "Legal and notification steps are in the plan, so the regulator clock doesn't run out unnoticed.", "gdpr"))
    pay = _has_phrase(allnorm, PAY_WORDS)
    if pay and not _has_phrase(allnorm, PAY_CHECK):
        notes.append(_note(k, "pay-unchecked", "major", "", "Paying with no legal check",
                           "A ransom payment needs legal counsel, a sanctions (OFAC) check and law enforcement contact first; "
                           "paying a sanctioned group can be illegal.", "cisa", "dfn-ir"))
    if not _has_phrase(allnorm, LESSONS_WORDS):
        notes.append(_note(k, "no-lessons", "minor", "", "No lessons learned",
                           "Book the post-incident review now, while memories are fresh. It is where the next incident gets prevented.",
                           "nist61", "dfn-ir"))
    return notes


# ------------------------------------------------------------------------------------------- grade
def grade(kind, doc):
    doc = clean(kind, doc)
    notes = _plan_notes(doc) if kind == "plan" else _finding_notes(doc)
    score = 100
    majors, minors = 0, 0
    for n in notes:
        score -= LEVEL_COST[n["level"]]
        if n["level"] == "major":
            majors += 1
        elif n["level"] == "minor":
            minors += 1
    score = max(0, min(100, score))
    if len(notes) == 1 and notes[0]["id"] in ("finding-empty", "plan-empty"):
        score = 0  # an empty doc is not a B
    letter = "A" if score >= 85 else "B" if score >= 70 else "C" if score >= 50 else "D"
    order = {"major": 0, "minor": 1, "good": 2}
    notes = sorted(notes, key=lambda n: order[n["level"]])
    return {"score": score, "grade": letter, "notes": notes, "majors": majors, "minors": minors}


def passing(result):
    return result.get("grade") in ("A", "B")


# ------------------------------------------------------------------------------------------- markdown
def to_markdown(kind, title, doc, result, brief=None):
    doc = clean(kind, doc)
    out = ["# " + (title or ("Pentest finding" if kind == "finding" else "Incident runbook")), ""]
    if brief:
        out += ["> " + brief, ""]
    if kind == "plan":
        for col, label in PLAN_COLS:
            out += ["## " + label, ""]
            cards = []
            for card in doc.get(col) or []:
                if not _card_empty(card):
                    cards.append(card)
            if not cards:
                out += ["(nothing yet)", ""]
            for card in cards:
                out.append("- **" + (card.get("step") or card.get("owner") or "Untitled") + "**")
                for key, label2 in CARD_FIELDS[1:]:
                    if card.get(key):
                        out.append("  - " + label2 + ": " + card[key].replace("\n", " "))
            out.append("")
    else:
        for key, label, _hint in DOC_FIELDS:
            out += ["## " + label, "", doc.get(key) or "(empty)", ""]
    if result:
        out += ["---", "", "## Red pen: %s (%d/100)" % (result["grade"], result["score"]), ""]
        for n in result["notes"]:
            tag = {"major": "MAJOR", "minor": "minor", "good": "good"}[n["level"]]
            line = "- [%s] **%s** (%s): %s" % (tag, n["title"], n["field_label"], n["text"])
            if n.get("source"):
                line += " Source: [%s](%s)" % (n["source"]["label"], n["source"]["url"])
            out.append(line)
        out += ["", "Marked by SoftOpSec's Report Clinic (rule-based, no AI): https://softopsec.yourupskill.com/#studio"]
    return "\n".join(out) + "\n"
