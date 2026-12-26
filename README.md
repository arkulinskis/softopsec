# SoftOpSec

**SoftOpSec** (software operational security) is a free, deeply researched training and certification site for
offensive and defensive cybersecurity: penetration testing, vulnerability scanning, SQL injection and the other web
attacks, Active Directory, cloud and supply chain attacks, social engineering, exploit development, and the detection
and incident response that stops them. It is for beginners and career changers, developers who want to break their
own apps, IT admins and SOC analysts moving into pentesting, and leads who need to talk security as a peer. Someone who
finishes it can explain, test for and fix the attacks a working pentester meets. It teaches through short sourced
briefings, spaced-repetition drills, "Solid move or red flag?" judgement calls, written engagement scenarios with
rubrics, six simulated in-browser labs, 24 real breach case files and self-assessed final exams with verifiable
certificates. Look: "Ops Console" (dark SOC, IBM Plex Sans + Mono, signal blue #3D8BFD, alarm orange #FF6B3D). Built on
[Anvil](https://anvil.works) as native Anvil Forms (Python + HTML templates, a layout, custom components, RepeatingPanels).

- **App repo:** github.com/arkulinskis/softopsec (branch `master`). Anvil pulls `master`.
- **Live:** https://softopsec.yourupskill.com (planned address on the YourUpskill academy; the Anvil project is made by the user)
- **Siblings:** Dealcraft, QA Mastery, Product Expert, AI Expert. The learning engine (Learning/Exams/Credentials, Check,
  Studio, Loops, Plan, Drill/Rubric components, the labs frame) was ported from Dealcraft; content, look, hero, labs,
  clinic rules, Engagement Day, cases and Library are new.

**Safety line (keep it):** the content is written in a defensive framing. Each attack is taught as root cause, how a
tester confirms it (in prose), the evidence a report needs, prevention and detection; there are no payload strings,
exploit commands or step-by-step exploitation recipes. The labs are simulations of fictional systems in the browser:
nothing real is scanned or attacked, and user input is never inserted as HTML. Every scenario says "authorized test".

## What it does

**For everyone (no account needed):**
- **Landing page** (`#landing`): a 3D office (Components/OfficeScene, `theme/assets/so-office.js`) with three plans for an
  invented 20-person firm, worked out by the same model as `#office`; the first practice machine; the practice list;
  the 10 programs, the 6 labs, the attack path (Components/AttackMap) with 3 case files, a sample certificate and an FAQ.
- **Practice** (`#practice`), all invented systems and all decided on the server (`Range.py` plus one `range_*.py` each;
  shown by Components/RangeStage and `theme/assets/so-range.js`, text only, never HTML):
  - *Permission first* (`#permission`): who may allow a test, four laws with sources, six cases. It opens the machines.
  - *Practice machines* (`#machines/<id>`): 8 systems; inspect, report, repair, re-check, download the report.
  - *Alert desk* (`#shift/<id>`): 2 short and 6 long shifts with a simulated clock and a debrief.
  - *Small office hardening* (`#office`): 18 measures, 3,500 euros, 40 hours; the attack path is computed (`range_office.py`).
  - *Phishing inbox* (`#inbox/morning`, `#inbox/afternoon`), *Log drills* (`#logs`), *Breach stories* (`#stories`, one per
    month from public reports), *Interview route for administrators* (`#route`), *Staff training kit* (`#kit`).
  - Each of the six labs ends with *Close it and prove it* (`range_prove.py`).

  Guests' progress lives in the session and moves into the account at sign-in (table `practice_runs`).
- **Programs** (`#tracks`, `#tracks/<id>`): 10 programs x 4 modules + a capstone each:
  1. *Security Foundations* (fnd): the whole field in one sitting; networking for hackers; Linux and Windows for
     security; cryptography in practice (lab: hash).
  2. *Recon and Vulnerability Scanning* (rec): passive recon and OSINT; active scanning with Nmap (lab: scan);
     vulnerability scanning and management; penetration testing methodology.
  3. *Web Security: Injection Flaws* (web): how web apps work, for attackers; SQL injection (lab: sqli); XSS (lab: xss);
     the other injections.
  4. *Web Security: Access and Logic* (wsa): authentication; broken access control and IDOR (lab: idor); SSRF and
     cross-site attacks; API security, JWTs and business logic (lab: jwt).
  5. *Network and Active Directory Pentesting* (net): network services; Active Directory; privilege escalation;
     post-exploitation, lateral movement and pivoting.
  6. *Cloud, Containers and Supply Chain* (cld): cloud IAM; containers and Kubernetes; supply chain attacks; DevSecOps.
  7. *Social Engineering, Wireless and Physical* (hum): social engineering; wireless; physical, hardware and IoT; mobile.
  8. *Defense, Detection and Response* (dfn): hardening; logging and detection engineering; incident response; threat
     intelligence and hunting.
  9. *Exploits, Reversing and Malware* (exp): memory corruption and mitigations; reverse engineering; malware analysis in
     a safe lab; fuzzing, research and disclosure.
  10. *The Security Professional* (pro): the pentest report; AI security; frameworks, regulation and risk; career,
     certifications and the expert voice.
  Foundations + any five specialist certificates earns **Certified Security Professional** (code CSP).
- **Module briefings** (`#module/<id>`): briefing, Do / Avoid, case files, sources, further reading, and the lab where
  there is one.
- **Labs** (`#labs`, `#labs/<id>`), all simulated in the browser (theme/assets/px-labs.js, Node test
  tools/testing/test_labs.js): *Crack-time calculator* (hash: MD5 vs SHA-256 vs bcrypt vs Argon2 on 8 GPUs, length,
  breached-password blocking), *Network recon terminal* (scan: an Nmap simulator over 10.10.20.0/24 with a forgotten
  Redis on 16379; refuses out-of-scope targets), *SQL injection login* (sqli: a tiny SQL evaluator, then the
  parameterized fix), *Stored XSS comment box* (xss: never inserts HTML; output encoding and CSP toggles), *Broken
  access control API* (idor: invoice API, then the ownership check), *JWT forgery* (jwt: pure-JS HMAC; alg none and a
  weak secret vs a hardened verifier).
- **Case files** (`#cases`): 24 sourced breaches: Equifax, Capital One, SolarWinds, Log4Shell, MOVEit, Colonial
  Pipeline, NotPetya, WannaCry, Target, Stuxnet, Heartbleed, Uber 2022, MGM, Change Healthcare, xz utils, CrowdStrike
  2024, Snowflake, Twitter 2020, Mirai, Operation Aurora, Marriott, LastPass, Sony Pictures, Bybit.
- **The Library** (`#library`): 110 courses and labs (PortSwigger Web Security Academy, TryHackMe, OverTheWire,
  picoCTF, Juice Shop), books, standards (OWASP, NIST, MITRE ATT&CK, CIS), tools and talks, filtered by program.
- **Threat Sense Check** (`#check`): 20 solid-move-or-red-flag calls (two per program), scored on the server, a radar
  by program and a shareable result link.
- **Report Clinic** (`#studio`): rule-based, sourced margin notes (client_code/redpen.py) on a pentest finding (title,
  severity + CVSS v4.0, asset, evidence, impact, fix, references) or an incident runbook (contain, eradicate, recover).
  Three practice briefs (a dental portal SQL injection, an invoice API IDOR, a ransomware Monday at a physio clinic);
  "My own" stays on the device.
- **Verify** (`#verify/<code>`) and **certificates** (`#certificate/<code>`), codes `SOS-<PROGRAM>-<YEAR>-<6>`.

**For members:** dashboard with streak, rank (Script Reader to Security Architect), due reviews and the next step;
spaced-repetition review; challenges with model answers and rubrics; final exams; credentials (LinkedIn, copy link,
Honour Roll opt-in); a week-by-week study plan from background (new, developer, IT admin, analyst, lead), goal
(pentest, appsec, defend, lead) and hours; **Engagement Day** (`#loop`): one engagement in four timed rounds (scoping and
recon, the way in, escalation, the readout) with client-side personas, three formats (web app test, internal network
test, cloud incident) and a verdict from Booked again to Contract ended.

**For admins:** overview, users, feedback, credentials (revoke), demo data, status report.

Feedback: Prepsto link `396vkvt` ("Submit feedback" in the footer).

## Setting it up in Anvil (once)

1. Anvil editor: **Create app → Clone from GitHub**, paste `https://github.com/arkulinskis/softopsec`.
2. Check the **Users** service (email + password, Continue with Google, sign-up on).
3. Accept the **Schema Mismatch** alert with **"The schema of the source code is correct"**.
4. **App Secrets**: create `admin_emails` = your email (never written in the code). Run it, sign in with **Continue with
   Google** using that email (it becomes the admin), then **Publish**.
5. Admin status report (users, rows, errors): `/_/api/admin/status` while signed in as an admin.
6. Lifetime access ($39 once, optional; what it covers is in `server_code/lifetime_config.py`): everything stays free until you add the App Secret `stripe_secret_key`.
   Gate a paid feature with `lifetime.gate("Name")` (client) and `Lifetime.unlocked(user)` (server); review buyers
   in Admin → Lifetime sales. Steps: `APP_MAKER/money/lifetime/STRIPE_SETUP.md`.

<!-- libraries:start -->
## Libraries and outside services

What this project uses besides its own code. Generated by `APP_MAKER/tools/libraries.py`; to change it, edit `APP_MAKER/libraries/catalog.py` and re-run the script.

| Name | How it gets in | Used here for |
|---|---|---|
| [YouTube embeds](https://developers.google.com/youtube/player_parameters) | Outside web service | Plays a YouTube video inside the page (the privacy-friendlier youtube-nocookie address). |
| [Stripe Payment Links](https://stripe.com/payments/payment-links) | Outside web service | A ready-made Stripe checkout page for one product or price, shared as a link. |
| [Google Fonts](https://fonts.google.com) | Loaded from a CDN | IBM Plex Mono, IBM Plex Sans |

**Built into the browser:** localStorage, Clipboard.

**Anvil platform:** Anvil, Anvil Data Tables, Anvil Email, Anvil JS bridge (anvil.js), Anvil Secrets, Anvil Users, Anvil Google service, Anvil HTTP, Anvil timezones (anvil.tz), Anvil Media.

**Build and test tools (not shipped):** axe-core, Node.js, Headless Chrome (DevTools Protocol), PyYAML.

<!-- libraries:end -->

## Working on it

See `.claude/skills/softopsec/SKILL.md`. In short:

```
python tools/check.py                    # Anvil's validator, JS syntax, asset hashes, server tests -> ALL CHECKS PASSED
python -I tools/content_check.py         # the content files against tools/CONTENT_BRIEF.md
python -I tools/build_figs.py            # module diagrams -> theme/assets/sos-figs.js (then python tools/assets.py)
node tools/testing/test_labs.js          # the six lab engines -> LAB ENGINE TESTS PASSED
python -I tools/ui_test.py               # the real app in the Anvil App Server (Docker) driven by headless Chrome
python -I tools/ui_test.py --shots DIR   # + screenshots of every page (desktop/phone, light/dark, guest/member)
git push origin master                   # deploy
```

## Project layout

```
client_code/    startup.py, router.py, state.py, px.py, redpen.py, auth.py, legal.py; Layouts/Shell, Pages/*, Components/*, Items/*, Dialogs/*
server_code/    Range.py + range_*.py, Machines.py (practice),
                content_*.py (10 programs, cases, Library), Curriculum, Learning, Exams, Credentials, Check, Studio, Loops, Plan, Labs,
                DemoData, Accounts, Admin, Feedback, SchemaCheck, legal_server
theme/assets/   app.css, px-kit.js (diagrams, attack map, seal, certificate, radar), px-labs.js, sos-figs.js (generated),
                app-kit.js, theme.css (spinner), icon.svg + PNG icons
tools/          check.py, content_check.py, CONTENT_BRIEF.md, build_figs.py, assets.py, ui_test.py + ui/, live/drive.mjs, testing/
```
