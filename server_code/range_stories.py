"""Breach stories: twelve public incidents, one for each month of the calendar. Every date and number comes from the source
named with the story, opened and read on 26 December 2026. "stops" are the moments where it could have ended; the learner
chooses one before the explanations appear. There is no single right answer: the text says what each stop would have done.
STORIES: month -> dict(id, title, who, when, intro, steps [(when, what)], stops [(step index, what, what it would have changed)], today, sources)
"""
import typing
import datetime

NEEDS_PERMISSION = False
READ_ON = "26 December 2026"

STORIES: typing.Any = [
    {"id": "legacy-tenant", "month": 1, "title": "The test account nobody missed", "who": "Microsoft", "when": "November 2023 to January 2024",
     "intro": "A forgotten test environment became the way into the mail of senior staff at one of the largest technology firms.",
     "steps": [("Late 2023", "Attackers try a few common passwords against many accounts, slowly and from many home internet addresses, so that nothing looks like a wave."),
               ("Then", "One old account in a test tenant opens. It has no second sign-in step."),
               ("Next", "An old test application there still has high rights in the company's real environment. The attackers use it to create new applications and give them access to mailboxes."),
               ("12 January 2024", "Microsoft detects the activity and starts its response.")],
     "stops": [(1, "A second step on the test account", "The guessed password would not have been enough. Test accounts need the same lock as real ones."),
               (2, "Removing the old application's rights", "The test tenant would have been a dead end. Nobody had asked for years what this application was still for."),
               (0, "Noticing the slow guessing", "Possible, but hard: few tries for each account and changing addresses are meant to stay below every threshold.")],
     "today": "List the applications that hold rights in your tenant. For each one, write down who needs it. Remove one that has no name behind it.",
     "sources": [("Microsoft: guidance for responders", "https://www.microsoft.com/en-us/security/blog/2024/01/25/midnight-blizzard-guidance-for-responders-on-nation-state-attack/")]},
    {"id": "clearinghouse", "month": 2, "title": "Nine days behind one door", "who": "Change Healthcare", "when": "February 2024",
     "intro": "A company that passes payments between clinics and insurers across the United States stood still, because one remote entrance asked only for a password.",
     "steps": [("12 February 2024", "Someone signs in with stolen credentials on a remote access portal. The portal has no second step."),
               ("The next nine days", "The intruders move through the network and copy data."),
               ("21 February", "Ransomware is started. The company disconnects its data centres to stop the spread."),
               ("After that", "The chief executive decides to pay. The first quarter's cost is put at 872 million dollars.")],
     "stops": [(0, "A second step on every remote entrance", "The stolen password would have been a locked door. One portal without it was enough."),
               (1, "Noticing nine days of movement", "Nine days are a long time. Alerts for new administrator sessions and large transfers would have had many chances."),
               (2, "Smaller rooms inside", "It would not have kept them out, but fewer systems would have stood still.")],
     "today": "Look up every address where your organisation lets people in from outside. Check the second step on each, not in the policy but on the page.",
     "sources": [("TechTarget: testimony of the chief executive", "https://www.techtarget.com/searchsecurity/news/366582824/Change-Healthcare-breached-via-Citrix-portal-with-no-MFA"), ("TechCrunch, 30 April 2024", "https://techcrunch.com/2024/04/30/uhg-change-healthcare-ransomware-compromised-credentials-mfa/")]},
    {"id": "half-second", "month": 3, "title": "Half a second too slow", "who": "xz utils, open source", "when": "March 2024",
     "intro": "One engineer wondered why signing in took a little longer, and found a hidden door in a tool that Linux systems everywhere carry.",
     "steps": [("Early 2024", "Versions 5.6.0 and 5.6.1 of the compression tool xz appear. They contain hidden code that reaches into remote sign-in."),
               ("Late March", "Andres Freund measures his test machine. Sign-ins take 0.8 seconds instead of 0.3, and a memory checker complains."),
               ("29 March 2024", "He publishes what he found. The same day CISA advises going back to an older version, such as 5.4.6."),
               ("Afterwards", "Most stable systems had not taken the new version yet.")],
     "stops": [(1, "Following up a small oddity", "This is what happened. Half a second was reason enough for one person to look closer."),
               (0, "Comparing the released package with the public code", "The harmful part was in the release files and not in the same form in the public code. A comparison could have shown it."),
               (3, "Not taking every new version on the first day", "It limited the damage. For security fixes the opposite holds: those should come quickly.")],
     "today": "Pick one thing on your systems that has been a bit odd for weeks, and give it an hour.",
     "sources": [("Andres Freund on oss-security", "https://www.openwall.com/lists/oss-security/2024/03/29/4")]},
    {"id": "old-vpn", "month": 4, "title": "The profile that should have been gone", "who": "Colonial Pipeline", "when": "April to May 2021",
     "intro": "A remote access profile that nobody used any more was still able to open the door of a large fuel pipeline company.",
     "steps": [("29 April 2021", "The earliest sign found later: a sign-in through an old remote access profile with a password only."),
               ("7 May, about 5 a.m.", "An employee finds the ransom note."), ("About an hour later", "The company shuts the pipeline down, because it can't tell how far the attack reaches."),
               ("The same day", "The company pays about 4.4 million dollars in bitcoin. The Justice Department later gets back about 2.3 million.")],
     "stops": [(0, "Deleting unused ways in", "No profile, no sign-in. The password was complex, but it was the only lock."),
               (0, "A second step", "The same result: the password alone would not have worked."),
               (2, "Knowing how office and pipeline are separated", "It might have allowed a smaller stop. Not knowing the borders made the full stop the careful choice.")],
     "today": "List remote access accounts by last use. Close those without a sign-in for 90 days, after asking.",
     "sources": [("Sophos: what the testimony says", "https://www.sophos.com/en-us/blog/what-it-security-teams-can-learn-from-the-colonial-pipeline-ransomware-attack")]},
    {"id": "monitor-mode", "month": 5, "title": "The alarm that was only watching", "who": "Health Service Executive, Ireland", "when": "March to September 2021",
     "intro": "The security program saw the attackers' tools six weeks before the hospitals' screens went dark. It was set to watch, not to act.",
     "steps": [("18 March 2021", "Someone opens a file from a phishing email."), ("31 March", "The antivirus program recognises two tools that ransomware groups use. It runs in monitor mode and doesn't block them."),
               ("7 to 12 May", "The intruders reach more systems and powerful accounts. Alerts appear in several hospitals. One hospital asks and is told the risk is low. Another investigates and resets 4,500 passwords."),
               ("14 May, about 1 a.m.", "Ransomware runs across the health service. The Department of Health, also attacked, blocks most of it with a tool installed the day before."),
               ("21 September", "All servers are decrypted. Nearly all applications are back.")],
     "stops": [(1, "Acting on the first detection", "Six weeks of time. One computer to rebuild instead of a health service."),
               (2, "Putting the hospitals' alerts on one table", "Each hospital saw a piece. Together they showed the attack, a week early."),
               (3, "Good tools on the last day", "The Department of Health shows that even this late it helps.")],
     "today": "Check whether your protection program blocks or only reports. Then find out who reads the reports.",
     "sources": [("PwC: independent post incident review", "https://about.hse.ie/api/v2/download-file/file_based_publications/conti_cyber_attack_on_the_hse_full_report.pdf")]},
    {"id": "old-passwords", "month": 6, "title": "Passwords that never grew old", "who": "Customers of Snowflake", "when": "April to June 2024",
     "intro": "About 165 organisations were told that their data warehouse might have been opened. The provider itself had not been broken into.",
     "steps": [("From November 2020", "Password-stealing programs on various computers, some of them contractors' laptops, collect sign-ins over the years."),
               ("April 2024", "The first theft from a customer's data warehouse is reported."), ("22 May", "Investigators see that it is a whole campaign."),
               ("10 June", "Mandiant publishes: at least 79.7 percent of the accounts used had been exposed before. The accounts had no second step, and the passwords were still valid.")],
     "stops": [(1, "A second step for the data warehouse", "The investigators name it first. An old password alone would have failed."),
               (0, "Changing passwords after a theft", "Some of them had been known for years. Lists of leaked sign-ins can be checked."),
               (1, "Allowing only known networks", "A sign-in from elsewhere would have been refused, whatever the password.")],
     "today": "Find the cloud service that holds your most valuable data. Try to sign in as a user would, and count the locks.",
     "sources": [("Mandiant: UNC5537 targets Snowflake customers", "https://cloud.google.com/blog/topics/threat-intelligence/unc5537-snowflake-data-theft-extortion")]},
    {"id": "help-desk-call", "month": 7, "title": "Hello, this is the help desk", "who": "Twitter", "when": "July 2020",
     "intro": "Phone calls about a remote access problem ended with the accounts of presidents and companies asking for bitcoin.",
     "steps": [("14 July 2020, afternoon", "Callers say they are from the IT help desk and offer help with the VPN. They send people to a page that looks like the real one."),
               ("The same evening", "Some staff report the calls. Others enter their password and approve the request on their phone."),
               ("15 July", "The callers now target people who have access to internal tools."), ("From about 2 p.m.", "Well known accounts post a bitcoin offer. More than 118,000 dollars are lost.")],
     "stops": [(0, "Sign-in keys that check the page", "A passkey or security key doesn't work on a copied page. The regulator's report names such keys as the safest second step."),
               (1, "Acting on the first report", "Colleagues reported the calls. A message to everyone within minutes could have warned the others."),
               (2, "Fewer people with powerful tools", "More than 1,000 people could use the internal tools. Fewer doors, fewer keys to steal.")],
     "today": "Agree on one way to check a call from IT: hang up and call the number in the directory.",
     "sources": [("New York Department of Financial Services: investigation report", "https://www.dfs.ny.gov/system/files/documents/2026/07/Twitter-Investigation-Report.pdf")]},
    {"id": "expired-certificate", "month": 8, "title": "The blind camera", "who": "Equifax", "when": "March to September 2017",
     "intro": "A security device should have watched the traffic. Its certificate had run out, so it looked at nothing for months.",
     "steps": [("7 March 2017", "A critical hole in a web framework is published, together with the fix. Two days later an internal mail asks everyone to patch within 48 hours."),
               ("15 March", "A scan looks for the hole and finds nothing, although it is there."), ("13 May", "Attackers get in through the dispute portal. Over 76 days they send about 9,000 queries to databases."),
               ("29 July", "The expired certificate is replaced. The device sees again, and the strange traffic shows up at once."), ("7 September", "The company tells the public.")],
     "stops": [(1, "Checking the patch against a list of systems", "The mail went out, the scan was clean, the hole stayed. A list of systems with owners would have shown the missing one."),
               (2, "A certificate with an owner and a reminder", "The device saw the traffic on the first day it could see. That would have been in May."),
               (2, "Fewer databases within reach", "The portal needed a few. The intruders reached many more.")],
     "today": "Ask when the certificates on your security devices run out, and who gets the reminder.",
     "sources": [("US House Oversight Committee: the Equifax data breach", "https://oversight.house.gov/wp-content/uploads/2018/12/Equifax-Report.pdf")]},
    {"id": "cancelled-clinics", "month": 9, "title": "The warning that reached everybody", "who": "National Health Service, England", "when": "May 2017",
     "intro": "The fix existed and the warnings had been sent. On a Friday, hospitals started sending ambulances elsewhere.",
     "steps": [("2014", "Letters ask the health organisations to move away from Windows XP by April 2015."), ("March and April 2017", "NHS Digital sends alerts asking to install the fix."),
               ("12 May 2017", "WannaCry spreads by itself. At least 81 of 236 trusts are affected, and 603 other organisations, 595 of them GP practices."),
               ("The same evening", "A researcher finds a way to stop the spread."), ("The following week", "6,912 cancelled appointments are counted, more than 19,000 estimated.")],
     "stops": [(1, "Checking that the alert was carried out", "All infected organisations had unpatched or unsupported Windows systems. An alert without a check is a wish."),
               (2, "Firewalls facing the internet", "The auditors say that managing them would have guarded the organisations, even without the fix."),
               (4, "Practising the plan", "A plan existed but hadn't been tested locally. People didn't know who leads or how to talk without email.")],
     "today": "Take the last security alert you passed on, and find out who has really done it.",
     "sources": [("National Audit Office: WannaCry cyber attack and the NHS", "https://www.nao.org.uk/reports/investigation-wannacry-cyber-attack-and-the-nhs/")]},
    {"id": "blocked-then-opened", "month": 10, "title": "The alarm that was right", "who": "British Library", "when": "October 2023",
     "intro": "The system blocked the intruder's account by itself. A few hours later the account was working again.",
     "steps": [("25 October 2023, 23:29", "The first traces of the intruders in the network. The way in isn't certain; a remote access server without a second step is the likely one."),
               ("26 October, 00:21", "The monitoring blocks the suspicious account by itself. At 01:15 the security manager gets the alert. A scan finds nothing."),
               ("Later that day", "After a check the password is changed and the account is opened again."), ("28 October, 01:30", "440 gigabytes leave the network."),
               ("28 October, 07:35", "The attack is declared a major incident. In all about 600 gigabytes were copied, and the library's services stayed down for months.")],
     "stops": [(2, "Asking why, before opening the account again", "A clean scan doesn't explain an alarm. The question what this account did at 23:32 was still open."),
               (0, "A second step on the remote server", "The gap was known and written down as a risk. It was waiting for a later project."),
               (3, "An alarm for huge transfers", "440 gigabytes in the night are visible, if someone set a limit.")],
     "today": "Write one rule: no account is unblocked before somebody has written down what set off the alarm.",
     "sources": [("British Library: learning lessons from the cyber-attack", "https://cdn.sanity.io/files/v5dwkion/production/99206a2d1e9f07b35712b78f7d75fbb09560c08d.pdf")]},
    {"id": "four-keys", "month": 11, "title": "Four keys out of five thousand", "who": "Cloudflare", "when": "October to November 2023",
     "intro": "After a supplier was broken into, the company changed its keys. Four were left, because people believed nobody used them.",
     "steps": [("18 October 2023", "The company learns that its sign-in supplier was attacked. One token and three service accounts aren't changed."), ("14 November", "Someone uses them to look around, then opens the internal wiki and ticket system."),
               ("22 November", "The intruders settle in and try to reach a data centre that isn't in service yet. They are refused."), ("23 November, 16:00", "An alarm reports a new member in an administrator group. 35 minutes later the account is off."),
               ("Afterwards", "More than 5,000 keys are changed and 4,893 systems are checked.")],
     "stops": [(0, "A complete list of keys", "The four were left out by mistake. A list shows what memory forgets."),
               (2, "Separate rooms and strong sign-in keys", "This stop worked. The console refused them, and customer systems stayed out of reach."),
               (3, "An alarm on a powerful group", "This one worked as well: from the change to the end in 37 minutes.")],
     "today": "Choose one supplier. Write down every key they hold or ever held, then find out which still work.",
     "sources": [("Cloudflare: Thanksgiving 2023 security incident", "https://blog.cloudflare.com/thanksgiving-2023-security-incident/")]},
    {"id": "air-conditioning", "month": 12, "title": "In through the air conditioning", "who": "Target", "when": "November to December 2013",
     "intro": "A firm that looked after cooling had a sign-in to the retailer's supplier pages. That was enough to begin.",
     "steps": [("Autumn 2013", "Attackers steal the sign-in of a heating and cooling supplier. It is a name and a password, nothing more."),
               ("Before the holidays", "From the supplier pages they get to the network with the tills."), ("Meanwhile", "A security program reports each new piece of malware. A team in India passes the alerts on. In Minneapolis nobody acts."),
               ("12 December 2013", "The Justice Department tells the company."), ("19 December", "The company tells the public.")],
     "stops": [(1, "A wall between supplier pages and tills", "A cooling firm needs to send invoices. It never needs to reach a till."),
               (2, "Acting on the alerts", "The program worked, the first team worked. The message ended on a desk without a decision."),
               (0, "A second step for suppliers", "The stolen password would have been useless.")],
     "today": "Name the person who must decide when a serious alert arrives at night. If you can't, that is your task for this week.",
     "sources": [("CSO: the Senate staff report on the Target breach", "https://www.csoonline.com/article/2226629/lessons-learned-from-the-target-breach.html")]},
]
BY_ID: typing.Any = {s["id"]: s for s in STORIES}


def month_ref(month=None):
    m = month or datetime.date.today().month
    return next(s["id"] for s in STORIES if s["month"] == m)


def refs():
    return [s["id"] for s in STORIES]


def free(ref):
    return True


def meta(ref):
    s = BY_ID.get(ref)
    return None if s is None else {"id": ref, "title": s["title"], "org": s["who"], "line": s["intro"], "when": s["when"], "minutes": 5, "month": s["month"]}


def start(ref):
    return {"pick": None}


def view(ref, s):
    x = BY_ID[ref]
    v = dict(meta(ref), steps=[{"when": w, "what": t} for w, t in x["steps"]], pick=s["pick"], read_on=READ_ON,
             stops=[{"at": at, "what": w} for at, w, _e in x["stops"]], sources=[list(u) for u in x["sources"]], done=bool(s.get("done")))
    if s["pick"] is not None:
        v["effects"], v["today"] = [e for _a, _w, e in x["stops"]], x["today"]
    return v


def act(ref, s, action, d):
    if action != "pick" or s["pick"] is not None:
        return "That step isn't open right now."
    if not isinstance(d.get("i"), int) or not 0 <= d["i"] < len(BY_ID[ref]["stops"]):
        return "Choose a moment."
    s["pick"], s["done"], s["score"] = d["i"], True, 100
    return None


def problems():
    bad = ["story %s: a stop points nowhere" % s["id"] for s in STORIES if [t for t in s["stops"] if t[0] >= len(s["steps"])]]
    return bad + ([] if sorted(s["month"] for s in STORIES) == list(range(1, 13)) else ["stories: months"])
