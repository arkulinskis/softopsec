---
name: softopsec
description: Context, workflow and recipes for SoftOpSec (folder softopsec), the user's Anvil app built as native Anvil Forms (Python + HTML templates, a layout, custom components, RepeatingPanels). A free cybersecurity course for YourUpskill: 10 programs on pentesting, web/AD/cloud attacks and defense, simulated labs, breach case files, Report Clinic, Engagement Day and verifiable certificates. Load this before any feature request, bug fix, restyle, content change or deploy for this app.
---

# SoftOpSec: working on the app

**What it is:** SoftOpSec (software operational security), a free offensive + defensive security course on the YourUpskill academy. Learners read a sourced briefing, drill cards and solid-move-or-red-flag calls on spaced repetition, write a scenario answer against a rubric, try a simulated lab, then pass a self-assessed exam per program for a verifiable certificate. Main areas: Programs, Labs, Library, Case files, Threat Sense Check, Report Clinic, Engagement Day, Plan, Credentials. README.md lists every feature.

**Where it lives:**
- Folder `C:\Users\arkvi\Documents\CLAUDE\softopsec\` = the git clone of **github.com/arkulinskis/softopsec**, branch `master`.
  "git" layout: the folder *is* the Anvil app. Anvil pulls master; pushing is the deploy. Live (planned): https://softopsec.yourupskill.com.
- Made from `C:\Users\arkvi\Documents\CLAUDE\APP_MAKER\template-forms` (native Anvil Forms, Nov 2026). Anvil's own agent
  skills describe the same model: `client-forms`, `data-models`, `server-code`, `client-modules`, `anvil-yaml`
  (github.com/anvil-works/anvil-agent-references; see APP_MAKER/ANVIL_NOTES.md, "Native Anvil Forms").
- **README.md** lists every feature. Keep it up to date.

**What the user wants:** "not a crappy corporate anti-phishing training": real pentesting, vulnerability scanning, SQL injection and so on, deep enough that a graduate can present themselves as an expert (the user knows nothing about the topic and relies on Claude's research). Name chosen by the user: softopsec = software operational security. Look "Ops Console": dark SOC first (bg #0e1116, surface #161b22), light mode too; IBM Plex Sans + IBM Plex Mono; signal blue #3D8BFD (light #1c62eb), alarm orange #FF6B3D; 6px radius, hairline borders; loader preset scan. Claude assumes
details and builds; Claude deploys. Mobile-first: every page must fit 390 px. Light and dark.

## Workflow for any change

1. `git pull --ff-only` (Anvil commits "Edited ..." when the user changes something in the IDE; read those commits).
2. Edit: a page's template and Python side by side (`client_code/Pages/X/form_template.html` + `__init__.py`).
3. `python tools/check.py` (no -I) -> **ALL CHECKS PASSED**: Anvil's validator (`anvil validate`, type-checks every
   template and Python file against Anvil's API), JS syntax, asset hashes (`tools/assets.py`), server tests.
   Needs the Anvil CLI once: `npm install -g @anvil-works/anvil-cli`.
4. `python -I tools/ui_test.py` (Docker Desktop running) -> **ALL UI TESTS PASSED**: the folder runs as-is in the
   open-source Anvil App Server (container `softopsec-dev`) and headless Chrome walks tools/ui/flow.js, phone.js
   (true 390 px, no sideways scroll), admin.js and a11y.js (axe-core WCAG 2.2 AA on every page, light + dark, plus
   keyboard checks). Client edits show on reload; server edits need `--restart`. `--only a11y.js` runs one script.
   `--shots DIR` = screenshots of every page, desktop + phone, light + dark, guest + member: Read them.
5. Commit only your files as arkulinskis with the Co-Authored-By line; `git push origin master`.
   New tables/columns: tell the user to accept the **Schema Mismatch** alert ("The schema of the source code is correct").

## Architecture

```
anvil.yaml                 startup: module `startup`; db_schema; services; head_html (fonts, Prepsto, theme assets with ?v=)
client_code/
  startup.py               get_me, Privacy & Terms kit, router.start()
  session_guard.py         expired server session -> quiet reload at the same address (start() first in startup.py);
                           server_code/KeepAlive.py session_ping; test: python -I tools/session_test.py
  router.py                PAGES (who may open each page), NAV (main menu), _form (page -> Form), go/href/replace
  state.py                 me(), call() (expected {"ok": False} -> toast + None), toast(), store, set_attr, dates
  auth.py                  sign in / up / reset / Continue with Google / sign out
  legal.py                 Privacy & Terms (installed from APP_MAKER/legal-kit; don't edit here)
  Layouts/Shell            header + account menu + footer + phone tab bar; slot "content"; refresh(page)
  Pages/                   Landing, Auth, Home (EXAMPLE), Profile, Admin (overview, feedback, users, demo data)
  Components/              custom components (Initials = the example); wrap any JS engine here
  Items/                   RepeatingPanel item templates: NavLink, ItemCard (EXAMPLE), FeedbackRow, UserRow
  Dialogs/                 dialog Forms for alert(): AddItem (EXAMPLE)
server_code/               common.py (C.*), Accounts, Admin, DemoData, Feedback, ExampleItems (EXAMPLE), SchemaCheck
theme/assets/              app.css (tokens + pages + the role layer), icons.css (generated), app-kit.js, theme.css
                           (loading spinner), icon.svg + PNGs (tools/make_icons.py)
tools/                     check.py, assets.py, build_icons.py, make_icons.py, ui_test.py + ui/, live/drive.mjs, testing/
```

## How things are done here

- **Page** = `client_code/Pages/X/` with `<anvil-form layout="SoftOpSec.Layouts.Shell"><anvil-block slot="content">`
  and `class X(XTemplate)` taking `args=()` (the URL parts after `#x/`). Register it in router.py: `PAGES`, `_form`,
  and `NAV` if it belongs in the menu (max 4). Add its address to tools/ui/phone.js and its journey to flow.js.
- **The layout is reused between pages** (open_form keeps the Shell when the layout matches): anything in the Shell
  that depends on the user or the page goes in `Shell.refresh(page)`.
- **Navigation** = plain `<a href="#page">`; in code `router.go("page", arg)`; build links with `router.href`.
- **Static copy** = plain HTML in the template. **Text that changes** = a `Label` (role for the look).
- **Actions** = Anvil `Button` + `@handle("name", "click")`, roles `["btn", "btn-primary", "ic-plus"]`. Button roles
  are aliases of `.ui-btn` in app.css: `btn-primary`, `btn-ghost`, `btn-danger` + `btn-solid`, `btn-sm`, `btn-lg`,
  `btn-icon`, `btn-block`. Icons: role `ic-<name>` on Buttons/Links, `<i class="ic ic-<name>">` in HTML
  (names in app-kit.js `UI.ICONS`; add one there and run tools/build_icons.py).
- **Inputs** = TextBox / TextArea / DropDown / CheckBox (styled by app.css through `.ui input`, `.ui textarea`).
  Read `.text` / `.selected_value` / `.checked`; `pressed_enter` for Enter.
- **Plain HTML that changes** = `anvil:name="x"`, then `self.x.visible`, `self.x.classes["on"] = ...`,
  `self.x.style[...]`; attributes with `state.set_attr(self.x, "href", ...)`. Native clicks:
  `anvil:on-dom:click="self.x_click"` + `def x_click(self, event)`.
- **Lists** = `RepeatingPanel` + an `Items/` Form; never build repeated HTML strings. Bind fields in the item template
  (`bind:text="self.item['title']"`). Grid/flex CSS goes on the panel's items container: `.anvil-role-<role> > div`.
  Item -> page: `self.parent.raise_event("x-something", ...)` + `panel.add_event_handler("x-something", ...)`.
  Role `contents` lets a panel's items join the surrounding grid.
- **Dialogs** = a Form in `Dialogs/`, `alert(Form(...), buttons=[], role="app-dialog")`; it closes itself with
  `self.raise_event("x-close-alert", value=...)`. Yes/no: `confirm(text, title=..., buttons=[("Cancel", False), ("Delete", True)])`.
- **Toasts** = `state.toast(msg, "ok" | "error")` (Anvil Notification with roles).
- **Server calls** = `state.call("fn", ...)` for normal flows (expected `{"ok": False, "error"}` -> toast, returns None);
  a page that shows a friendly state instead (not found, private) calls `anvil.server.call` and checks `ok` itself.
  Server functions: `@anvil.server.callable(require_user=True)`, `C.require_user()` / `C.require_admin()`, ownership
  checks, return plain dicts (`C.ok(...)` / `C.fail("...")`), never other people's emails. Tables are `client: none`.
- **JavaScript** only for engines Python is too slow for (canvas, SVG drawing, WebGL, audio, maps, PDF): put it in
  `theme/assets/<name>.js`, load it in head_html (then `python tools/assets.py`), wrap it in one Python module
  (`from anvil.js import window`) and/or a `Components/` custom component. Little Hero Books is the worked example.

- **Accessibility (WCAG 2.2 AA, the legal bar; 2026-11-04)**: tools/ui/a11y.js runs axe-core on every page (light +
  dark, guest + member) and fails on serious problems; add new pages to its PUBLIC/MEMBER lists. The rules:
  - Text colours reach 4.5:1 on every surface: check new tokens (`--c-faint`, `--c-accent` used as text, status
    colours on their `-soft` fills). Text on good/bad/warn fills is `var(--c-on-status)` (white light, ink dark).
  - Every field has a name: wrap it in `<label class="ui-field"><span>Caption</span>...</label>`, or
    `state.set_control_attr(box, "aria-label", "...")` when the caption isn't a label (set it AFTER `.items` on a
    DropDown: Anvil rebuilds the select). Name/email/phone/password get `autocomplete` (set_control_attr).
  - The page's title Label is a heading: `state.heading(label, 1)` (one per page; Labels render as divs).
  - Toggle buttons say they're on: `.ui-seg` buttons get aria-pressed from the "on" class automatically (app-kit.js);
    elsewhere `state.set_control_attr(btn, "aria-pressed", ...)`. Never `role="tablist"` without real tabs.
  - Messages that appear are read out: roles msg-error/msg-note get role alert/status automatically; other changing
    Labels: `state.live(label)`. Hidden text just for screen readers: Label role `sr`.
  - When a click redraws a RepeatingPanel, keep the keyboard's place: give the item's button a `data-key` and call
    `state.refocus(panel, key)` after the event (PlanPlate's Items/Chip). Buttons have no `.focus()`: `state.focus(btn)`.
  - Images: content images get real alt text (photos: their caption); decorative ones `alt=""`; a Button icon image
    is set to alt="" automatically. Hidden anti-spam fields: `tabindex=-1`, `autocomplete=off`.

- **Design kit (2026-11-05)**: `APP_MAKER/design/README.md` is the bar for every visual change (craft floor, the
  "AI-made" tells, motion rules, worst-case data). app.css carries its CSS between `design-kit:start/end` (easing and
  duration tokens, browser surfaces, text wrapping, press feedback, gentle reduced motion): every transition uses
  `--ease-*` / `--dur-*`, no `ease-in`, no `transition: all`, no eyebrow labels, no gradient text. Checks:
  `python -I APP_MAKER/tools/design_check.py softopsec` (source; check.py prints its summary) and tools/ui/design.js
  (rendered, desktop + phone, inside ui_test.py; add new pages to its PUBLIC/MEMBER). Deliberate exceptions:
  `design-ok: <rule>` comment on the line.

## App recipes

- **Safety line (keep it):** content is written in a defensive framing: each attack = root cause, how a tester
  confirms it (prose only), the evidence a report needs, prevention and detection. No payload strings, exploit
  commands or step-by-step exploitation recipes (a writer agent was stopped by a safety check when drafting those, so
  the brief was changed, see tools/CONTENT_BRIEF.md "Ethics"). Labs simulate fictional systems in the browser; user
  input is never inserted as HTML; scenarios always say "authorized test".
- **Content** lives in server_code/content_<program>.py: `PACK = {"track", "modules" (4), "capstone"}` and `FIGS`
  (one diagram per module id and per track id). Module shape: id, title, minutes, fig (= module id), lab (optional),
  summary, briefing[], do[4], dont[4], cases[], cards[(q, a, note)] (6), calls[(statement, is_green, why)] (exactly 3,
  at least one of each; True = a seasoned tester or defender would do this), challenge{id, title, fig, situation, ask,
  model, rubric[5]}, sources[]. Program ids and files: fnd (content_foundations), rec (content_recon), web
  (content_webinj), wsa (content_webaccess), net (content_network), cld (content_cloud), hum (content_human), dfn
  (content_defense), exp (content_exploit), pro (content_pro). The writers' brief is tools/CONTENT_BRIEF.md;
  `python -I tools/content_check.py` checks every file (counts, word ranges, ids, case ids, labs, figure geometry, no
  em/en dashes, curly quotes, HTML tags or buzzwords). After a FIGS change: `python -I tools/build_figs.py` (writes
  theme/assets/sos-figs.js = window.SOS_FIGS, merged by px-kit.js) and `python tools/assets.py`. Card ids
  `<module>:c<n>` / `<module>:a<n>`: append, never reorder.
- **Facts are "as of December 2026"**: CVSS v4.0, OWASP Top 10 2025, NIST SP 800-61r3 and 800-63B-4, ATT&CK v19+,
  NIS2/DORA/CRA dates, BLS pay, OSCP+/Security+ V8. Re-check before reusing; writers flagged a few facts as
  secondary-source only (see the hand-over notes in memory `softopsec`).
- **Case files**: content_cases.py (24; tone exemplary/cautionary/mixed). Keep claims modest and sourced; say
  "reported" where sources differ.
- **Library**: content_library.py tuples (id, title, by, kind, cost, url, tracks incl. "start", why) + `RES_BY_ID` +
  `public()`. Plan.WARMUP points at library ids. Careful: library id `wsa` (Web Security Academy) is spelled like the
  track id `wsa`.
- **Labs**: Labs.LABS (server list) + theme/assets/px-labs.js (`PX.lab(el, id, onDone)`; root classes .lab-hash,
  .lab-scan, .lab-sqli, .lab-xss, .lab-idor, .lab-jwt; `.lab-verdict.ok` on pass). Engines in `PX.labTest` (hashModel,
  scanRun, sqlLogin, xssAnalyze, idorFetch, jwtMake/jwtVerify, sha256/hmac), tested by `node tools/testing/test_labs.js`.
  Goals: hash = a hardened scheme (bcrypt/Argon2, length 12+, breached passwords blocked); scan = find the forgotten
  Redis on 10.10.20.23:16379 (out-of-scope targets are refused); sqli = get in as admin, then pass the parameterized
  replay; xss = make alert(1) run, then turn on encoding and replay; idor = read another customer's invoice, then the
  ownership check returns 404; jwt = forge a token (alg none or the weak secret "changeme"), then the hardened server
  rejects it. A new lab: add both, a module `lab` field, Pages/Module lab_text, flow/a11y/design/phone entries and the
  --shots list.
- **Diagrams**: `PX.fig(name)`: content FIGS + generic ones in px-kit.js (director, judgement, strategy, influence,
  metrics, casefile, library, studio, riskplan and the six lab names). TRACK_FIG in client_code/px.py.
- **Practice** (#practice and the pages under it): server_code/Range.py holds the registry `ENGINES`; every kind is one
  module `range_<kind>.py` with refs/free/meta/start/view/act/problems. The page only gets what `view` returns, so answers
  stay on the server until the learner has decided. Client: Components/RangeStage + theme/assets/so-range.js
  (`SO.mount`, elements built with textContent only). A new machine or shift: add it to the content module, then run
  `python tools/testing/test_server.py` (it checks that every machine can be closed and that work still works).
  Systems, firms and senders are invented; each machine names who signed and what is out of scope.
- **3D office** (landing, #office, Home): Components/OfficeScene + theme/assets/so-office.js on `ND.stage`; the numbers come
  from `range_office.py` (chances per door, cheapest way in). CSS prefix `so-`.
- **Attack path** (landing, Learn from real breaches): Components/AttackMap -> `PX.attackmap(el)` in px-kit.js (NODES, PATH of 5 steps with their module
  ids; attack phase orange, then defend phase blue; Replay; reduced motion shows the final state). CSS `.am*` in app.css.
- **Plans**: Plan.py (BACKGROUNDS new/dev/it/analyst/lead, GOALS pentest/appsec/defend/lead, ORDER per goal, WARMUP per
  background); developers start with the web programs after Foundations.
- **Certified Security Professional rule**: Curriculum.FELLOW_NEED (5) + Exams.maybe_fellow (code CSP). Ranks:
  Learning.RANKS (Script Reader -> Security Architect).
- **Threat Sense Check** (#check): server_code/Check.py (ITEM_IDS = 20 call items picked by `_pick_items()`: per
  program the first solid move and first red flag from different modules; BANDS 18/15/10/0), Pages/Check,
  Components/Radar, table `checks`. Changing module calls changes what old codes mean: append, don't reorder.
- **Report Clinic** (#studio): rules in client_code/redpen.py (pure Python, no re: Skulpt-safe; the server imports it
  too). Kinds: "finding" (DOC_FIELDS title, severity, asset, evidence, impact, fix, refs; CVSS v4.0 bands checked
  against the rating; "too far" proof words; vague/WAF-only fixes) and "plan" (an incident runbook: PLAN_COLS contain /
  eradicate / recover with Items/RiskCard cards: step, owner, why, date; wipe-before-preserve, root cause, credential
  resets, clean backups, notification, ransom legal check, lessons learned). Studio.BRIEFS: portal (SQLi finding),
  invoices (IDOR finding), clinic (ransomware runbook); `start` drafts must grade D, models A or B (tested).
  "My own" (#studio/own/finding, #studio/own/plan) never calls the server.
- **Engagement Day** (#loop): server_code/Loops.py (ROUNDS scope / foothold / escalate / readout; LOOPS webapp,
  internal, incident with fictional client personas and pools of module challenges; VERDICTS Booked again, Solid
  engagement, Findings disputed, Contract ended).
- **Feedback**: Prepsto link (code in anvil.yaml, state.py, Shell and Library; listed in APP_MAKER/prepsto-links.json).

## Recipes

- **New table or column:** `db_schema` in anvil.yaml (same shape as the existing tables, `client: none`), then add it
  to server tests. Deploy, then the Schema Mismatch step. Personal data -> the legal kit (below).
- **New server function:** in a server module + tests in tools/testing/test_server.py (happy path, bad input,
  someone not allowed; public ones in `PUBLIC`).
- **Demo content:** DemoData.py (`is_demo=True`, `DEMO_TABLES`, children first).
- **Restyle:** tokens at the top of app.css (light and dark blocks), fonts in head_html, the spinner in theme.css
  (`python -I APP_MAKER/tools/loaders.py apply softopsec <preset>`), `LEGAL_THEME` in startup.py.
- **Icon:** edit theme/assets/icon.svg, `python -I tools/make_icons.py`, then `python tools/assets.py`.

## Gotchas

- The local App Server (1.18) lags hosted Anvil: no `HtmlComponent.attrs` (use state.set_attr), `Notification(role=)`
  raises (state.toast falls back), notifications are `.anvil-alert[data-notify]`, components are wrapped in
  `<anvil-dropzone>` (app.css: `display: contents`). app.css styles both. Test on hosted Anvil too for big changes.
- Anvil's alert() without `large=True` is a 300 px modal: our role `app-dialog` widens it.
- Headless Chrome: Anvil's service worker breaks reused profiles (drive.mjs bypasses it); phone width needs device
  emulation (`MOBILE=390,844`), windows can't go below ~500 px.
- `require_secure_passwords` rejects leaked passwords: tests use random ones.
- Heredocs in the Bash tool mangle quotes: write files with the Write tool.
- A script's `el.focus()` doesn't always match `:focus-visible`, so tests check focus rings through the CSS rules,
  not computed styles. Never put `outline: none` on `input:focus` without `:not([type=checkbox]):not([type=radio])`.
- Never write Anvil's theme-colour token pattern (percent, `color:`, name, percent) in theme.css.

## Privacy & Terms (legal kit)

From `C:/Users/arkvi/Documents/CLAUDE/APP_MAKER/legal-kit`: change `apps/softopsec.json`, then there
`python -I build.py softopsec && python -I install.py softopsec` (writes theme/assets/legal-kit.js,
client_code/legal.py, server_code/legal_server.py and the head_html tag), then `python tools/assets.py` and deploy.
Sign-up keeps the tick box (`legal.consent_field()` in Pages/Auth). Feedback = Prepsto only ("Submit feedback").
- Client and server modules share ONE Python package: a server module can't have the same name as a client
  package or module (server `Items.py` + client `Items/` = "Cannot resolve imported module"). The template's example
  server module is `ExampleItems.py` for that reason.

## Recorded lessons
`#audio` (Pages/Audio) and the bar on lesson pages (Components/RecordingBar) play the course read aloud, from the private Cloudflare bucket `yourupskill-voice`.
The paywall (server_code/Recordings.py) is ALWAYS up, also before a Stripe key exists: only the free sample plays without a purchase. App Secret `voice_key`.
Shared files: edit them in APP_MAKER/new-dawn/kit/voice and run `voice_rollout.py apply`, not here. `recordings_data.py` is generated. After changing course text: course-voice/run.py, media/voice/voice_r2.py upload, `voice_rollout.py data`.
Test: `python tools/testing/test_recordings.py`.

## First principles
`#principles` (Pages/Principles) and the strip on lesson pages (Components/PrincipleStrip): the few principles of this field, the rule sold in place of each, a sorting drill, and which principle every lesson trains.
Texts: APP_MAKER/principles/content/softopsec.json, never `content_principles.py` (generated). Shared files: APP_MAKER/principles/kit. Every text there is also recorded, so after a change follow the steps at the top of APP_MAKER/principles/rollout.py.
A new lesson needs a line under `pages`. Test: `python tools/testing/test_principles.py`.
