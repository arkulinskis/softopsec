"""Staff training kit: one practical hour that a small firm can run itself. The page shows the plan to everyone; the full
speaker notes, exercise cards, handout and follow-up mail belong to lifetime access.
Built on what research and the NCSC say: training alone changes little (UC San Diego 2025: 19,500 staff, eight months, about
2 percent difference), so the hour is about reporting early and about routines that work, never about blame."""
import typing

from . import range_inbox as I

SOURCES = [("UC San Diego, 17 September 2025: cybersecurity training programs", "https://today.ucsd.edu/story/cybersecurity-training-programs-dont-prevent-employees-from-falling-for-phishing-scams"),
           ("NCSC: phishing attacks, defending your organisation", "https://www.ncsc.gov.uk/guidance/phishing"),
           ("CISA: guidance for small businesses", "https://www.cisa.gov/cyber-guidance-small-businesses")]
# minutes, title, one line, speaker notes
AGENDA: typing.Any = [
    (5, "Why we are here", "One promise first: nobody gets into trouble for reporting.", ["Say it in your own words: if you clicked, tell us. The first ten minutes help more than anything we can buy.", "Name the contact, {contact}, and write it where everyone can see it.", "Say honestly what training can't do. Good settings do most of the work, and you are working on those too."]),
    (10, "One true story", "Read the month's breach story aloud and ask where it could have stopped.", ["Read the steps and leave out the end.", "Let everyone choose one moment. There is no wrong choice.", "Finish with the question: who would have noticed this at {org}?"]),
    (20, "Mail on the table", "Eight printed messages, groups of three, one decision each.", ["Hand out the cards. Each group sorts them: report, or simply mail.", "Ask for the part that decided it, not only for the answer.", "Several cards are ordinary mail. Praise the groups that leave them alone, because false alarms cost time as well."]),
    (10, "The payment call", "Practise calling back before bank details change.", ["Two people play a supplier and an accountant. The supplier is friendly and in a hurry.", "The accountant ends the call politely and dials the number from the files.", "Agree on the sentence everyone may use: I'll call you back on the number we have."]),
    (10, "How we report", "Everybody does it once, on their own device.", ["Each person sends {contact} a test report now, with the word TEST.", "Look together at what arrives and who answers.", "Agree what happens outside office hours."]),
    (5, "Two things for this week", "Second sign-in step on, and one old habit gone.", ["Check together that the second step is on for mail.", "Each person writes down one thing to change this week.", "Thank people, and say when you will tell them how it went."]),
]
CARDS = ["m01", "m02", "m06", "m07", "m09", "m12", "m14", "m17"]


def outline():
    return [{"min": m, "title": t, "line": l} for m, t, l, _n in AGENDA]


def build(org, contact, date):
    f = {"org": org or "our firm", "contact": contact or "the IT contact"}
    plan = ["# One practical hour: security at " + f["org"], "", "Date: " + (date or "to be set"), "Report to: " + f["contact"], ""]
    clock = 0
    for m, t, l, notes in AGENDA:
        plan += ["## %d to %d min: %s" % (clock, clock + m, t), "", l, ""] + ["- " + n.format(**f) for n in notes] + [""]
        clock += m
    cards, key = [], ["# Answers for the speaker", ""]
    for i, mid in enumerate(CARDS):
        m = I.BY_ID[mid]
        cards.append({"n": i + 1, "parts": [{"k": k, "t": t} for k, t in I.parts(m).items()]})
        key += ["%d. %s. %s" % (i + 1, "Report it" if m[8] else "Simply mail", " ".join(list(m[9].values()) + [m[10]]))]
    handout = ["# On your desk", "", "1. Something odd? Tell %s at once. Nobody gets into trouble for reporting." % f["contact"], "2. Bank details change only after a call to a number we already have.",
               "3. Never read out a sign-in code, and never approve a sign-in you didn't start.", "4. Read the address from the right: the part before the first slash decides.", "5. Clicked already? Don't delete anything. Call."]
    mail = ["Subject: Thank you, and two things for this week", "", "Hello everyone,", "", "thank you for the hour. Two things for this week: check that your second sign-in step is on, and try the one habit you wrote down.",
            "", "If something looks odd, tell %s. Early and wrong is better than late and right." % f["contact"], "", "In four weeks we'll tell you how many reports came in and what we changed because of them."]
    sheet = ["# Attendance", "", "Session: One practical hour, " + f["org"], "Date: " + (date or "____________"), "Speaker: ____________", ""] + ["%d. Name ____________________  Signature ____________________" % (i + 1) for i in range(20)]
    return {"docs": [{"id": "plan", "title": "Plan and speaker notes", "text": "\n".join(plan)}, {"id": "key", "title": "Answers for the speaker", "text": "\n".join(key)},
                     {"id": "handout", "title": "Handout for every desk", "text": "\n".join(handout)}, {"id": "mail", "title": "Mail for the day after", "text": "\n".join(mail)},
                     {"id": "sheet", "title": "Attendance sheet", "text": "\n".join(sheet)}], "cards": cards}


def problems():
    n = sum(a[0] for a in AGENDA)
    return ([] if n == 60 else ["kit: %d minutes" % n]) + ["kit card " + c for c in CARDS if c not in I.BY_ID]
