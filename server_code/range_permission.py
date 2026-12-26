"""Permission first: the short lesson before the practice machines. General information, not legal advice."""
import typing

NEEDS_PERMISSION = False
READ_ON = "26 December 2026"
PASS = 5

LESSON = [
    ("Ask who owns it", "Permission counts only from someone who may give it: the owner of the system, or a person the owner has put in charge of it. Your manager can't sign for a customer's server, and a tenant can't sign for the landlord's network. When a hosting company, a software supplier or a cloud provider is involved, their rules apply as well."),
    ("Get it in writing", "The paper names the systems, what you may do, what you may not do, the dates, who to call, and who signs. Keep a copy with you while you work. A friendly yes in a corridor is hard to show later."),
    ("Stay inside the list", "Whatever is not listed is outside. If you notice something next door, write down that you saw it, leave it alone and tell your contact."),
    ("Stop when it changes", "Stop and call if something breaks, if you meet private data you didn't expect, if you find signs of a real intruder, or if the dates run out. A new date or a new system needs a new line in the paper."),
    ("If you went too far", "Stop at once, note the time and what you did, don't delete anything, and tell your contact the same day. If the matter could be serious, get legal advice for your country before you do anything else."),
]
LAWS = [
    ("United Kingdom", "Computer Misuse Act 1990, section 1", "Getting access you know is unauthorised is an offence, even if nothing is damaged. Up to 2 years in prison on indictment for this basic offence.", "https://www.legislation.gov.uk/ukpga/1990/18/section/1"),
    ("United States", "18 U.S.C. 1030", "Covers intentional access without authorisation, or beyond it, to obtain information. The penalty depends on the case: up to 1 year for a basic first offence, more when it is for gain or repeated. States have their own laws too.", "https://www.law.cornell.edu/uscode/text/18/1030"),
    ("Canada", "Criminal Code, section 342.1", "Covers using a computer service fraudulently and without colour of right. Up to 10 years.", "https://laws-lois.justice.gc.ca/eng/acts/C-46/section-342.1.html"),
    ("European Union", "Directive 2013/40/EU, articles 2 and 3", "Member states must make serious cases of access without right a crime. Without right means not authorised by the owner or another right holder, or not permitted by national law. Each country has its own text.", "https://eur-lex.europa.eu/eli/dir/2013/40/oj"),
]
CLOUD = ("Cloud providers", "Amazon, for example, lists services that customers may test in their own account without asking first, and forbids flooding and denial of service tests. Read your provider's current page before every test.",
         "https://aws.amazon.com/security/penetration-testing/")
# (situation, may you?, why)
CASES: typing.Any = [
    ("Your friend runs a small web shop on a rented platform and says: go ahead, test it.", False,
     "Your friend owns the shop's content, not the platform it runs on. The platform's rules decide what may be tested, and nothing is in writing yet."),
    ("The owner of a clinic signed a paper that names one server, the dates and what you may do. It is the second day, and you read that server's settings.", True,
     "The owner signed, the system is listed, the date fits and the action is covered."),
    ("The same paper. From that server you can see the supplier's X-ray archive, and it looks badly protected.", False,
     "It isn't listed, and the clinic doesn't own it. Write down what you saw and tell your contact."),
    ("Your company asks you to check its own cloud storage. The director approved it by email and named the account. The provider's page allows this kind of test.", True,
     "The account holder approved it in writing, and the provider's rules allow it."),
    ("The paper ended on Friday. On Saturday you want to repeat one check for the report.", False,
     "The dates are part of the permission. Ask for one more day in writing."),
    ("You found a public website that lists customer names by mistake. You want to see how much more is there before you report it.", False,
     "Nobody authorised you to look further. Report what you already saw, through the organisation's security contact if it has one, and take nothing."),
]


def refs():
    return ["lesson"]


def free(ref):
    return True


def meta(ref):
    return {"id": "lesson", "title": "Permission first", "line": "Who may allow a test, what the paper says, and six cases to decide.", "minutes": 10} if ref == "lesson" else None


def start(ref):
    return {"answers": {}}


def view(ref, s):
    a = s["answers"]
    cases = [dict(q=q, i=i, **({"mine": a[str(i)], "right": yes, "why": why} if str(i) in a else {})) for i, (q, yes, why) in enumerate(CASES)]
    right = len([1 for i, c in enumerate(CASES) if a.get(str(i)) == c[1]])
    return {"lesson": [{"t": t, "p": p} for t, p in LESSON], "laws": [dict(place=p, law=l, text=t, url=u) for p, l, t, u in LAWS],
            "cloud": dict(place=CLOUD[0], text=CLOUD[1], url=CLOUD[2]), "read_on": READ_ON, "cases": cases, "right": right, "of": len(CASES), "need": PASS,
            "all": len(a) == len(CASES), "done": bool(s.get("done"))}


def act(ref, s, action, d):
    if action != "answer":
        return "That step isn't open right now."
    i = d.get("i")
    if not isinstance(i, int) or not 0 <= i < len(CASES) or not isinstance(d.get("yes"), bool):
        return "Choose yes or no."
    if str(i) in s["answers"]:
        return "You have already decided this one."
    s["answers"] = dict(s["answers"], **{str(i): d["yes"]})
    right = len([1 for k, c in enumerate(CASES) if s["answers"].get(str(k)) == c[1]])
    if len(s["answers"]) == len(CASES) and right >= PASS:
        s["done"], s["score"] = True, int(round(100.0 * right / len(CASES)))
    return None


def problems():
    return [] if len([c for c in CASES if c[1]]) >= 2 else ["permission: too few yes cases"]
