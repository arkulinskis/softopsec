"""Interview route for administrators: what you already do in IT, named as security work, with a proof to make and a question to answer.
Work role names: NICE Framework components v2.2.0 (niccs.cisa.gov, read 26 December 2026). It promises no job."""
import typing

NEEDS_PERMISSION = False
ROLES = {"dc": "Defensive Cybersecurity", "ir": "Incident Response", "va": "Vulnerability Analysis", "sa": "Systems Security Analysis", "sm": "Systems Security Management"}
SOURCES = [("NICE Framework, work roles", "https://niccs.cisa.gov/tools/nice-framework"),
           ("ISC2: hiring trends 2025", "https://www.isc2.org/insights/2025/06/cybersecurity-hiring-trends-study")]
FACT = "In a 2025 ISC2 survey of hiring managers, 90 percent said they would consider people who only have IT experience. 84 percent use skills tests, so be ready to show your work."
# id, what you do, security name, roles, proof, link in the app (page/ref), question, answer outline
TASKS: typing.Any = [
    ("patch", "I install updates on servers or laptops", "Vulnerability handling: decide what comes first, install it, prove it", ["va", "sm"], "A one-page patch report: five open items, their order, and why the third can wait.", "machines/webshop", "You have 400 open updates and one maintenance evening. What do you do first?", ["Say what is reachable from outside and what is already being exploited", "Name the source you check for that, such as CISA's list", "Say how you prove that it worked"]),
    ("accounts", "I create, change and close accounts", "Identity and access: the leaver process is a security control", ["sa", "sm"], "A before and after list of old accounts, with names removed.", "machines/shares", "How do you find accounts that should no longer exist?", ["Compare the directory with the staff list", "Look at the last sign-in and ask the team before closing", "Mention service accounts, which have no staff list"]),
    ("backup", "I look after backups", "Recovery: the last line against ransomware", ["sm", "ir"], "A restore log: what you restored, how long it took, what was missing.", "machines/backup", "How do you know that your backups would survive an attacker with admin rights?", ["One copy that no office account can delete", "The date and duration of your last restore", "What you found missing and changed"]),
    ("tickets", "I solve help desk tickets", "Triage: decide quickly with little information, and write it down", ["ir", "dc"], "The debrief of one alert desk shift, with two sentences about your worst decision.", "shift/a1", "Tell me about a ticket that turned out to be something else.", ["What the person reported, what you noticed", "What you checked and in which order", "Who you called, and what changed afterwards"]),
    ("monitor", "I watch monitoring and answer its alarms", "Detection: fewer, better alarms", ["dc", "ir"], "One noisy alarm: how often it fired, what you changed, how often it fires now.", "logs/lockout", "An alarm fires 50 times a day and is never real. What do you do?", ["Find out what it was meant to catch", "Narrow it to an exact source, don't switch it off", "Test that it still catches the real case"]),
    ("firewall", "I change firewall rules", "Network defence: rules with an owner and an end date", ["sa", "sm"], "A cleaned rule list from a practice machine, with the re-check.", "machines/remote", "How would you review a firewall that has 600 rules?", ["Start with any to any, and with rules nobody uses", "Compare with a scan from outside", "Remove step by step, with a way back"]),
    ("cloud", "I run cloud services or office tenants", "Cloud security: roles, public storage, logging", ["sa", "va"], "The retest of the practice mail tenant or cloud account.", "machines/mailbox", "Which three settings do you check first in a tenant you don't know?", ["Who has full control, and with which account", "Where a password alone still works", "Whether the log is on and how far it goes back"]),
    ("image", "I set up laptops or images", "Hardening: a safe default for everyone", ["sm", "va"], "A baseline: ten settings, each with a reason and one exception you allow.", "office/office", "How do you take away admin rights without a revolt?", ["Find out what people use them for", "Give them another way for those cases", "Start with one team and measure the tickets"]),
    ("scripts", "I write scripts", "Automation: evidence that others can repeat", ["dc", "va"], "A small script that reads a log and answers one question, with a sample file.", "logs/spray", "Show us something you automated. What could go wrong with it?", ["The task in one sentence, the time it saves", "Where its password is kept", "What happens when it fails silently"]),
    ("vendors", "I deal with suppliers", "Supply chain: other people's keys to your house", ["sm", "sa"], "A one-page supplier list: access, contact, end date.", "stories/air-conditioning", "A supplier wants permanent remote access. What do you answer?", ["What they need and how often", "On request, one system, second step, logged", "Who switches it off again"]),
    ("docs", "I write instructions", "Runbooks: calm people at three in the morning", ["ir", "sm"], "A one-page runbook for a stolen password, tried out by a colleague.", "studio", "What belongs on the first page of an incident runbook?", ["Who decides, who is called, and how without email", "The first three actions, each with an owner", "What must not be deleted"]),
    ("teach", "I explain IT to colleagues", "Security culture: people report early when they aren't afraid", ["sm", "ir"], "Your own one-hour session with notes on what people asked.", "kit", "A colleague clicked and tells you an hour later. What do you say?", ["Thank them first, it is the fastest alarm you have", "The next steps, calmly and in order", "What you change so that one click matters less"]),
]
BY_ID: typing.Any = {t[0]: t for t in TASKS}


def refs():
    return ["admin"]


def free(ref):
    return True


def meta(ref):
    return {"id": "admin", "title": "Interview route for administrators", "minutes": 20, "line": "Tick what you already do. See its security name, make the proof, practise the answer."} if ref == "admin" else None


def start(ref):
    return {"have": [], "notes": {}}


def view(ref, s):
    have = s["have"]
    match: typing.Any = []
    for k, n in ROLES.items():
        mine, all_ = [t for t in TASKS if k in t[3] and t[0] in have], [t for t in TASKS if k in t[3]]
        match.append({"role": n, "have": len(mine), "of": len(all_), "missing": [t[1][2:] for t in all_ if t not in mine][:3]})
    match.sort(key=lambda m: (-m["have"] / float(m["of"]), m["role"]))
    return dict(meta(ref), tasks=[{"id": t[0], "do": t[1], "on": t[0] in have} for t in TASKS], match=match, fact=FACT, sources=[list(x) for x in SOURCES], done=bool(s.get("done")),
                cards=[{"id": t[0], "do": t[1], "name": t[2], "proof": t[4], "link": t[5], "q": t[6], "note": s["notes"].get(t[0], ""), "outline": t[7] if s["notes"].get(t[0]) else None}
                       for t in TASKS if t[0] in have], sheet=sheet(s, match) if s["notes"] else "")


def sheet(s, match):
    out = ["# My security evidence", "", "Made with practice systems and my own examples. SoftOpSec practice is not an accredited qualification.", "",
           "Closest work roles (NICE Framework): " + ", ".join(m["role"] for m in match[:2] if m["have"]), ""]
    for t in TASKS:
        if t[0] in s["have"]:
            out += ["## " + t[2], "", "- What I do today: " + t[1][2:], "- Proof: " + t[4], "- Question: " + t[6]]
            out += ["- My example: " + s["notes"][t[0]].replace("\n", " ")] if s["notes"].get(t[0]) else []
            out += [""]
    return "\n".join(out)


def act(ref, s, action, d):
    if action == "have":
        ids = [x for x in (d.get("ids") or []) if isinstance(x, str)]
        s["have"] = [t[0] for t in TASKS if t[0] in ids]
    elif action == "note":
        if d.get("id") not in BY_ID:
            return "That line doesn't exist."
        note = str(d.get("note") or "").strip()[:1200]
        if len(note) < 30:
            return "Write two or three sentences of your own first. Then the outline appears."
        s["notes"] = dict(s["notes"], **{d["id"]: note})
        if len(s["notes"]) >= 3:
            s["done"], s["score"] = True, 100
    else:
        return "That step isn't open right now."
    return None


def problems():
    return ["route " + t[0] for t in TASKS if [r for r in t[3] if r not in ROLES]]
