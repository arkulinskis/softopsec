"""Log reading drills: one short invented log, one question, about two minutes. Event numbers follow Microsoft's list of events
to monitor and logon types (learn.microsoft.com, read 26 December 2026). Addresses come from the ranges reserved for documentation."""
import typing
import datetime
import random

NEEDS_PERMISSION = False
SECONDS = 120
SOURCE = ("Microsoft: events to monitor", "https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/appendix-l--events-to-monitor")
# (id, title, kind, [lines], question, [answers], right index, why, [indexes of the lines that decide], next step)
DRILLS: typing.Any = [
    ("spray", "Quiet failures", "Windows sign-ins", ["08:01:10 4625 user=m.lind  src=203.0.113.44 status=0xC000006A", "08:01:41 4625 user=p.novak  src=203.0.113.44 status=0xC000006A", "08:02:12 4625 user=t.osei  src=203.0.113.44 status=0xC000006A", "08:02:43 4625 user=h.tanaka  src=203.0.113.44 status=0xC000006A", "08:03:14 4624 user=c.duarte  src=203.0.113.44 type=3"],
     "What happened?", ["Five people mistyped their passwords", "One source tried many accounts, and one opened", "A server restarted"], 1, "One address, a new account every 31 seconds, then a success. People don't take turns like that. 0xC000006A means the name exists and the password was wrong.", [0, 1, 2, 3, 4], "Lock c.duarte, end the sessions, then look for the same address in the last days."),
    ("logon10", "How did they sit down?", "Windows sign-ins", ["22:14:03 4624 user=adm-kell type=5 host=SRV-ERP", "22:20:55 4624 user=adm-kell type=10 host=SRV-ERP src=10.4.7.88", "22:21:02 4672 user=adm-kell host=SRV-ERP"],
     "Which line shows a person working on the server through remote desktop?", ["The first, type 5", "The second, type 10", "The third, 4672"], 1, "Type 10 is a remote interactive sign-in. Type 5 is a service starting. 4672 only says that the session has powerful rights.", [1], "Find out who sits at 10.4.7.88."),
    ("cleared", "The missing hour", "Windows security log", ["02:58:10 4624 user=svc-old type=10 host=SRV-HR", "02:59:47 1102 user=svc-old The audit log was cleared", "03:40:12 4634 user=svc-old host=SRV-HR"],
     "Which line can't be ordinary work?", ["4624, a sign-in at night", "1102, the log was cleared", "4634, the sign-off"], 1, "1102 means someone wiped the security log. A service account has no reason to do it, and neither does an administrator at three in the morning.", [1], "Read the copy on the central log server. It can't be wiped from here."),
    ("group", "A quiet promotion", "Windows security log", ["13:02:11 4720 new account 'print_svc2' by adm-roth", "13:02:40 4732 'print_svc2' added to Administrators on SRV-PRINT", "13:03:05 4724 password of 'print_svc2' reset by adm-roth", "13:10:00 4634 adm-roth signed off"],
     "What should you check first?", ["Whether adm-roth has a change for this account", "Whether the printer has paper", "Whether 4634 means a crash"], 0, "A new account became a local administrator within 29 seconds. That may be planned. The change calendar and a call to the person behind adm-roth decide it.", [0, 1], "No change found? Disable the account and treat adm-roth as stolen."),
    ("lockout", "Locked again", "Windows security log", ["07:55:01 4740 user=s.byrne caller=LAP-139", "08:25:01 4740 user=s.byrne caller=LAP-139", "08:55:01 4740 user=s.byrne caller=LAP-139", "09:25:01 4740 user=s.byrne caller=LAP-139"],
     "What is the most likely cause?", ["Someone guesses by hand", "A program on LAP-139 still uses the old password", "The directory server is broken"], 1, "Exactly every 30 minutes, from the person's own laptop: that is a machine's rhythm. A saved password in a mail program or a mapped drive is the usual suspect.", [0, 1, 2, 3], "Ask when the password was changed, then clean the saved one on LAP-139."),
    ("web404", "Someone tries the doors", "Web server", ["203.0.113.9 GET /admin 404", "203.0.113.9 GET /backup.zip 404", "203.0.113.9 GET /old/ 404", "203.0.113.9 GET /test/ 404", "203.0.113.9 GET /export.csv 200 48211904"],
     "Which line matters most?", ["The first 404", "All of them equally", "The last one, status 200"], 2, "Automated guessing is daily weather. The last request worked and sent about 48 MB.", [4], "Take export.csv off the server, and find out what was in it."),
    ("web500", "Errors after a change", "Web server", ["14:00:02 release 2.8 finished", "14:00:09 198.51.100.4 POST /checkout 500", "14:00:11 198.51.100.61 POST /checkout 500", "14:00:15 192.0.2.17 POST /checkout 500", "14:00:20 192.0.2.80 GET /products 200"],
     "Attack or something else?", ["An attack from three addresses", "The release broke the checkout", "Not enough information, ignore it"], 1, "Different customers, one page, starting seven seconds after a release. Go back to the previous version, then look for the error.", [0, 1, 2, 3], "Tell the release owner, not the incident team."),
    ("dns", "A strange kind of question", "Name server", ["10.4.2.31 A k3v9q0x1.stat-node.example", "10.4.2.31 A p7m2z8w4.stat-node.example", "10.4.2.31 A u1c6t5r9.stat-node.example", "10.4.2.40 A intranet.haldenprint.example"],
     "Why is 10.4.2.31 worth a look?", ["It asks for new random names under one domain", "It uses the name server", "It asks for the intranet"], 0, "Random names under one domain can be a way to carry data out, or a program calling home. Some honest services do it too, so look at the computer before you judge.", [0, 1, 2], "Find the program on that computer that asks."),
    ("fwdeny", "Who is knocking?", "Firewall", ["DENY 198.51.100.7 to 10.4.0.5 port 3389", "DENY 198.51.100.9 to 10.4.0.5 port 3389", "ALLOW 10.4.2.31 to 10.4.0.5 port 3389", "DENY 203.0.113.20 to 10.4.0.5 port 3389"],
     "One line deserves your time. Which?", ["The first DENY", "The ALLOW from inside", "The last DENY"], 1, "The denied ones were stopped at the door. A laptop from inside opening remote desktop on a server is the question: does that person administer servers?", [2], "Look up who uses 10.4.2.31."),
    ("mfa", "Tired of tapping", "Cloud sign-ins", ["23:02 e.sorli password ok, second step refused", "23:03 e.sorli password ok, second step refused", "23:04 e.sorli password ok, second step refused", "23:06 e.sorli password ok, second step approved, new device"],
     "What do you do?", ["Nothing, the second step worked", "End the sessions, reset the password, call the person", "Send a reminder next week"], 1, "The password was already known. After three refusals somebody tapped approve, perhaps to make it stop.", [0, 1, 2, 3], "Switch to number matching or a passkey for this group."),
    ("task", "A new appointment", "Windows security log", ["11:30:02 4698 task '\\Updates\\Daily' created by svc-deploy, file C:\\Program Files\\Deploy\\run.exe", "11:42:19 4698 task '\\SysCheck' created by l.keller, file C:\\Users\\Public\\chk.exe", "12:00:00 4624 user=svc-deploy type=4"],
     "Which task looks wrong?", ["'Daily' by svc-deploy", "'SysCheck' by l.keller", "Neither"], 1, "An ordinary person creates a task that runs a file from the public folder, where everyone can write. The other one runs from a protected folder under the deploy account. Type 4 is just a task starting.", [1], "Isolate the computer, keep a copy of the file for the investigators."),
    ("bytes", "Heavier than usual", "Proxy", ["mon LAP-205 to files.example 40 MB", "tue LAP-205 to files.example 38 MB", "wed LAP-205 to files.example 44 MB", "thu LAP-205 to upload-box.example 9,700 MB", "fri LAP-205 to files.example 41 MB"],
     "What stands out, and why?", ["Friday, because it is the weekend soon", "Thursday: new destination and 200 times the size", "Nothing, uploads are normal"], 1, "Compare with the person's own habit. Both the place and the size are new on the same day.", [3], "Ask the person's manager before you ask the person."),
    ("times", "Two clocks", "Two servers", ["SRV-WEB1 (UTC) 09:15:00 file 'price.php' changed", "SRV-VPN (UTC+2) 11:14:20 remote sign-in user=vendor-7", "SRV-WEB1 (UTC) 11:14:00 health check ok"],
     "Which event came right before the file changed?", ["The health check", "The remote sign-in of vendor-7", "None, they are hours apart"], 1, "11:14:20 in UTC+2 is 09:14:20 UTC, 40 seconds before the change. Always bring the clocks together first.", [0, 1], "Write every timeline in UTC."),
    ("unknown", "Names that don't exist", "Windows sign-ins", ["4625 user=admin1 status=0xC0000064", "4625 user=backup status=0xC0000064", "4625 user=scanner status=0xC0000064", "4625 user=j.whitlock status=0xC000006A"],
     "What does the last line tell you?", ["The same as the others", "This name exists here, the password was wrong", "The account is locked"], 1, "0xC0000064 means no such user, 0xC000006A means the user exists and the password was wrong. A locked account would say 0xC0000234.", [3], "Check that this account has a second step."),
]
BY_ID: typing.Any = {d[0]: d for d in DRILLS}


def refs():
    return [d[0] for d in DRILLS]


def today_ref(day=None):
    return DRILLS[(day or datetime.date.today()).toordinal() % len(DRILLS)][0]


def free(ref):
    return True


def meta(ref):
    d = BY_ID.get(ref)
    return None if d is None else {"id": ref, "title": d[1], "line": d[2], "minutes": 2}


def start(ref):
    return {"pick": None}


def view(ref, s):
    d = BY_ID[ref]
    i = refs().index(ref)
    v = dict(meta(ref), lines=d[3], q=d[4], options=random.Random(ref).sample([{"i": k, "t": t} for k, t in enumerate(d[5])], len(d[5])), pick=s["pick"], seconds=SECONDS, next=refs()[(i + 1) % len(DRILLS)], source=list(SOURCE), done=bool(s.get("done")))
    if s["pick"] is not None:
        v.update(right=d[6], why=d[7], key=d[8], then=d[9])
    return v


def act(ref, s, action, d):
    x = BY_ID[ref]
    if action != "pick" or s["pick"] is not None:
        return "That step isn't open right now."
    if not isinstance(d.get("i"), int) or not 0 <= d["i"] < len(x[5]):
        return "Choose an answer."
    s["pick"], s["done"], s["score"] = d["i"], True, 100 if d["i"] == x[6] else 0
    return None


def problems():
    return ["log " + d[0] for d in DRILLS if not 0 <= d[6] < len(d[5]) or [k for k in d[8] if k >= len(d[3])]]
