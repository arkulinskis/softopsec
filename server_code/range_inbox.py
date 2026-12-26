"""Phishing inbox: 20 short invented messages. The learner marks the parts that decide it, then reports it or lets it pass.

The lesson is spotting clues. Every sender, brand and address is invented (.example names), links go nowhere, and the texts
are kept short and plain on purpose: they are exercise cards, not templates.
MESSAGES: (id, from name, from address, subject, [sentences], link text, link address, attachment, bad?, {part: clue}, lesson)
parts: from, subject, s0..s3 (sentences), link, file
"""
import typing

NEEDS_PERMISSION = False
YOU = "You work at Halden Print, a printing firm of 60 people. Your domain is haldenprint.example. Mira Voss is your director, Tom Ekberg runs IT."

MESSAGES: typing.Any = [
    ("m01", "Halden Print IT", "it-support@haldenprint-desk.example", "Your password ends today", ["Your password ends today at 17:00.", "Keep your current password with the button."], "Keep my password", "haldenprint-desk.example/keep", "", True,
     {"from": "The address isn't haldenprint.example. It only looks like it.", "s1": "No IT team keeps passwords by button.", "link": "It leads outside the company."}, "Read the part right before the first slash, from right to left."),
    ("m02", "Tom Ekberg", "t.ekberg@haldenprint.example", "Printers off on Thursday 18:00", ["We update the print server on Thursday from 18:00 to 20:00.", "You don't have to do anything."], "", "", "", False, {}, "Right address, no request, nothing to click."),
    ("m03", "Mira Voss", "mira.voss.director@freepost.example", "Are you at your desk?", ["I'm in a meeting and need a favour.", "Don't call, just answer here."], "", "", "", True,
     {"from": "A private mail service, not the company.", "s1": "It asks you not to check with a call."}, "When a message forbids a check, do the check."),
    ("m04", "Parcelway", "tracking@parcelway.example", "Your parcel arrives tomorrow", ["Parcel 7741-20 arrives tomorrow between 9 and 12.", "You asked for updates by mail."], "Follow the parcel", "parcelway.example/t/774120", "", False, {}, "The link and the sender match, and it asks for nothing."),
    ("m05", "Parcelway", "service@parcelway-fee.example", "Small customs fee open", ["Your parcel waits for a fee of 1.99.", "It goes back after 12 hours."], "Pay now", "parcelway-fee.example/pay", "", True,
     {"from": "The real firm uses parcelway.example.", "s0": "A tiny fee is a reason to ask for card details.", "s1": "Pressure by a short deadline.", "link": "Another address than the real firm."}, "Open the firm's own page yourself and look there."),
    ("m06", "Brightline Paper, accounts", "accounts@brightlinepaper.example", "New bank details from this month", ["Please use our new account for the open invoices.", "The details are in the letter."], "", "", "new-account.pdf", True,
     {"s0": "A change of bank details always needs a call to a number you already have.", "file": "The letter proves nothing, anyone can write one."}, "The address is right this time. A supplier's mailbox may be in somebody else's hands, so only a call decides."),
    ("m07", "Brightline Paper, accounts", "accounts@brightlinepaper.example", "Invoice 20418", ["Here is the invoice for your order of 3 March.", "Bank details as always."], "", "", "invoice-20418.pdf", False, {}, "An order you know, the usual account and the usual sender."),
    ("m08", "Cloudshelf", "no-reply@cloudshelf.example", "Mira shared 'Budget' with you", ["Mira Voss shared a file with you.", "Only people at Halden Print can open it."], "Open in Cloudshelf", "cloudshelf.example/f/budget", "", False, {}, "The firm's own file service, with its own address. If you wonder about the file, ask Mira."),
    ("m09", "Cloudshelf", "share@cloudshelf.example", "Document waiting", ["A document is waiting for you.", "Sign in with your mail password to read it."], "Read document", "cloudshelf.example.view-docs.example/login", "", True,
     {"link": "The real owner of this address is view-docs.example. The first part is decoration.", "s1": "No file service needs your mail password.", "s0": "No name, no file name."}, "The end of the address before the first slash decides, not the beginning."),
    ("m10", "Sign-in check", "notice@haldenprint.example", "New sign-in to your account", ["We saw a sign-in from a new device at 09:12.", "If it was you, there is nothing to do. If not, call IT on extension 40."], "", "", "", False, {}, "It gives you a known way to react and no link."),
    ("m11", "Security desk", "alert@account-guardian.example", "14 sign-in requests refused", ["Someone keeps trying to get in.", "Approve the next request on your phone to stop it."], "", "", "", True,
     {"s1": "Approving lets them in. Only approve what you started yourself.", "from": "Not your company, and not a service you use."}, "Requests you didn't start mean that someone has your password. Refuse, then change it."),
    ("m12", "Ilse Brandt, Human Resources", "i.brandt@haldenprint.example", "Holiday plan: last week to enter", ["Please enter your summer holiday by Friday.", "You'll find the plan where it always is, on the intranet."], "", "", "", False, {}, "A deadline isn't a clue by itself. It sends you to a place you know."),
    ("m13", "Human Resources", "hr@haldenprint.example.staff-forms.example", "Pay adjustment, please confirm", ["Your pay adjustment is ready.", "Confirm your bank details in the form."], "Open the form", "staff-forms.example/pay", "", True,
     {"from": "The address ends in staff-forms.example.", "s0": "A pleasant surprise lowers your guard.", "s1": "Pay office staff already have your details."}, "Good news is a lure as often as a threat is."),
    ("m14", "Nordlicht Events", "tickets@nordlicht-events.example", "Your ticket for the Print Fair", ["Thanks for your booking, here is your ticket.", "Bring it on paper or on your phone."], "", "", "ticket-printfair.pdf", False, {}, "You booked it last week. An attachment you expect, from the sender you expect it from."),
    ("m15", "Scanner 2nd floor", "scanner@haldenprint.example", "Scan from Scanner 2nd floor", ["1 page, 10:42."], "", "", "scan_1042.pdf", False, {}, "Internal address, and you scanned a page at 10:42."),
    ("m16", "Scanner", "scan@office-devices.example", "You received a scan", ["Open the attached page to see your scan.", "Switch on editing if it stays empty."], "", "", "scan.docm", True,
     {"file": "A document with a program inside (.docm). Scanners send PDF files.", "s1": "It asks you to switch off a protection.", "from": "Your scanner has a company address."}, "A document that needs you to switch something on wants to run something."),
    ("m17", "Tom Ekberg", "t.ekberg@haldenprint.example", "Can you read me the code?", ["I'm setting up your account again.", "Send me the six numbers you'll get in a minute."], "", "", "", True,
     {"s1": "Sign-in codes are for you alone. Nobody in IT needs one."}, "The sender can be right and the request still wrong: Tom's mailbox may be in other hands. Call him."),
    ("m18", "Ledgerly", "billing@ledgerly.example", "Receipt for your subscription", ["Paid: 24.00 for March.", "This is a receipt. No action needed."], "See receipt", "ledgerly.example/r/2209", "", False, {}, "Your firm uses Ledgerly and the link goes to Ledgerly."),
    ("m19", "City of Halden", "permits@cityofhalden.example", "Your loading zone permit", ["Your permit for the loading zone is ready.", "Collect it at desk 4, or we send it by post."], "", "", "", False, {}, "You applied for it, and it asks for nothing."),
    ("m20", "Survey team", "hello@quickpoll-prize.example", "Two minutes, one prize", ["Your firm was chosen for a survey.", "Scan the code with your own phone to take part."], "", "", "qr-code.png", True,
     {"s1": "A code on your private phone gets around the firm's protection.", "from": "You don't know this sender.", "s0": "A prize for nothing."}, "A square code is a link you can't read. Treat it as one."),
]
BY_ID: typing.Any = {m[0]: m for m in MESSAGES}
ROUND = 10


def refs():
    return ["morning", "afternoon"]


def free(ref):
    return True


def meta(ref):
    if ref not in refs():
        return None
    return {"id": ref, "title": "Morning mail" if ref == "morning" else "Afternoon mail", "minutes": 6, "line": "Ten messages. Decide what goes to IT and what is simply mail."}


def _ids(ref):
    half = [m[0] for i, m in enumerate(MESSAGES) if (i % 4 in (0, 1)) == (ref == "morning")]
    return half


def start(ref):
    return {"acts": {}}


def parts(m):
    p = {"from": "%s <%s>" % (m[1], m[2]), "subject": m[3]}
    p.update({"s%d" % i: t for i, t in enumerate(m[4])})
    if m[5]:
        p["link"] = "%s (leads to %s)" % (m[5], m[6])
    if m[7]:
        p["file"] = m[7]
    return p


def view(ref, s):
    msgs: typing.Any = []
    for mid in _ids(ref):
        m, a = BY_ID[mid], s["acts"].get(mid)
        x: typing.Any = {"id": mid, "name": m[1], "subject": m[3], "parts": [{"k": k, "t": t} for k, t in parts(m).items()], "done": bool(a)}
        if a:
            x.update(mine=a["bad"], bad=m[8], right=a["bad"] == m[8], marks=a["marks"], clues=[{"k": k, "t": t} for k, t in m[9].items()], lesson=m[10],
                     hit=len([k for k in a["marks"] if k in m[9]]))
        msgs.append(x)
    v: typing.Any = dict(meta(ref) or {}, you=YOU, messages=msgs, done=bool(s.get("done")))
    if s.get("done"):
        judged = [x for x in msgs if x["done"]]
        bad = [x for x in judged if x["bad"]]
        v.update(right=len([x for x in judged if x["right"]]), of=len(judged), missed=len([x for x in bad if not x["right"]]),
                 false=len([x for x in judged if not x["bad"] and not x["right"]]), clues=sum(x["hit"] for x in bad), clues_of=sum(len(x["clues"]) for x in bad))
    return v


def act(ref, s, action, d):
    if action != "decide":
        return "That step isn't open right now."
    m = BY_ID.get(d.get("id"))
    if m is None or m[0] not in _ids(ref):
        return "That message isn't in this mailbox."
    if m[0] in s["acts"]:
        return "You have already decided this one."
    marks = [k for k in (d.get("marks") or []) if k in parts(m)][:8]
    if not isinstance(d.get("bad"), bool):
        return "Choose what to do with it."
    if d["bad"] and not marks:
        return "Mark at least one part that made you decide. IT will ask."
    s["acts"] = dict(s["acts"], **{m[0]: {"bad": d["bad"], "marks": marks}})
    if len(s["acts"]) == len(_ids(ref)):
        s["done"] = True
        s["score"] = int(round(100.0 * len([1 for k, a in s["acts"].items() if a["bad"] == BY_ID[k][8]]) / len(s["acts"])))
    return None


def problems():
    bad = ["inbox %s: clue on a part that isn't there" % m[0] for m in MESSAGES if [k for k in m[9] if k not in parts(m)] or bool(m[9]) != m[8]]
    bad += ["inbox %s: address outside .example" % m[0] for m in MESSAGES if not m[2].endswith(".example") or (m[6] and ".example" not in m[6])]
    for r in refs():
        n = len([1 for i in _ids(r) if BY_ID[i][8]])
        if len(_ids(r)) != ROUND or not 4 <= n <= 6:
            bad.append("inbox %s: %d messages, %d bad" % (r, len(_ids(r)), n))
    return bad
