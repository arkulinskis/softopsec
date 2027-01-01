"""What lifetime access means in THIS app (Lifetime.py is the same in every app; this file is the app's own).

    PRICE      whole dollars, paid once
    APP_NAME   shown on the offer and on the Stripe receipt
    FREE       what everyone gets (shown on the offer, so people see what they keep)
    PAID       what the payment unlocks (shown on the offer); keep each line short
    CAPS       fair-use limits for lifetime buyers per month, e.g. {"scans": 20} (check with Lifetime.within_cap)
    FREE_CAPS  the same limits for free users, e.g. {"scans": 3}
The locks are in Range.py (machines, long shifts, staff kit). Accounts from before the sale keep everything.
"""
PRICE = 39
APP_NAME = "SoftOpSec"
FREE = ["The whole course: 10 programs, exams and certificates", "The six labs, with the fix and the proof", "Three practice machines and two alert shifts",
        "The office, the inboxes, log drills, breach stories and the interview route"]
PAID = ["214 recordings: the course read aloud, 10 hours",
        "Five more practice machines, from remote access to a Windows directory", "Six long alert shifts: 60 simulated minutes, 22 alerts each",
        "The staff training kit: plan, speaker notes, cards, handout and mail"]
CAPS = {}
FREE_CAPS = {}
