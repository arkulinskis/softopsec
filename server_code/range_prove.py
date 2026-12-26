"""Close it and prove it: the second half of each of the six labs. Choose repairs, run the re-check, get a retest note.

LABS[id]: title, finding (what the lab showed), fixes [(id, label, what it does)], checks [(question, kind, rule, good, bad)]
rule: a function of the set of chosen fixes. kinds: "same" (the original test again), "other" (a variation of it), "work" (normal use),
"notice" (would you hear about it?). Half repairs are offered on purpose: they stop the original test and nothing else.
No payloads here: the tests are described in words.
"""
import typing

NEEDS_PERMISSION = False
KINDS = {"same": "The same test again", "other": "A variation of it", "work": "Normal use", "notice": "Would you notice?"}

LABS: typing.Any = {
    "hash": {"title": "Password storage", "finding": "Stolen password hashes could be guessed quickly.", "sev": "High",
             "fixes": [("slow", "Store passwords with a slow, salted method made for passwords", "Every guess costs time, and two equal passwords no longer look equal."), ("rehash", "Convert the old entries when people sign in, and expire the rest", "The fast hashes disappear from the table."),
                       ("block", "Refuse passwords that appear in known leaks", "The first million guesses of any attacker fail."), ("symbol", "Demand a symbol and a number", "People add 1! to the old password."), ("rename", "Rename the column so that nobody finds it", "Whoever has the table has the column.")],
             "checks": [("same", lambda f: "slow" in f and "rehash" in f, "Guess the sample table again", "Years for each password.", "The old entries still fall within hours. New ones alone don't help."),
                        ("other", lambda f: "block" in f, "Try only the most common passwords", "None of them is accepted at sign-up any more.", "Several accounts use a password from the first thousand."),
                        ("work", lambda f: "rehash" in f or "slow" not in f, "Sign in with an account from last year", "Works, and the entry is converted on the way.", "Old accounts can't sign in: the new check doesn't know their entries.")]},
    "scan": {"title": "A forgotten service", "finding": "An undocumented service answered on an unusual port.", "sev": "High",
             "fixes": [("off", "Find the owner and switch the service off, or bring it under care", "What nobody needs can't be attacked."), ("bind", "Let only the servers that need it connect", "Everyone else gets no answer."), ("auth", "Require a sign-in on it", "Reaching it is no longer enough."),
                       ("move", "Move it to another unusual port", "The next full scan finds it again."), ("inventory", "Scan your own network every week and compare with the list", "New services show up within days.")],
             "checks": [("same", lambda f: "off" in f or "bind" in f, "Scan the same address again", "No answer from the place where we stood.", "The service still answers."),
                        ("other", lambda f: "off" in f or "bind" in f, "Scan every port, not only the usual ones", "Nothing unknown.", "Found again. Another port is not a repair."),
                        ("work", lambda f: "off" not in f or "bind" in f or "auth" in f, "Does the program that used it still run?", "Yes, from its own server.", "It turns out the billing job needed it. Ask the owner before you pull the plug, or narrow it instead."),
                        ("notice", lambda f: "inventory" in f, "Would the next forgotten service be seen?", "In next Monday's comparison.", "Only by the next tester, or by somebody else.")]},
    "sqli": {"title": "Injection in the sign-in form", "finding": "Text typed into the form changed the database query.", "sev": "Critical",
             "fixes": [("param", "Send the query and the typed text separately (parameterized query)", "Typed text can't become part of the query."), ("everywhere", "Do the same in search, reports and the API", "The same mistake rarely lives in one place."), ("least", "Give the database account only the rights it needs", "Limits what any later hole can reach."),
                       ("quote", "Refuse quotation marks in the form", "O'Brien can't sign in, and other ways remain."), ("hide", "Hide the database error", "The hole is still there, only quieter."), ("alert", "Alert on database errors and many failed sign-ins", "Attempts become visible.")],
             "checks": [("same", lambda f: "param" in f or "quote" in f, "Repeat the original test", "Sign-in refused.", "Signed in as administrator."),
                        ("other", lambda f: "param" in f and "everywhere" in f, "Try the same idea in the search field", "Treated as plain text.", "The search field builds its query the same old way."),
                        ("work", lambda f: "quote" not in f, "Sign in as Niamh O'Brien", "Welcome.", "Refused: her name contains a quotation mark."),
                        ("notice", lambda f: "alert" in f, "Would you hear about the next try?", "Yes, within minutes.", "No. Nothing counts these errors.")]},
    "xss": {"title": "A comment that runs", "finding": "A stored comment ran as a script in other people's browsers.", "sev": "High",
            "fixes": [("encode", "Encode text when it is put into the page", "The browser shows it as text."), ("ctx", "Use the right encoding for each place: text, attribute, link", "Each place in a page has its own rules."), ("csp", "Add a content security policy as a second layer", "Unknown scripts are refused even if one slips through."),
                      ("strip", "Remove the word script from comments", "There are many other ways to say it."), ("httponly", "Mark the session cookie so scripts can't read it", "A script that gets through finds less.")],
            "checks": [("same", lambda f: "encode" in f or "strip" in f, "Open the page with the test comment", "Shown as plain text.", "The test message pops up."),
                       ("other", lambda f: "encode" in f and "ctx" in f, "Put the same idea into the profile link", "Harmless there too.", "It runs. This place needs its own encoding."),
                       ("work", lambda f: "strip" not in f, "Post: the prescription isn't in the script", "Shown exactly as written.", "The comment lost a word."),
                       ("notice", lambda f: "csp" in f, "Would a script that slips through be stopped or reported?", "The policy blocks it and sends a report.", "No second layer, no report.")]},
    "idor": {"title": "Somebody else's invoice", "finding": "Changing the number in the address opened another customer's invoice.", "sev": "High",
             "fixes": [("owner", "Check on the server that the invoice belongs to the person asking", "The question is asked at the only place that can't be skipped."), ("central", "Put the check in one place that every address uses", "New pages get it for free."), ("random", "Use long random numbers", "Harder to guess, but links get shared."),
                       ("button", "Hide the button for other invoices", "The address still works without the button."), ("log", "Alert when one account asks for many foreign invoices", "Someone trying numbers stands out.")],
             "checks": [("same", lambda f: "owner" in f or "central" in f, "Ask for the other customer's invoice again", "404, not found.", "There it is, with name and amount."),
                        ("other", lambda f: "central" in f, "Ask for the PDF of the same invoice", "404 as well.", "The page is closed, the download beside it isn't."),
                        ("work", lambda f: True, "Open your own invoice", "Opens.", ""),
                        ("notice", lambda f: "log" in f, "Would you see someone trying 500 numbers?", "Yes, after ten.", "No.")]},
    "jwt": {"title": "A pass anyone can write", "finding": "The server accepted a changed token as real.", "sev": "Critical",
            "fixes": [("verify", "Check the signature with one fixed method, chosen by the server", "The token no longer decides how it is checked."), ("secret", "Use a long random signing key and change it now", "The old one may be known."), ("short", "Let tokens live 15 minutes and check sender and audience", "A stolen one is soon worthless."),
                      ("role", "Look up the role on the server instead of in the token", "Even a real token can't promote itself."), ("hide", "Encode the token twice", "Encoding is not protection.")],
            "checks": [("same", lambda f: "verify" in f, "Send the changed token again", "401, refused.", "Welcome, admin."),
                       ("other", lambda f: "secret" in f and "verify" in f, "Send a token signed with a guessed weak key", "Refused.", "Accepted. The key is a word from a list."),
                       ("work", lambda f: "hide" not in f, "Sign in normally and open a page", "Works.", "The app can no longer read its own tokens."),
                       ("notice", lambda f: "short" in f, "How long would a stolen token work?", "Fifteen minutes at most.", "For a year. Nobody would notice.")]},
}


def refs():
    return list(LABS)


def free(ref):
    return True


def meta(ref):
    x = LABS.get(ref)
    return None if x is None else {"id": ref, "title": "Close it and prove it: " + x["title"], "line": x["finding"], "minutes": 4}


def start(ref):
    return {"fixes": [], "tries": 0, "checks": []}


def recheck(ref, fixes):
    f = set(fixes)
    return [{"kind": KINDS[k], "q": q, "ok": bool(rule(f)) and (k == "work" or bool(f)), "text": good if rule(f) and (k == "work" or f) else bad} for k, rule, q, good, bad in LABS[ref]["checks"]]


def view(ref, s):
    x = LABS[ref]
    v = dict(meta(ref), finding=x["finding"], fixes=[{"id": i, "label": l, "on": i in s["fixes"], "text": t if s["tries"] else ""} for i, l, t in x["fixes"]], checks=s["checks"], tries=s["tries"], done=bool(s.get("done")))
    if s.get("done"):
        names = {i: l for i, l, _t in x["fixes"]}
        v["note"] = "\n".join(["# Retest note (practice)", "", "- Finding: %s (%s)" % (x["finding"], x["sev"]), "- Status: closed", "- Repairs: " + "; ".join(names[i] for i in s["fixes"]), "", "## What we repeated", ""]
                              + ["- %s: %s. %s" % (c["kind"], c["q"].rstrip("?."), c["text"]) for c in s["checks"]] + ["", "Made in a simulated lab. No real system was tested.", ""])
    return v


def act(ref, s, action, d):
    if action != "recheck":
        return "That step isn't open right now."
    ids = [i for i, _l, _t in LABS[ref]["fixes"] if i in [x for x in (d.get("fixes") or []) if isinstance(x, str)]]
    if not ids:
        return "Choose at least one repair."
    s["fixes"], s["tries"], s["checks"] = ids, s["tries"] + 1, recheck(ref, ids)
    s["done"] = all(c["ok"] for c in s["checks"])
    if s["done"] and not s.get("score"):
        s["score"] = max(40, 100 - 15 * (s["tries"] - 1))
    return None


def solution(ref):
    import itertools
    ids = [f[0] for f in LABS[ref]["fixes"]]
    for n in range(1, len(ids) + 1):
        for c in itertools.combinations(ids, n):
            if all(x["ok"] for x in recheck(ref, c)):
                return list(c)
    return None


def problems():
    return ["prove %s can't be closed" % r for r in LABS if solution(r) is None] + ["prove %s: ticking everything works" % r for r in LABS if r != "idor" and r != "hash" and r != "scan" and all(c["ok"] for c in recheck(r, [f[0] for f in LABS[r]["fixes"]]))]
