# SoftOpSec: content brief (for the writers)

SoftOpSec ("software operational security") is a free, deeply researched training + certification course in offensive
and defensive cybersecurity, part of the YourUpskill academy (softopsec.yourupskill.com), written December 2026.
Its promise: someone who starts knowing NOTHING about security and completes the course can credibly present
themselves as a cybersecurity professional: they understand how real attacks work (recon, vulnerability scanning,
SQL injection, XSS, access-control flaws, Active Directory attacks, cloud breaches, social engineering, exploit
development), can run an authorized penetration test with a recognised methodology, write a report a client acts on,
and know how defenders prevent, detect and respond. This is NOT corporate anti-phishing awareness training. Think
PortSwigger Web Security Academy, OSCP/PNPT preparation and a SANS course, written in plain English.

Audience, all at once: total beginners (career changers, developers, IT admins, product people) who need every term
explained the first time it appears, AND people who will be interviewed by security teams and must sound like they
have done the work. So: explain plainly, then go deep. Tone: plain, confident, practical, consistently American
English. The look is a calm dark "ops console", but the content is what matters: specific, sourced, current.

**Format example:** `C:\Users\arkvi\Documents\CLAUDE\dealcraft\server_code\content_core.py` is a finished program file
from a sibling app (business development). Copy its SHAPE and DENSITY exactly; only the subject differs.

**Ethics and safety (important): defensive framing, no payloads.** Every offensive technique is taught as something
done ONLY with written authorization (a signed scope, rules of engagement, or a bug bounty program's policy) or in a
legal practice lab (PortSwigger labs, Hack The Box, TryHackMe, OWASP Juice Shop, DVWA). Explain each attack class the
way the OWASP Cheat Sheets and the OWASP Testing Guide do: why the flaw exists (the root cause in code or config), what
an attacker could achieve, how a tester confirms it AT A CONCEPTUAL LEVEL in prose (which tool category, what kind of
behaviour or response proves it, what evidence goes in the report), and above all how defenders prevent and detect it.
Do NOT write payload strings, injection strings, exploit commands, attack scripts, step-by-step exploitation recipes,
working malware, evasion techniques, credential-theft kits, or instructions to attack a named real organisation. Name
tools (Nmap, Burp Suite, BloodHound, Hashcat, Ghidra...) and what they are for, not how to aim them. Worked examples
show the VULNERABLE CODE PATTERN next to the FIXED pattern in prose (e.g. "the query is built by joining strings with
the user's input; the fix passes the input as a bound parameter"), a CVSS calculation, a log line a defender would
see, or a report finding. The app's in-browser labs (simulated) are where learners get hands-on. Real incidents are
discussed as history and lessons, from public reports.

**Facts must be source-checked.** Use WebSearch / web-fetch to confirm every number, date, name, CVE id and quote you
use. Prefer primary sources: CISA and NCSC advisories, NIST publications, MITRE ATT&CK and CWE pages, OWASP project
pages, vendor security advisories and post-mortems, court documents and regulator orders (FTC, SEC, ICO), the
original researcher's write-up, Verizon DBIR / Mandiant M-Trends / CrowdStrike reports (name who published what and
what it measured). Where sources disagree say "about" or "reported", or leave the detail out. Never invent a
statistic, CVE number or quote. If a page can't be read (Reddit, Medium are blocked), don't cite it.

**Current as of December 2026.** Mention 2024 to 2026 developments where they matter (OWASP Top 10 2025, CVSS v4.0,
EPSS, CISA KEV, NIST CSF 2.0, NIST SP 800-61r3 (2025), PCI DSS 4.0 future-dated requirements in force since
March 2025, NIS2, DORA, the SEC cyber disclosure rule, OSCP+ (Nov 2024), passkeys, AI-assisted attacks and
defense, prompt injection, the xz utils backdoor, Snowflake 2024, Change Healthcare 2024). If you can't verify the
current state of something, say "as of 2025" with the source year rather than guessing.

**House style:** NO em dashes or en dashes anywhere (use commas, colons, parentheses, or "to" for ranges:
"20 to 30"). No buzzwords (streamline, empower, supercharge, unlock, elevate, seamless, cutting-edge, game-changer,
revolutionize). No emoji. No HTML or markdown inside strings, and no HTML tags at all (the checker rejects anything that looks like a
tag). ASCII quotes are fine; avoid curly quotes. Money: "$4.45M", "EUR 300,000"
(write EUR, GBP, CAD; no currency symbols other than $).

## Program files (one per program): `server_code/content_<name>.py`

Each file is plain Python data, no imports, exporting `PACK` and `FIGS`:

```python
"""Program N, <Title> (track id "xxx"). Facts checked Dec 2026 against the linked sources."""

PACK = {
    "track": {
        "id": "web", "code": "WEB", "order": 3, "title": "Web Attacks: Injection", "role": "Anyone who tests or builds web apps",
        "credential": "Certificate in Web Injection Attacks", "fig": "web",
        "blurb": "One or two sentences (<= 40 words): what this program makes you able to do, with a point of view.",
        "outcomes": ["4 outcomes, each <= 16 words, starting with a verb"],
    },
    "modules": [ ...exactly 4 modules, ids as assigned below, in order... ],
    "capstone": {challenge dict, id "cap-<track id>", fig "<track id>"},
}

FIGS = { "<name>": {"cap": "caption <= 70 chars", "n": [[id, x, y, w, "label", kind], ...], "e": [[from, to, dashed], ...]}, ... }
```

### Module dict (exactly these keys)

- `id`: as assigned. `title`: <= 48 chars. `minutes`: 14 to 25. `fig`: the module id (a FIGS key you define).
- `lab`: only where assigned below (a lab id), otherwise leave the key out.
- `summary`: 1 to 2 sentences, <= 45 words.
- `briefing`: 4 to 6 paragraphs, together 450 to 800 words. Dense, specific, current: explain each new term in a few
  words the first time, then go deep: why the flaw exists, what a tester looks for and what evidence proves it (in prose),
  real incidents/CVEs, and the defense (prevention +
  detection). Include at least one worked example with concrete values somewhere in the module (a vulnerable versus
  fixed code pattern described in prose, a scan result summary, a CVSS calculation, a crack-time estimate, a log line).
  Last paragraph = the senior take: where practitioners disagree, what juniors get wrong, and what changes with AI.
- `do`: 4 strings, `dont`: 4 strings (each <= 22 words, a habit; `dont` phrased as the mistake: "Treating ... as ...").
- `cases`: 1 to 3 case ids from the CASE LIST below that illustrate the module (may be empty list).
- `cards`: exactly 6 tuples `(question, answer, note)`: recall flashcards. Answer <= 35 words, note "" or a short source
  hint (<= 12 words). Mix definitions, ports/numbers, "what would you check first", tool and framework recall.
- `calls`: exactly 3 tuples `(statement, is_green, why)`: "Solid move or red flag?" judgement calls. `statement` is a
  realistic thing a pentester, developer, admin or security lead says or does (first person or "The team ..."),
  <= 35 words. `is_green` True = a seasoned security professional would do this, False = a red flag (insecure,
  unethical, out of scope, or a rookie mistake). `why` <= 30 words. Each module needs at least one True and one False.
  Make them non-obvious (plausible red flags, counter-intuitive good moves).
- `challenge`: `{"id": "ch-<module id>", "title": <= 32 chars, catchy, "fig": "<module id>", "situation": 60 to 120 words
  with concrete details and a fictional organisation (an authorized engagement, an incident, or a design review),
  "ask": one sentence, "model": 110 to 220 words, the answer a senior penetration tester or security lead would sign
  (concrete steps, tools, what to look for, the fix, how to report it), "rubric": exactly 5 criteria (<= 14 words
  each, each checkable)}`.
- `sources`: 2 to 4 tuples `(label, url)`, real https URLs you opened, label says who/what/year.

The capstone has the same shape as a challenge but spans the whole program (situation 90 to 150 words, model 160 to 260).

**Range:** spread the fictional organisations across kinds and sizes: a 12-person dental clinic, a regional bank, a
SaaS startup, a hospital, a city water utility, an e-commerce shop, a university, a logistics firm, a game studio, a
law firm, a manufacturer with OT, a non-profit. Plain, believable names (no puns). Use reserved example domains and
private or documentation IP ranges (example.com, *.example, 10.x, 192.168.x, 203.0.113.x).

### FIGS (line diagrams drawn in the page headers)

One per module (key = module id) and one per track (key = track id). Nodes on a 400 x 225 grid: `[id, x, y, w, label, kind]`,
every box is 26 px high, x >= 6, x + w <= 394, y between 10 and 190. Label fits: `len(label) * 6.3 + 12 <= w`
(so a 110-wide box holds about 15 characters). kind: `""` plain, `"b"` brand (the defense / the good move), `"a"`
accent (the attack, the vulnerability, the risk), `"g"` ghost (context/data). 4 to 7 nodes, 3 to 7 edges
`[from, to, 0|1]` (1 = dashed). Boxes must not overlap (leave >= 10 px between them). Left-to-right or top-down flow
reads best (e.g. attacker -> input -> query -> database, with the defense box on the path).

## Program and module ids (fixed; titles are suggestions you may sharpen)

| file | track id | code | order | title | modules (id: topic) |
|---|---|---|---|---|---|
| content_foundations.py | fnd | FND | 1 | Security Foundations | fnd-toolkit: the whole field in one sitting (CIA triad, threat vs vulnerability vs risk vs exploit, attack surface, the cyber kill chain (Lockheed Martin) and MITRE ATT&CK, red / blue / purple teams, the job map (pentester, SOC analyst, AppSec, cloud security, GRC, incident responder), the law: authorization, the US CFAA and the DOJ's 2022 good-faith research policy, the UK Computer Misuse Act 1990, scope and rules of engagement; the senior critique) · fnd-net: networking for hackers (OSI vs TCP/IP, IP and subnets, TCP handshake, UDP, the ports every tester knows (21, 22, 23, 25, 53, 80, 88, 135, 139, 389, 443, 445, 1433, 3306, 3389, 5985, 6379), DNS, HTTP, TLS, Wireshark, tcpdump) · fnd-os: Linux and Windows for security (the shell, file permissions and SUID, users and groups, processes and services, Windows accounts, Active Directory in one page: domains, domain controllers, Kerberos, NTLM, Group Policy; logs: syslog, journald, Windows Event IDs 4624/4625/4688; PowerShell) · fnd-crypto: cryptography in practice (encoding vs hashing vs encryption, symmetric (AES-GCM) and asymmetric (RSA, elliptic curves), TLS 1.3, certificates and PKI, password storage: salts, bcrypt, scrypt, Argon2id and OWASP's current parameters, NIST SP 800-63B password rules (the 2025 revision 4), rainbow tables, Hashcat speeds on modern GPUs from a named benchmark, post-quantum: NIST FIPS 203/204/205 (Aug 2024), common crypto mistakes) [lab: hash] |
| content_recon.py | rec | REC | 2 | Recon and Vulnerability Scanning | rec-osint: passive reconnaissance (OSINT for attack surface: WHOIS, DNS records, certificate transparency logs via crt.sh, subdomain enumeration (amass, subfinder), Shodan and Censys, search-engine dorks, GitHub secret leaks, employee and tech-stack discovery, staying passive and legal) · rec-scan: active scanning with Nmap (host discovery, SYN vs connect scans, -sV version detection, -O, -p- all ports, NSE scripts, timing, UDP scanning, reading the output, masscan; what IDS sees; scanning only what is in scope) [lab: scan] · rec-vuln: vulnerability scanning and management (CVE and the 2024 to 2025 NVD backlog and CVE program funding scare, CWE, CVSS v4.0 base/threat/environmental, EPSS, CISA KEV and BOD 22-01, scanners: Nessus, OpenVAS/Greenbone, Nuclei, Qualys; authenticated vs unauthenticated scans; false positives and false negatives; prioritising by exploitability, not score; patch SLAs) · rec-method: penetration testing methodology (PTES, OWASP WSTG, NIST SP 800-115, OSSTMM; pentest vs vulnerability assessment vs red team vs bug bounty; black/grey/white box; scoping, rules of engagement, authorization letters, contracts and insurance; the engagement timeline from kickoff to retest; evidence handling; what clients actually buy) |
| content_webinj.py | web | WEB | 3 | Web Attacks: Injection | web-how: how web apps work for attackers (HTTP requests and responses, methods, headers, cookies and sessions, same-origin policy, the OWASP Top 10 2025 list vs 2021, Burp Suite workflow: proxy, repeater, intruder, the attack surface map, browser dev tools) · web-sqli: SQL injection (how string-built queries break, in-band: error-based and UNION-based, blind: boolean and time-based, out-of-band, second-order, authentication bypass, sqlmap, the fix: parameterized queries / prepared statements, ORMs and their raw-query escape hatches, least-privilege DB accounts, WAFs as a layer not a fix; MOVEit 2023 as the case) [lab: sqli] · web-xss: cross-site scripting (reflected, stored, DOM-based, sources and sinks, what an attacker does with XSS: session theft, actions as the user, keylogging; context-aware output encoding, frameworks' auto-escaping and their bypasses (dangerouslySetInnerHTML, v-html), Content Security Policy with nonces, Trusted Types, HttpOnly cookies) [lab: xss] · web-inject: the other injections (OS command injection, server-side template injection, path traversal and local file inclusion, unrestricted file upload, XXE, insecure deserialization, HTTP header injection; Log4Shell as JNDI injection; how to test each, how to prevent each) |
| content_webaccess.py | wsa | WSA | 4 | Web Attacks: Access and Logic | wsa-auth: authentication attacks (credential stuffing and password spraying, brute force and lockout trade-offs, username enumeration, weak password reset flows, session fixation and session management, MFA bypass: fatigue, SIM swap, adversary-in-the-middle; passkeys/WebAuthn as the fix; OAuth 2.0 and OpenID Connect pitfalls: redirect_uri, state, implicit flow) · wsa-access: broken access control (OWASP's number one; IDOR / BOLA, horizontal vs vertical privilege escalation, forced browsing, mass assignment, missing function-level checks, multi-tenant leaks; testing with two accounts and Burp's Autorize-style approach; fixing with server-side checks on every request, deny by default; real sourced incidents only) [lab: idor] · wsa-ssrf: server-side request forgery and cross-site attacks (SSRF to cloud metadata (169.254.169.254) and IMDSv2, Capital One 2019; CSRF and SameSite cookies; CORS misconfiguration; clickjacking and frame-ancestors; HTTP request smuggling in one paragraph; open redirects) · wsa-api: API security (OWASP API Security Top 10 2023, REST and GraphQL attack surface: introspection, batching; JWT attacks: alg none, weak HMAC secrets, RS256 to HS256 key confusion, kid injection, missing expiry; rate limiting and resource exhaustion; business logic flaws: negative quantities, race conditions, coupon reuse) [lab: jwt] |
| content_network.py | net | NET | 5 | Network and Active Directory Pentesting | net-services: attacking network services (SMB null sessions and signing, SSH, FTP anonymous login, RDP, SNMP community strings, databases exposed to the network, default credentials, Metasploit's role and its limits, EternalBlue (MS17-010) and why patching mattered) · net-ad: Active Directory attacks (enumeration with BloodHound, Kerberoasting, AS-REP roasting, password spraying, pass-the-hash and pass-the-ticket, NTLM relay and LLMNR/NBT-NS poisoning (Responder), DCSync, AD Certificate Services ESC1 from SpecterOps' Certified Pre-Owned 2021, golden tickets; defenses: tiering, LAPS, gMSA, Protected Users, SMB signing, disabling NTLM) · net-privesc: privilege escalation on Linux and Windows (enumeration with LinPEAS/WinPEAS, SUID binaries and GTFOBins, sudo misconfigurations, writable cron jobs and services, kernel exploits like Dirty Pipe CVE-2022-0847, Windows unquoted service paths, token impersonation (Potato family), stored credentials; defenses) · net-pivot: post-exploitation, lateral movement and pivoting (MITRE ATT&CK tactics, living off the land (LOLBins), C2 frameworks as a concept (Cobalt Strike, Sliver) and their abuse by criminals, persistence mechanisms, tunneling and pivoting (SSH tunnels, SOCKS proxies, ligolo-ng), exfiltration; what defenders see; staying within scope and cleaning up) |
| content_cloud.py | cld | CLD | 6 | Cloud, Containers and Supply Chain | cld-iam: cloud attack surface (the shared responsibility model, IAM as the new perimeter, overly permissive roles and policies, access keys leaked in code, public storage buckets, the instance metadata service and IMDSv2, Azure / Entra ID and GCP equivalents, tools: Prowler, ScoutSuite, Pacu; Capital One and Snowflake 2024) · cld-k8s: containers and Kubernetes (container isolation and escapes, privileged containers, mounted docker.sock, Kubernetes RBAC, exposed dashboards and kubelets, secrets in etcd, network policies, image scanning with Trivy, CIS benchmarks, Pod Security Standards) · cld-supply: software supply chain attacks (SolarWinds 2020, Log4Shell 2021, the xz utils backdoor CVE-2024-3094, dependency confusion (Alex Birsan 2021), typosquatting on npm and PyPI, compromised CI; SBOMs, SLSA levels, Sigstore signing, pinning and lockfiles, reachability analysis) · cld-devsecops: DevSecOps and secure development (threat modeling with STRIDE, SAST, DAST, SCA, secrets scanning, IaC scanning (Checkov, tfsec), CI/CD pipeline attacks and poisoned pipeline execution, branch protection, OWASP SAMM and NIST SSDF SP 800-218, CISA Secure by Design pledge and memory-safe languages) |
| content_human.py | hum | HUM | 7 | Social Engineering, Wireless and Physical | hum-social: social engineering as an attack technique (pretexting, phishing, spear phishing, vishing, smishing, adversary-in-the-middle phishing kits like Evilginx, MFA fatigue (Uber 2022), help-desk impersonation (MGM 2023, Scattered Spider per CISA advisory AA23-320A), deepfake voice and video fraud (the 2024 Arup Hong Kong case), how authorized social engineering engagements are scoped ethically; defenses that work beyond training: phishing-resistant MFA, verified callback procedures) · hum-wifi: wireless attacks (WPA2-PSK handshake and PMKID capture and offline cracking, WPA3 SAE and Dragonblood, evil twin and rogue access points, enterprise WPA2 802.1X misconfigurations, KRACK, Bluetooth risks; tools: aircrack-ng suite, hcxdumptool; defenses) · hum-physical: physical and hardware security (tailgating, badge cloning of 125 kHz proximity cards with a Proxmark, lock bypass basics, USB drops and the 2016 University of Illinois study, rogue devices, IoT firmware extraction via UART/JTAG, default passwords and Mirai, OT/ICS basics; how physical tests are authorized (the 2019 Coalfire Iowa arrests as the lesson)) · hum-mobile: mobile application security (Android and iOS app architecture, OWASP MASVS and MASTG, insecure local storage, hardcoded API keys, certificate pinning and bypass in testing, dynamic instrumentation with Frida, intent and deep-link abuse, jailbreak/root detection limits) |
| content_defense.py | dfn | DFN | 8 | Defense, Detection and Response | dfn-harden: hardening and secure architecture (defense in depth, least privilege, zero trust per NIST SP 800-207, network segmentation, patch management, CIS Benchmarks and Controls v8.1, phishing-resistant MFA (FIDO2/passkeys), the Essential Eight (Australia), backups: 3-2-1 and immutable, EDR everywhere, attack surface reduction) · dfn-detect: logging and detection engineering (what to log, SIEM, EDR, XDR, NDR, Sysmon, detection rules: Sigma and YARA, mapping to ATT&CK, the Pyramid of Pain (David Bianco), alert fatigue, detection as code, purple teaming with Atomic Red Team) · dfn-ir: incident response (NIST SP 800-61 Rev. 3 (April 2025) aligned with CSF 2.0, the older PICERL phases from SANS, triage, containment choices, evidence and chain of custody, memory and disk forensics basics (Volatility), ransomware playbooks, paying or not (OFAC guidance), breach notification clocks: GDPR 72 hours, SEC 8-K four business days, NIS2 24-hour early warning) · dfn-hunt: threat intelligence and threat hunting (strategic / operational / tactical intel, IOCs vs TTPs, the Diamond Model, STIX/TAXII, named threat groups by MITRE ids (APT29, Lazarus, FIN7, Scattered Spider), hypothesis-driven hunting, dwell time figures from Mandiant M-Trends, deception and honeytokens) |
| content_exploit.py | exp | EXP | 9 | Exploits, Reversing and Malware | exp-memory: memory corruption fundamentals (the stack and heap, buffer overflows conceptually, format strings, use-after-free, mitigations: DEP/NX, ASLR, stack canaries, CFI, how ROP defeats NX conceptually; why about 70% of serious bugs in large C/C++ codebases are memory safety issues (Microsoft and Chromium figures, sourced); the memory-safe languages push; no working exploit code) · exp-reverse: reverse engineering (compiled vs interpreted, x86-64 registers and calling convention in one paragraph, disassemblers and decompilers: Ghidra (NSA, 2019), IDA, Binary Ninja; debuggers: x64dbg, gdb; patching a crackme as the classic practice; reversing patches (patch diffing) to find 1-days) · exp-malware: malware analysis (types: ransomware, infostealers, RATs, loaders, wipers, rootkits; static analysis: hashes, strings, PE headers, imports; dynamic analysis in a sandbox: ANY.RUN, CAPE; YARA rules; infostealers feeding credential markets (Snowflake 2024); ransomware-as-a-service and double extortion (LockBit and Operation Cronos Feb 2024); safe lab handling) · exp-fuzz: vulnerability research and disclosure (fuzzing with AFL++ and libFuzzer, OSS-Fuzz numbers, AI-found bugs (Google Big Sleep 2024, DARPA AIxCC 2025), variant analysis, coordinated vulnerability disclosure (ISO/IEC 29147), CVE assignment via CNAs, bug bounty economics on HackerOne and Bugcrowd, safe harbor language, the 0-day market) |
| content_pro.py | pro | PRO | 10 | The Security Professional | pro-report: writing the pentest report (executive summary for leaders, findings with title, severity (CVSS v4.0 plus business context), affected assets, evidence, reproduction steps, impact, remediation, references; risk ratings people argue about; retesting; how a report gets a client to act; reporting critical findings immediately during an engagement) · pro-ai: AI and security (the OWASP Top 10 for LLM Applications 2025: prompt injection direct and indirect, sensitive information disclosure, excessive agency; MITRE ATLAS; jailbreaks vs prompt injection; attacking and defending AI agents with tool access; AI used by attackers (phishing, faster exploitation) and defenders (triage, code review), what is hype) · pro-grc: the frameworks an expert must speak (NIST CSF 2.0 (Feb 2024) and its six functions, ISO/IEC 27001:2022 and its 93 Annex A controls, SOC 2 Type I vs Type II, PCI DSS 4.0, HIPAA, GDPR Article 32/33, the SEC cybersecurity disclosure rule (2023), NIS2 (Oct 2024), DORA (Jan 2025), the EU Cyber Resilience Act timeline; cyber insurance requirements; risk registers) · pro-career: the career and how to present yourself as an expert (roles and salaries from a named survey such as ISC2 or BLS, certifications compared honestly: Security+, OSCP and OSCP+ (Nov 2024), PNPT, CEH and its reputation, CISSP experience rule, GIAC; building a home lab; CTFs and platforms (Hack The Box, TryHackMe, PortSwigger Academy, picoCTF); bug bounty as a portfolio; writing and talking about your work; interview questions and how to answer; ethics and the line you never cross) |

Labs exist in the app (do not write them, just reference by id): `hash` (pick a hashing scheme and a password policy,
see how long an offline GPU attack takes), `scan` (a simulated terminal: run Nmap commands against a fictional
10.10.20.0/24 network and find the forgotten service), `sqli` (a simulated login form that shows the query being built
from your input; bypass it, then switch on parameterized queries and see the same input fail), `xss` (a simulated
comment box; get a payload to "fire", then switch on output encoding and CSP), `idor` (a simulated invoice API: change
the id and read another customer's invoice, then turn on the ownership check), `jwt` (decode a token, tamper with its
role and algorithm, see which server configurations accept it).

## CASE LIST (ids for `cases`; written separately in content_cases.py)

equifax (Equifax breach 2017: unpatched Apache Struts CVE-2017-5638), capitalone (Capital One 2019: SSRF and an
over-permissive IAM role), solarwinds (SolarWinds Orion SUNBURST supply-chain attack, discovered Dec 2020),
log4shell (Log4Shell CVE-2021-44228, Dec 2021), moveit (MOVEit Transfer SQL injection CVE-2023-34362, Cl0p, 2023),
colonial (Colonial Pipeline ransomware May 2021: a VPN account without MFA), notpetya (NotPetya 2017 and Maersk's
recovery), wannacry (WannaCry May 2017, EternalBlue, the NHS), target (Target 2013: an HVAC vendor's credentials),
stuxnet (Stuxnet, discovered 2010), heartbleed (Heartbleed CVE-2014-0160 in OpenSSL), uber2022 (Uber Sept 2022: MFA
fatigue and hardcoded admin credentials), mgm (MGM Resorts Sept 2023: help-desk social engineering), changehc (Change
Healthcare Feb 2024: Citrix portal without MFA, ransom paid), xz (the xz utils backdoor CVE-2024-3094, caught by Andres
Freund in March 2024, exemplary detection), crowdstrike (CrowdStrike Falcon update outage July 19 2024: not an attack,
a defense-tool lesson on testing and staged rollout), snowflake (Snowflake customer breaches 2024: infostealer
credentials and no MFA, per Mandiant), twitter2020 (Twitter July 2020 phone spear-phishing of employees and the
celebrity account bitcoin scam), mirai (Mirai botnet 2016 and the Dyn DDoS, default IoT passwords), aurora (Operation
Aurora 2009 against Google and others, which led Google to BeyondCorp zero trust, exemplary response), marriott
(Marriott/Starwood breach disclosed 2018, inherited through an acquisition, ICO fine), lastpass (LastPass 2022: a
DevOps engineer's home computer and stolen vault backups), sony (Sony Pictures 2014 wiper attack attributed to North
Korea), bybit (Bybit Feb 2025, about $1.5B in crypto stolen via a compromised Safe{Wallet} developer machine,
attributed by the FBI to North Korea's TraderTraitor / Lazarus).

## Check your work

`python -I tools/content_check.py content_<name>` (from the app folder `C:\Users\arkvi\Documents\CLAUDE\softopsec`)
must print `OK`. Fix everything it reports.

## Case files: `server_code/content_cases.py`

```python
CASES = [
    {"id": "equifax", "company": "Equifax", "year": "2017", "role": "Patch management", "tone": "cautionary",
     "title": "<= 40 chars", "summary": "<= 40 words",
     "story": ["2 to 4 paragraphs, 60 to 120 words each: what happened technically (initial access, how they moved, what was taken), how it was found, the consequences (fines, costs, people), with dates and numbers from sources"],
     "lesson": "<= 40 words: the lesson for security teams and pentesters",
     "sources": [("label", "https://...")]},   # 1 to 3 real sources (official reports preferred: GAO, CISA, House reports, ICO, company post-mortems)
]
CASE_BY_ID = {c["id"]: c for c in CASES}
```
`role` is the security area the case teaches (a short tag: "Patch management", "Cloud IAM", "Supply chain",
"Social engineering", "Ransomware", "Detection", "Zero trust", "Third-party risk", "MFA", "IoT", "Resilience", ...).
tone: exemplary | cautionary | mixed. All 24 ids of the CASE LIST, in any order.

## The Library: `server_code/content_library.py`

```python
KINDS = {"guide": "Article", "paper": "Research", "course": "Course / lab", "book": "Book", "video": "Talk / podcast",
         "tool": "Tool", "standard": "Law / standard"}
RESOURCES = [
    # (id, title, by, kind, cost, url, tracks, why)
    ("wsa", "Web Security Academy", "PortSwigger", "course", "free",
     "https://portswigger.net/web-security", ["start", "web", "wsa"], "<= 25 words: why it is worth the time"),
]
RES_BY_ID = {r[0]: r for r in RESOURCES}
```
90 to 110 resources. `tracks` uses the track ids above plus "start" (the best first resources for a total beginner:
at least 8 of them). Every track id needs at least 6 resources. Mix: free practice platforms and labs, the classic
books (The Web Application Hacker's Handbook, Hacking: The Art of Exploitation, Practical Malware Analysis, Black Hat
Python, Real-World Bug Hunting, The Hacker Playbook...), standards (OWASP, NIST, MITRE, CIS), tools (official pages),
talks and podcasts (Darknet Diaries, DEF CON media server), certifications' official pages. Link originals only, URLs
you opened.
