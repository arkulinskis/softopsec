/* px-labs.js: SoftOpSec's six hands-on security labs. Everything is SIMULATED in the browser: no real network, database
   or server is touched, and nothing the learner types is ever inserted into the page as HTML.
   PX.lab(el, id, onDone)  mounts lab `id` ('hash' | 'scan' | 'sqli' | 'xss' | 'idor' | 'jwt') into el and returns a
                            destroy function. onDone(score, detailJson) is called when the learner reaches the goal (once per mount).
   PX.labTest              pure functions for tests: hashModel/hashOk, scanRun, sqlLogin, xssAnalyze, idorFetch, jwtMake/jwtVerify,
                            sha256hex (+ the constants HASH, NET, SQL, INV, JWT).
   Every company, person, host and secret in these labs is made up for the exercise.
   Python wraps it in Components/LabStage. */
(function () {
  'use strict';
  var PX = window.PX = window.PX || {};
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function num(n) { return Math.round(n).toLocaleString('en-US'); }
  var uid = 0;
  function id(p) { uid += 1; return 'lab-' + p + '-' + uid; }
  function slider(key, label, hint, min, max, step, value) {
    var i = id(key);
    return '<div class="lab-sl"><label for="' + i + '"><b>' + label + '</b>' + (hint ? '<small>' + hint + '</small>' : '') + '</label>' +
      '<div class="row"><input type="range" id="' + i + '" min="' + min + '" max="' + max + '" step="' + step + '" value="' + value + '" data-k="' + key + '"><output data-o="' + key + '"></output></div></div>';
  }
  function seg(key, legend, opts, value) {         // opts: [[value, label]]
    var name = id(key);
    return '<fieldset class="lab-seg"><legend>' + legend + '</legend>' + opts.map(function (o) {
      return '<label><input type="radio" name="' + name + '" value="' + esc(o[0]) + '" data-k="' + key + '"' + (String(o[0]) === String(value) ? ' checked' : '') + '>' + esc(o[1]) + '</label>';
    }).join('') + '</fieldset>';
  }
  function tog(key, label, hint, on) {
    return '<label class="lab-tog"><input type="checkbox" data-k="' + key + '"' + (on ? ' checked' : '') + '><span><b>' + label + '</b>' + (hint ? '<small>' + hint + '</small>' : '') + '</span></label>';
  }
  function wire(el, onInput) {
    function h(e) { if (e.target.getAttribute && e.target.getAttribute('data-k')) onInput(e); }
    el.addEventListener('input', h);
    el.addEventListener('change', h);
    return function () { el.removeEventListener('input', h); el.removeEventListener('change', h); };
  }
  function val(e) { return e.target.type === 'checkbox' ? e.target.checked : e.target.value; }
  function checks(list) {              // list: [[ok, text]]
    return list.map(function (c) { return '<li class="' + (c[0] ? 'ok' : '') + '"><b>' + esc(c[1]) + '</b></li>'; }).join('');
  }
  function steps(list) {               // the lab's goal as a checklist: [[done, text]]
    return '<ol class="lab-steps">' + list.map(function (c) { return '<li class="' + (c[0] ? 'ok' : '') + '">' + esc(c[1]) + '</li>'; }).join('') + '</ol>';
  }
  function span(t) {                   // human time from seconds
    if (!isFinite(t) || t > 3.15e7 * 1e12) return 'longer than the universe has existed';
    var u = [[3.15e7 * 1e9, 'billion years'], [3.15e7 * 1e6, 'million years'], [3.15e7 * 1000, 'thousand years'], [3.15e7, 'years'],
             [86400, 'days'], [3600, 'hours'], [60, 'minutes'], [1, 'seconds']];
    for (var i = 0; i < u.length; i++) {
      if (t >= u[i][0]) { var v = t / u[i][0]; return (v >= 100 ? num(v) : (Math.round(v * 10) / 10)) + ' ' + u[i][1]; }
    }
    return 'under a second';
  }

  /* ================================================================ hash: how long does an offline cracking rig take?
     Rates are rough single high-end gaming GPU figures from public Hashcat benchmarks (order of magnitude only).
     Start (fails): MD5 unsalted, 8 characters, lowercase + digits, no breached-password check.
     One passing setting: bcrypt cost 12, 12 characters, any characters, breached-password check on. */
  var HASH = {
    gpus: 8, users: 1e6, dict: 1e9, years: 3.15e7,
    schemes: {
      md5: { label: 'MD5, no salt', rate: 160e9, salted: false, slow: false },
      sha256: { label: 'SHA-256, no salt', rate: 22e9, salted: false, slow: false },
      sha256s: { label: 'SHA-256 with a salt', rate: 22e9, salted: true, slow: false },
      bcrypt10: { label: 'bcrypt, cost 10', rate: 5.6e3, salted: true, slow: true },
      bcrypt12: { label: 'bcrypt, cost 12', rate: 1.4e3, salted: true, slow: true },
      argon2: { label: 'Argon2id (OWASP settings)', rate: 1.0e3, salted: true, slow: true }
    },
    sets: { digits: [10, 'Digits only'], lower: [26, 'Lowercase'], alnum: [36, 'Lowercase + digits'], mixed: [62, 'Upper, lower, digits'], all: [95, 'Any printable character'] },
    start: { scheme: 'md5', len: 8, set: 'alnum', block: false }
  };
  function hashModel(scheme, len, set, block) {
    var s = HASH.schemes[scheme], n = HASH.sets[set][0], rate = s.rate * HASH.gpus;
    var space = Math.pow(n, len), brute = space / 2 / rate;
    // Real users pick guessable passwords: a big wordlist + rules finds this share of them unless the app blocks breached/common ones.
    var weakShare = block ? 0.03 : 0.35;
    // A wordlist run: unsalted hashes are attacked all at once; salted ones one user at a time.
    var dictAll = HASH.dict * (s.salted ? HASH.users : 1) / rate;
    return { scheme: scheme, len: len, set: set, block: block, rate: rate, space: space, brute: brute, weakShare: weakShare,
             dictAll: dictAll, cracked: Math.round(HASH.users * weakShare), salted: s.salted, slow: s.slow };
  }
  function hashOk(m) { return m.brute >= 100 * HASH.years && m.dictAll >= HASH.years && m.block && m.len >= 12; }
  function labHash(el, done) {
    var st = { scheme: HASH.start.scheme, len: HASH.start.len, set: HASH.start.set, block: HASH.start.block }, fired = false;
    el.innerHTML = '<div class="lab lab-hash"><div class="lab-brief"><b>The setup:</b> attackers stole the user table of a shop with ' +
      num(HASH.users) + ' accounts and run an offline cracking rig of ' + HASH.gpus + ' gaming GPUs against it. Offline means no lockouts and no rate limits: ' +
      'the only things slowing them down are your hashing scheme and your password rules. Choose both so the stolen table is close to worthless.</div>' +
      '<div class="lab-cols"><div class="lab-ctl">' +
      seg('scheme', 'How passwords are stored', Object.keys(HASH.schemes).map(function (k) { return [k, HASH.schemes[k].label]; }), st.scheme) +
      slider('len', 'Minimum password length', 'NIST SP 800-63B asks for at least 8, and 15 where a password is the only factor', 6, 20, 1, st.len) +
      seg('set', 'Characters people actually use', Object.keys(HASH.sets).map(function (k) { return [k, HASH.sets[k][1]]; }), st.set) +
      tog('block', 'Block breached and common passwords', 'Check new passwords against a breach corpus at sign-up, as NIST recommends', st.block) +
      '<p class="small muted">Goal: brute force takes 100+ years per password, a wordlist run over the whole table takes a year or more, length 12+, and common passwords are blocked.</p></div>' +
      '<div class="lab-out"><div class="lab-kpis">' +
      '<div><span>Guesses per second (rig)</span><b data-r="rate"></b><small data-r="ratenote"></small></div>' +
      '<div><span>Brute force, one password</span><b data-r="brute"></b><small>average, whole keyspace</small></div>' +
      '<div><span>Wordlist run, whole table</span><b data-r="dict"></b><small>1 billion guesses per hash</small></div>' +
      '<div><span>Accounts with guessable passwords</span><b data-r="weak"></b><small>fall to the wordlist</small></div></div>' +
      '<ul class="lab-checks" data-r="checks"></ul><p class="lab-verdict" data-r="verdict" role="status"></p>' +
      '<p class="small muted">Rates are rough, rounded figures in the range of public Hashcat benchmarks for one high-end GPU, times ' + HASH.gpus + '. They show orders of magnitude, not a promise.</p></div></div></div>';
    function q(s) { return el.querySelector(s); }
    function draw() {
      q('[data-o=len]').textContent = st.len;
      var m = hashModel(st.scheme, st.len, st.set, st.block);
      q('[data-r=rate]').textContent = m.rate >= 1e9 ? (Math.round(m.rate / 1e9)) + ' billion' : num(m.rate);
      q('[data-r=ratenote]').textContent = m.slow ? 'a slow, salted hash' : (m.salted ? 'fast hash, salted' : 'fast hash, no salt');
      q('[data-r=brute]').textContent = span(m.brute);
      q('[data-r=dict]').textContent = span(m.dictAll);
      q('[data-r=weak]').textContent = num(m.cracked);
      q('[data-r=checks]').innerHTML = checks([
        [m.brute >= 100 * HASH.years, 'Brute force: ' + span(m.brute) + ' per password (goal: 100+ years)'],
        [m.dictAll >= HASH.years, 'Wordlist over every account: ' + span(m.dictAll) + ' (goal: a year or more)'],
        [m.len >= 12, 'Minimum length ' + m.len + ' (goal: 12 or more)'],
        [m.block, m.block ? 'Breached and common passwords blocked' : 'Common passwords allowed: about 1 in 3 users picks one']]);
      var ok = hashOk(m), v = q('[data-r=verdict]');
      v.className = 'lab-verdict ' + (ok ? 'ok' : '');
      if (ok) v.textContent = 'The stolen table is close to worthless: a slow, salted hash makes every guess expensive, and every account must be attacked on its own. Length and the breach check close the rest.';
      else if (!m.salted) v.textContent = 'No salt: identical passwords have identical hashes, so one wordlist run (or a precomputed rainbow table) cracks the whole table at once. Salting forces the attacker to work account by account.';
      else if (!m.slow) v.textContent = 'Salted, but SHA-256 is built to be fast: ' + span(m.dictAll) + ' to run a big wordlist against every account. Password hashing needs a deliberately slow function: bcrypt, scrypt or Argon2id.';
      else if (!m.block) v.textContent = 'Slow hashing helps, but the guessable passwords still fall first, because attackers try the likely ones first. Block breached and common passwords at sign-up.';
      else v.textContent = 'Close. Short passwords leave the keyspace small enough to exhaust: raise the minimum length. Length beats complexity rules.';
      if (ok && !fired && done) { fired = true; done(100, JSON.stringify({ scheme: st.scheme, len: st.len, set: st.set })); }
    }
    var stop = wire(el, function (e) { var k = e.target.getAttribute('data-k'); st[k] = k === 'len' ? +val(e) : val(e); draw(); });
    draw();
    return stop;
  }

  /* ================================================================ scan: an Nmap terminal against a fictional network
     Scope: 10.10.20.0/24. The goal: find the forgotten service (an unauthenticated Redis on non-standard port 16379 on
     10.10.20.23) that a default top-1000 scan misses, and identify it with version detection. */
  var NET = {
    version: 'Nmap 7.95 (simulated)', top: 1000,
    hosts: {
      '10.10.20.1': { name: 'gw.corp.example', os: 'Linux 5.x (router)', ports: [[53, 'tcp', 'domain', 'dnsmasq 2.89'], [443, 'tcp', 'https', 'lighttpd 1.4.73 (router admin page)']] },
      '10.10.20.10': { name: 'www.corp.example', os: 'Linux 5.15 - 6.x', ports: [[22, 'tcp', 'ssh', 'OpenSSH 8.9p1 Ubuntu 3ubuntu0.10'], [80, 'tcp', 'http', 'nginx 1.24.0 (redirects to https)'], [443, 'tcp', 'https', 'nginx 1.24.0']] },
      '10.10.20.15': { name: 'mail.corp.example', os: 'Linux 5.15 - 6.x', ports: [[25, 'tcp', 'smtp', 'Postfix smtpd'], [587, 'tcp', 'submission', 'Postfix smtpd'], [993, 'tcp', 'imaps', 'Dovecot imapd']] },
      '10.10.20.23': { name: 'dev-old.corp.example', os: 'Linux 4.x (an old build box)', ports: [[22, 'tcp', 'ssh', 'OpenSSH 7.4 (protocol 2.0)'], [16379, 'tcp', 'unknown', 'Redis key-value store 4.0.9 (no authentication required)']] },
      '10.10.20.40': { name: 'files.corp.example', os: 'Windows Server 2019', ports: [[135, 'tcp', 'msrpc', 'Microsoft Windows RPC'], [139, 'tcp', 'netbios-ssn', 'Microsoft Windows netbios-ssn'], [445, 'tcp', 'microsoft-ds', 'Microsoft Windows Server 2019 microsoft-ds'], [3389, 'tcp', 'ms-wbt-server', 'Microsoft Terminal Services']] },
      '10.10.20.50': { name: 'printer-2f.corp.example', os: 'Embedded (printer)', ports: [[80, 'tcp', 'http', 'Printer web admin (default password page)'], [515, 'tcp', 'printer', 'LPD'], [631, 'tcp', 'ipp', 'CUPS 2.2'], [9100, 'tcp', 'jetdirect', 'raw printing']] }
    }
  };
  function portsSpec(spec) {           // '-' or '1-65535' -> all; '22,80' / '1-1024' -> ranges; junk -> null
    if (spec === '-') return { all: true };
    var out = [];
    String(spec).split(',').forEach(function (p) {
      var r = p.split('-');
      if (r.length === 2 && /^\d+$/.test(r[0]) && /^\d+$/.test(r[1])) out.push([+r[0], +r[1]]);
      else if (/^\d+$/.test(p)) out.push([+p, +p]);
      else out.push(null);
    });
    if (!out.length || out.some(function (x) { return x === null; })) return null;
    if (out.length === 1 && out[0][0] <= 1 && out[0][1] >= 65535) return { all: true };
    return { ranges: out };
  }
  function inSpec(port, spec) {
    if (!spec) return port < 10000;    // the default top-1000 list holds every well-known port here, not 16379
    if (spec.all) return true;
    return spec.ranges.some(function (r) { return port >= r[0] && port <= r[1]; });
  }
  function targets(arg) {
    if (!arg) return null;
    var m = /^10\.10\.20\.(\d{1,3})(\/24|-(\d{1,3}))?$/.exec(arg);
    if (m && m[2] === '/24') return Object.keys(NET.hosts).concat(['__range']);
    if (m && m[3]) return Object.keys(NET.hosts).filter(function (h) { var n = +h.split('.')[3]; return n >= +m[1] && n <= +m[3]; }).concat(['__range']);
    if (m) return [arg];
    return 'out';
  }
  /* One command -> {out: text, found: the forgotten service identified, ranges: a range was scanned, allPorts, scopeHit} */
  function scanRun(cmd) {
    var t = String(cmd || '').trim().split(/\s+/).filter(Boolean);
    if (!t.length) return { out: '' };
    if (t[0] === 'help') return { out: 'Try: nmap -sn 10.10.20.0/24        which hosts are up?\n     nmap 10.10.20.10              the top 1,000 TCP ports\n     nmap -p- 10.10.20.10          all 65,535 ports\n     nmap -sV -p 22,80 10.10.20.10 which software and version?\n     nmap -O 10.10.20.10           guess the operating system\nAlso: scope, clear' };
    if (t[0] === 'scope') return { out: 'Rules of engagement: you are authorized to scan 10.10.20.0/24 only, Monday to Friday, 09:00 to 17:00.\nNo denial of service and no exploitation in this phase. Anything else is out of scope.' };
    if (t[0] === 'sudo') t = t.slice(1);
    if (t[0] !== 'nmap') return { out: t[0] + ': command not found (this terminal runs nmap, help, scope and clear)' };
    var o = { sn: false, sV: false, O: false, sC: false, ports: null, target: null, sU: false, bad: null };
    for (var i = 1; i < t.length; i++) {
      var a = t[i];
      if (a === '-sn') o.sn = true;
      else if (a === '-sV') o.sV = true;
      else if (a === '-O') o.O = true;
      else if (a === '-A') { o.sV = true; o.O = true; o.sC = true; }
      else if (a === '-sC' || a.indexOf('--script') === 0) o.sC = true;
      else if (a === '-sS' || a === '-sT' || a === '-Pn' || a === '-v' || a === '-n' || /^-T[0-5]$/.test(a) || a === '--open') { /* accepted, no visible change */ }
      else if (a === '-sU') o.sU = true;
      else if (a === '-p-') o.ports = portsSpec('-');
      else if (a === '-p') { o.ports = portsSpec(t[++i] || ''); if (!o.ports) o.bad = 'bad port list'; }
      else if (a.indexOf('-p') === 0) { o.ports = portsSpec(a.slice(2)); if (!o.ports) o.bad = 'bad port list'; }
      else if (a[0] === '-') o.bad = 'unknown option ' + a + ' (type help)';
      else o.target = a;
    }
    if (o.bad) return { out: 'nmap: ' + o.bad };
    var tg = targets(o.target);
    if (!tg) return { out: 'nmap: no target given. Example: nmap 10.10.20.10' };
    if (tg === 'out') return { out: 'Out of scope: ' + o.target + ' is not in 10.10.20.0/24. Scanning it would be unauthorized. Stop and check the rules of engagement.', scopeHit: true };
    var lines = ['Starting ' + NET.version], range = tg.indexOf('__range') >= 0, found = false;
    var live = tg.filter(function (h) { return NET.hosts[h]; });
    if (!range && !live.length) return { out: lines.concat(['Note: Host seems down. If it is really up, but blocking our ping probes, try -Pn', 'Nmap done: 1 IP address (0 hosts up)']).join('\n') };
    if (o.sn) {
      live.forEach(function (h, k) { lines.push('Nmap scan report for ' + NET.hosts[h].name + ' (' + h + ')', 'Host is up (0.00' + (2 + k) + 's latency).'); });
      lines.push('Nmap done: ' + (range ? 256 : 1) + ' IP address' + (range ? 'es' : '') + ' (' + live.length + ' host' + (live.length === 1 ? '' : 's') + ' up)');
      return { out: lines.join('\n'), ranges: range };
    }
    if (o.sU) return { out: lines.concat(['UDP scans are slow and noisy; this lab covers TCP. (On a real test: -sU --top-ports 50 on chosen hosts.)']).join('\n') };
    live.forEach(function (h) {
      var host = NET.hosts[h], open = host.ports.filter(function (p) { return inSpec(p[0], o.ports); });
      var scanned = !o.ports ? NET.top : (o.ports.all ? 65535 : o.ports.ranges.reduce(function (s, r) { return s + r[1] - r[0] + 1; }, 0));
      lines.push('Nmap scan report for ' + host.name + ' (' + h + ')', 'Host is up (0.0021s latency).');
      if (scanned - open.length > 0) lines.push('Not shown: ' + num(scanned - open.length) + ' closed tcp ports (reset)');
      if (open.length) {
        lines.push(o.sV ? 'PORT      STATE SERVICE       VERSION' : 'PORT      STATE SERVICE');
        open.forEach(function (p) {
          var svc = (o.sV && p[0] === 16379) ? 'redis' : p[2];
          var ln = (p[0] + '/' + p[1] + '          ').slice(0, 10) + 'open  ' + (svc + '              ').slice(0, 14);
          if (o.sV) ln += p[3];
          lines.push(ln);
          if (o.sC && p[0] === 16379) lines.push('| redis-info:', '|   Version: 4.0.9', '|   Role: master', '|_  Note: the server answered INFO without a password');
          if (o.sC && p[0] === 445) lines.push('| smb2-security-mode:', '|_  Message signing enabled but not required');
          if (o.sV && p[0] === 16379) found = true;
        });
      }
      if (o.O) lines.push('OS details: ' + host.os);
    });
    lines.push((o.sV ? 'Service detection performed. ' : '') + 'Nmap done: ' + (range ? 256 : 1) + ' IP address' + (range ? 'es' : '') + ' (' + live.length + ' host' + (live.length === 1 ? '' : 's') + ' up)');
    return { out: lines.join('\n'), found: found, ranges: range, allPorts: !!(o.ports && (o.ports.all || o.ports.ranges.some(function (r) { return r[0] <= 16379 && r[1] >= 16379; }))) };
  }
  function labScan(el, done) {
    var st = { sweep: false, all: false, found: false, scope: false }, fired = false, hist = [], hi = 0;
    var inId = id('cmd');
    el.innerHTML = '<div class="lab lab-scan"><div class="lab-brief"><b>The setup:</b> Halden Logistics hired you to test its office network, <b>10.10.20.0/24</b>. ' +
      'Their IT lead swears every server is accounted for. Find the live hosts, map their services, and look for the thing nobody remembers. ' +
      'Type <code>help</code> for example commands. Everything here is simulated.</div>' +
      '<div class="lab-cols"><div class="lab-ctl"><b>Your objectives</b><div data-r="steps"></div>' +
      '<p class="small muted">Tip: a plain nmap scan checks the 1,000 most common ports. Services on unusual ports hide outside that list.</p></div>' +
      '<div class="lab-out"><div class="lab-term" role="log" aria-live="polite" aria-label="Terminal output" tabindex="0" data-r="out"></div>' +
      '<form class="lab-prompt" data-r="form"><label for="' + inId + '">tester@lab:~$</label><input id="' + inId + '" data-r="in" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="nmap -sn 10.10.20.0/24"><button type="submit" class="ui-btn btn-primary">Run</button></form>' +
      '<p class="lab-verdict" data-r="verdict" role="status"></p></div></div></div>';
    function q(s) { return el.querySelector(s); }
    var out = q('[data-r=out]'), input = q('[data-r=in]');
    function print(text, cls) {
      var pre = document.createElement('pre');
      if (cls) pre.className = cls;
      pre.textContent = text;
      out.appendChild(pre);
      while (out.childNodes.length > 60) out.removeChild(out.firstChild);
      out.scrollTop = out.scrollHeight;
    }
    function draw() {
      q('[data-r=steps]').innerHTML = steps([[st.sweep, 'Sweep the whole range: which hosts are up?'], [st.all, 'Scan every port on the host that looks forgotten, not just the top 1,000'],
        [st.found, 'Identify the software on the odd port with version detection (-sV)']]);
      var v = q('[data-r=verdict]');
      v.className = 'lab-verdict ' + (st.found ? 'ok' : '');
      if (st.found) v.textContent = 'Found it: an old Redis on port 16379 that answers without a password. On a real test you stop here, save the evidence and call the client: an unauthenticated Redis can often be turned into code execution. The fix: remove it, or bind it to localhost and require authentication.';
      else if (st.scope) v.textContent = 'Careful: that target was outside the signed scope. Real testers check scope before every scan; it is what makes the work legal.';
      else v.textContent = 'Work like a tester: discover, then enumerate, then identify. Every command and its output goes into your notes.';
    }
    function run(cmd) {
      print('tester@lab:~$ ' + cmd, 'cmd');
      if (cmd.trim() === 'clear') { out.textContent = ''; return; }
      var r = scanRun(cmd);
      if (r.out) print(r.out);
      if (r.scopeHit) st.scope = true;
      if (r.ranges && /-sn/.test(cmd)) st.sweep = true;
      if (r.allPorts && /10\.10\.20\.(23\b|0\/24)/.test(cmd)) st.all = true;
      if (r.found) st.found = true;
      draw();
      if (st.found && !fired && done) { fired = true; done(100, JSON.stringify({ sweep: st.sweep, all: st.all, cmds: hist.length })); }
    }
    function onSubmit(e) {
      e.preventDefault();
      var c = input.value;
      if (!c.trim()) return;
      hist.push(c); hi = hist.length; input.value = '';
      run(c);
    }
    function onKey(e) {
      if (e.key === 'ArrowUp' && hi > 0) { hi -= 1; input.value = hist[hi]; e.preventDefault(); }
      else if (e.key === 'ArrowDown' && hi < hist.length) { hi += 1; input.value = hist[hi] || ''; e.preventDefault(); }
    }
    var form = q('[data-r=form]');
    form.addEventListener('submit', onSubmit);
    input.addEventListener('keydown', onKey);
    print(NET.version + '. Authorized scope: 10.10.20.0/24. Type help.');
    draw();
    return function () { form.removeEventListener('submit', onSubmit); input.removeEventListener('keydown', onKey); };
  }

  /* ================================================================ sqli: a login form built from string concatenation
     A tiny SQL WHERE-clause evaluator (literals, columns, = <> != < > LIKE, AND OR NOT, parentheses, -- # and slash-star
     comments). Goal: log in as admin without the password, then switch on parameterized queries and see the same input fail. */
  var SQL = {
    rows: [{ id: 1, username: 'admin', password: 'Wq7#pL2v!xR9', role: 'admin' },
           { id: 2, username: 'j.ortiz', password: 'tulips-in-may-88', role: 'staff' },
           { id: 3, username: 's.kim', password: 'correct-horse-77', role: 'staff' }],
    head: 'SELECT id, username, role FROM users WHERE '
  };
  function sqlTokens(src) {
    var t = [], i = 0, m;
    while (i < src.length) {
      var c = src[i], rest = src.slice(i);
      if (/\s/.test(c)) { i++; continue; }
      if (rest.indexOf('--') === 0 || c === '#') { t.push({ k: 'comment', v: rest }); break; }
      if (rest.indexOf('/*') === 0) { var e = src.indexOf('*/', i + 2); if (e < 0) { t.push({ k: 'comment', v: rest }); break; } i = e + 2; continue; }
      if (c === "'" || c === '"') {
        var j = i + 1, s = '';
        for (;;) {
          if (j >= src.length) throw { sql: 'ERROR: unterminated quoted string at or near "' + src.slice(i, i + 24) + '"' };
          if (src[j] === c && src[j + 1] === c) { s += c; j += 2; continue; }
          if (src[j] === c) break;
          s += src[j]; j++;
        }
        t.push({ k: 'str', v: s }); i = j + 1; continue;
      }
      if ((m = /^\d+(\.\d+)?/.exec(rest))) { t.push({ k: 'num', v: +m[0] }); i += m[0].length; continue; }
      if ((m = /^[A-Za-z_][A-Za-z0-9_]*/.exec(rest))) {
        var w = m[0].toUpperCase();
        if (['AND', 'OR', 'NOT', 'LIKE', 'UNION', 'SELECT', 'TRUE', 'FALSE', 'NULL', 'SLEEP'].indexOf(w) >= 0) t.push({ k: 'kw', v: w });
        else t.push({ k: 'id', v: m[0].toLowerCase() });
        i += m[0].length; continue;
      }
      if ((m = /^(<>|!=|<=|>=|\|\||&&|=|<|>|\(|\)|,|;)/.exec(rest))) { t.push({ k: 'op', v: m[0] }); i += m[0].length; continue; }
      throw { sql: 'ERROR: syntax error at or near "' + c + '"' };
    }
    return t;
  }
  function sqlParse(tokens) {
    var p = 0, comment = null;
    var list = tokens.filter(function (x) { if (x.k === 'comment') { comment = x.v; return false; } return true; });
    function is(k, v) { var x = list[p]; return x && x.k === k && (v === undefined || x.v === v); }
    function near() { var x = list[p]; return x ? String(x.k === 'str' ? "'" + x.v + "'" : x.v) : 'end of input'; }
    function fail() { throw { sql: 'ERROR: syntax error at or near "' + near() + '"' }; }
    function primary() {
      var x = list[p];
      if (!x) throw { sql: 'ERROR: syntax error at end of input' };
      if (is('op', '(')) { p++; var e = orE(); if (!is('op', ')')) fail(); p++; return e; }
      if (x.k === 'str' || x.k === 'num') { p++; return { lit: x.v }; }
      if (is('kw', 'TRUE')) { p++; return { lit: 1 }; }
      if (is('kw', 'FALSE')) { p++; return { lit: 0 }; }
      if (is('kw', 'NULL')) { p++; return { lit: null }; }
      if (is('kw', 'SLEEP')) { p++; if (!is('op', '(')) fail(); p++; var a = orE(); if (!is('op', ')')) fail(); p++; return { sleep: a }; }
      if (x.k === 'id') { p++; return { col: x.v }; }
      fail();
    }
    function cmp() {
      var l = primary();
      if (list[p] && list[p].k === 'op' && ['=', '<>', '!=', '<', '>', '<=', '>='].indexOf(list[p].v) >= 0) { var op = list[p].v; p++; return { op: op, l: l, r: primary() }; }
      if (is('kw', 'LIKE')) { p++; return { op: 'LIKE', l: l, r: primary() }; }
      return l;
    }
    function notE() { if (is('kw', 'NOT')) { p++; return { op: 'NOT', l: notE() }; } return cmp(); }
    function andE() { var l = notE(); while (is('kw', 'AND') || is('op', '&&')) { p++; l = { op: 'AND', l: l, r: notE() }; } return l; }
    function orE() { var l = andE(); while (is('kw', 'OR') || is('op', '||')) { p++; l = { op: 'OR', l: l, r: andE() }; } return l; }
    var tree = orE();
    if (p < list.length) {
      if (is('op', ';')) throw { sql: 'ERROR: cannot insert multiple commands into a prepared statement', stacked: true };
      if (is('kw', 'UNION')) throw { sql: 'ERROR: each UNION query must have the same number of columns', union: true };
      fail();
    }
    return { tree: tree, comment: comment };
  }
  function tru(v) { if (v === null) return false; if (typeof v === 'number') return v !== 0; var f = parseFloat(v); return !isNaN(f) && f !== 0; }
  function sqlEval(n, row) {
    if ('lit' in n) return n.lit;
    if ('col' in n) { if (!(n.col in row)) throw { sql: 'ERROR: column "' + n.col + '" does not exist' }; return row[n.col]; }
    if ('sleep' in n) return 0;
    if (n.op === 'AND') return tru(sqlEval(n.l, row)) && tru(sqlEval(n.r, row)) ? 1 : 0;
    if (n.op === 'OR') return tru(sqlEval(n.l, row)) || tru(sqlEval(n.r, row)) ? 1 : 0;
    if (n.op === 'NOT') return tru(sqlEval(n.l, row)) ? 0 : 1;
    var a = sqlEval(n.l, row), b = sqlEval(n.r, row);
    if (a === null || b === null) return null;
    if (typeof a === 'number' || typeof b === 'number') { a = typeof a === 'number' ? a : (parseFloat(a) || 0); b = typeof b === 'number' ? b : (parseFloat(b) || 0); }
    if (n.op === 'LIKE') {
      var re = new RegExp('^' + String(b).replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/%/g, '.*').replace(/_/g, '.') + '$', 'i');
      return re.test(String(a)) ? 1 : 0;
    }
    return ({ '=': a === b, '<>': a !== b, '!=': a !== b, '<': a < b, '>': a > b, '<=': a <= b, '>=': a >= b })[n.op] ? 1 : 0;
  }
  /* -> {query, rows, user: first row or null, error, bypass: signed in without that row's password} */
  function sqlLogin(u, pw, param) {
    u = String(u == null ? '' : u); pw = String(pw == null ? '' : pw);
    if (param) {
      var hit = SQL.rows.filter(function (r) { return r.username === u && r.password === pw; });
      return { query: SQL.head + 'username = $1 AND password = $2', params: [u, pw], rows: hit, user: hit[0] || null, bypass: false };
    }
    var where = "username = '" + u + "' AND password = '" + pw + "'";
    var res = { query: SQL.head + where, rows: [], user: null, error: null, bypass: false };
    try {
      var ast = sqlParse(sqlTokens(where));
      res.rows = SQL.rows.filter(function (r) { return tru(sqlEval(ast.tree, r)); });
      res.user = res.rows[0] || null;
      res.bypass = !!(res.user && res.user.password !== pw);
    } catch (e) {
      if (!e || !e.sql) throw e;
      res.error = e.sql; res.union = !!e.union; res.stacked = !!e.stacked;
    }
    return res;
  }
  function labSqli(el, done) {
    var st = { u: '', p: '', param: false }, won = null, fired = false, triedFixed = false;
    var uId = id('u'), pId = id('p');
    el.innerHTML = '<div class="lab lab-sqli"><div class="lab-brief"><b>The setup:</b> the staff portal of Brightwater Dental builds its login query by gluing your input into a string. ' +
      'You are on an authorized test. Get in as the administrator without knowing the password, then switch on the fix and replay the same input. ' +
      'Watch the query change as you type.</div>' +
      '<div class="lab-cols"><div class="lab-ctl"><div class="lab-login"><b>Staff portal sign-in</b>' +
      '<label for="' + uId + '">Username</label><input id="' + uId + '" data-k="u" autocomplete="off" autocapitalize="off" spellcheck="false">' +
      '<label for="' + pId + '">Password</label><input id="' + pId + '" data-k="p" autocomplete="off" spellcheck="false"></div>' +
      tog('param', 'Use a parameterized query (the fix)', 'Your input travels separately from the SQL text, so it can never change the query', st.param) +
      '<div data-r="steps"></div><details class="lab-hint"><summary>Stuck? A hint</summary><p>The username ends up inside quotes. What happens if your username contains a quote of its own, followed by something that is always true? In SQL, two dashes start a comment.</p></details></div>' +
      '<div class="lab-out"><b class="small">The query the server runs</b><pre tabindex="0" class="lab-code" data-r="query" aria-live="polite"></pre>' +
      '<b class="small">What the database answers</b><pre tabindex="0" class="lab-code lab-resp" data-r="resp"></pre>' +
      '<p class="lab-verdict" data-r="verdict" role="status"></p></div></div></div>';
    function q(s) { return el.querySelector(s); }
    function draw() {
      var r = sqlLogin(st.u, st.p, st.param), qe = q('[data-r=query]');
      qe.textContent = '';
      if (st.param) {
        qe.appendChild(document.createTextNode(r.query + '\n'));
        var pp = document.createElement('span'); pp.className = 'sq-param';
        pp.textContent = '-- sent separately as values: $1 = ' + JSON.stringify(st.u) + ', $2 = ' + JSON.stringify(st.p);
        qe.appendChild(pp);
      } else {
        [[SQL.head + "username = '", ''], [st.u, 'sq-in'], ["' AND password = '", ''], [st.p, 'sq-in'], ["'", '']].forEach(function (part) {
          var s = document.createElement('span'); if (part[1]) s.className = part[1]; s.textContent = part[0]; qe.appendChild(s);
        });
      }
      var resp = q('[data-r=resp]');
      if (r.error) resp.textContent = r.error;
      else if (!st.u && !st.p) resp.textContent = '(waiting for input)';
      else resp.textContent = r.rows.length ? r.rows.length + ' row' + (r.rows.length === 1 ? '' : 's') + ' returned. Signed in as ' + r.user.username + ' (role: ' + r.user.role + ')' : '0 rows returned. Sign-in failed.';
      if (!st.param && r.bypass && r.user.role === 'admin') won = { u: st.u, p: st.p };
      if (st.param && won && st.u === won.u && st.p === won.p) triedFixed = true;
      q('[data-r=steps]').innerHTML = steps([[!!won, 'Sign in as admin without the password'], [triedFixed, 'Turn on the parameterized query and replay the exact same input']]);
      var v = q('[data-r=verdict]'), ok = !!won && triedFixed;
      v.className = 'lab-verdict ' + (ok ? 'ok' : '');
      if (ok) v.textContent = 'Same input, no effect: with a parameterized query the database receives your text as a value, never as SQL. That is the fix, not escaping quotes or a WAF rule.';
      else if (won && !st.param) v.textContent = 'You are in as admin. Your input closed the quote and rewrote the logic of the WHERE clause. Now turn on the parameterized query and replay it.';
      else if (st.param) v.textContent = won ? 'Replay the exact input that got you in.' : 'The fix is on. Turn it off first to find the injection.';
      else if (r.error) v.textContent = r.union ? 'Good instinct: UNION works where results are displayed. This page only checks whether a row comes back, so make the WHERE clause true for the admin row.' : r.stacked ? 'Stacked queries are refused by this driver. Stay inside the WHERE clause.' : 'A database error leaked to the page. That alone is a finding: it proves your input reaches the SQL and shows you the syntax. Now make it valid.';
      else if (r.user) v.textContent = 'Signed in as ' + r.user.username + ', but you need the admin account.';
      else v.textContent = 'Your input is pasted between the quotes. Can you close the quote early?';
      if (ok && !fired && done) { fired = true; done(100, JSON.stringify({ payload: String(won.u).slice(0, 80) })); }
    }
    var stop = wire(el, function (e) { st[e.target.getAttribute('data-k')] = val(e); draw(); });
    draw();
    return stop;
  }

  /* ================================================================ xss: a stored comment (between tags) or a search field (attribute)
     The input is NEVER inserted as HTML: a small analyser decides what a browser would do, and the page describes that. */
  function htmlEncode(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#x27;' }[c]; }); }
  var AUTO = /\son(error|load|focus|toggle|begin|animationstart|pageshow)\s*=/i;
  function bodyPayload(s) {                 // what a browser would run if s landed raw between tags
    if (/<script\b[^>]*>/i.test(s)) return { kind: 'script', auto: true };
    var tag = /<([a-z][a-z0-9-]*)\b([^>]*)>?/ig, m;
    while ((m = tag.exec(s))) {
      var attrs = m[2] || '';
      if (/\son[a-z]+\s*=/i.test(attrs)) return { kind: 'handler', auto: AUTO.test(attrs) || /autofocus/i.test(attrs) };
      if (/\b(href|src|action|formaction)\s*=\s*["']?\s*javascript:/i.test(attrs)) return { kind: 'jsurl', auto: false };
    }
    return null;
  }
  function xssAnalyze(input, ctx, encode, csp) {
    input = String(input == null ? '' : input);
    var shown = encode ? htmlEncode(input) : input;
    var html = ctx === 'attr' ? '<input name="q" value="' + shown + '">' : '<p class="comment">' + shown + '</p>';
    var hit = null;
    if (!encode) {
      if (ctx === 'attr') {
        var k = input.indexOf('"');
        if (k >= 0) {
          var rest = input.slice(k + 1);
          if (/^\s*>/.test(rest)) hit = bodyPayload(rest.replace(/^\s*>/, ''));
          else if (/(^|\s)on[a-z]+\s*=/i.test(rest)) hit = { kind: 'handler', auto: AUTO.test(' ' + rest) || /autofocus/i.test(rest) };
        }
      } else hit = bodyPayload(input);
    }
    return { html: html, fires: !!hit && !csp, blocked: !!hit && !!csp, hit: hit };
  }
  function labXss(el, done) {
    var st = { text: '', ctx: 'body', encode: false, csp: false }, fired = false, firedWith = null, fixed = false;
    var tId = id('t');
    el.innerHTML = '<div class="lab lab-xss"><div class="lab-brief"><b>The setup:</b> Northgate Clinic runs a patient forum. Comments are saved and shown to everyone, including the nurses who moderate them while signed in. ' +
      'On this authorized test, get a script to run in their browsers with the classic harmless proof, alert(1). Then turn on output encoding and replay it.</div>' +
      '<div class="lab-cols"><div class="lab-ctl">' +
      seg('ctx', 'Where your text lands', [['body', 'A comment, between tags'], ['attr', 'A search box value attribute']], st.ctx) +
      '<label for="' + tId + '"><b>Your input</b></label><textarea id="' + tId + '" data-k="text" rows="3" spellcheck="false" autocomplete="off"></textarea>' +
      tog('encode', 'Context-aware output encoding (the fix)', 'Turn the characters that mean something in HTML into harmless entities', st.encode) +
      tog('csp', 'Content Security Policy with nonces (a second layer)', 'The browser refuses inline scripts and event handlers it did not get a nonce for', st.csp) +
      '<div data-r="steps"></div><details class="lab-hint"><summary>Stuck? A hint</summary><p>Between tags, a script tag works, and so does an image whose source fails to load and whose error handler calls alert(1). Inside an attribute, close the quote first.</p></details></div>' +
      '<div class="lab-out"><b class="small">The HTML the server sends</b><pre tabindex="0" class="lab-code" data-r="html"></pre>' +
      '<b class="small">What the nurse\'s browser does</b><div class="lab-page" data-r="page" aria-live="polite"></div>' +
      '<p class="lab-verdict" data-r="verdict" role="status"></p></div></div></div>';
    function q(s) { return el.querySelector(s); }
    function draw() {
      var r = xssAnalyze(st.text, st.ctx, st.encode, st.csp);
      q('[data-r=html]').textContent = r.html;            // shown as text, never parsed
      var page = q('[data-r=page]');
      page.className = 'lab-page' + (r.fires ? ' fired' : r.blocked ? ' blocked' : '');
      if (!st.text) page.textContent = 'The page renders normally.';
      else if (r.fires) page.textContent = 'alert(1) ran' + (r.hit.auto ? ' as soon as the page loaded' : ' when the nurse moved the mouse or clicked') + '. A real attacker would act as the nurse, read what the page shows, or rewrite it.';
      else if (r.blocked) page.textContent = 'Blocked: the browser refused to run the inline script (Content Security Policy). The injection is still there: fix the output.';
      else page.textContent = 'Shown as plain text. Nothing runs.';
      if (r.fires && !st.encode) firedWith = { text: st.text, ctx: st.ctx };
      if (st.encode && firedWith && firedWith.text === st.text && firedWith.ctx === st.ctx) fixed = true;
      q('[data-r=steps]').innerHTML = steps([[!!firedWith, 'Make alert(1) run with no defenses on'], [fixed, 'Turn on output encoding and replay the exact same input']]);
      var v = q('[data-r=verdict]'), ok = !!firedWith && fixed;
      v.className = 'lab-verdict ' + (ok ? 'ok' : '');
      if (ok) v.textContent = 'Encoded, the payload is just text on the page. Output encoding for the right context is the fix; CSP is the safety net for the day someone forgets.';
      else if (firedWith && !st.encode) v.textContent = 'It ran. Stored XSS fires for every visitor, which is why it usually rates higher than reflected XSS. Now turn on encoding and replay it.';
      else if (r.blocked) v.textContent = 'CSP stopped it: defense in depth. Turn CSP off to prove the bug first; a report needs the root cause.';
      else if (st.ctx === 'attr' && st.text && st.text.indexOf('"') < 0) v.textContent = 'Your text is stuck inside value="...". Close the attribute with a double quote first.';
      else v.textContent = 'Try the alert(1) proof. Professionals use harmless proofs like this one on client systems, never a real payload.';
      if (ok && !fired && done) { fired = true; done(100, JSON.stringify({ ctx: firedWith.ctx, kind: (xssAnalyze(firedWith.text, firedWith.ctx, false, false).hit || {}).kind })); }
    }
    var stop = wire(el, function (e) { st[e.target.getAttribute('data-k')] = val(e); draw(); });
    draw();
    return stop;
  }

  /* ================================================================ idor: a REST API that trusts the id in the URL */
  var INV = {
    me: 2081,
    rows: {
      10398: { customer: 1517, name: 'Okafor Supplies Ltd', total: 4310.00, items: 'Pallet racking, 6 bays', address: '44 Quay Road, Unit 3' },
      10405: { customer: 1177, name: 'Marcus Lee', total: 89.50, items: 'Replacement filter cartridges x5', address: '18 Linden Ave, Apt 2' },
      10411: { customer: 3302, name: 'Priya Nair', total: 1260.00, items: 'Office chairs x4', address: '7 Harbor Lane' },
      10412: { customer: 2081, name: 'Dana Ruiz', total: 184.20, items: 'Desk lamp, cable trays x3', address: '12 Birch Street' },
      10413: { customer: 2290, name: 'Ellis Byrne', total: 742.10, items: 'Standing desk frame', address: '301 Mill Road' },
      10414: { customer: 1932, name: 'Northpoint Physio', total: 2980.00, items: 'Treatment tables x2', address: '9 Station Square' },
      10415: { customer: 2081, name: 'Dana Ruiz', total: 39.00, items: 'Monitor arm', address: '12 Birch Street' },
      10416: { customer: 1177, name: 'Marcus Lee', total: 12.99, items: 'Label tape', address: '18 Linden Ave, Apt 2' }
    }
  };
  function idorFetch(inv, checkOwner) {
    var s = String(inv == null ? '' : inv).trim();
    if (!/^\d+$/.test(s)) return { status: 400, body: { error: 'invoice id must be a number' } };
    var n = parseInt(s, 10), r = INV.rows[n];
    if (!r) return { status: 404, body: { error: 'not found' } };
    if (checkOwner && r.customer !== INV.me) return { status: 404, body: { error: 'not found' }, denied: true };
    return { status: 200, body: { invoice: n, customer_id: r.customer, name: r.name, address: r.address, items: r.items, total: r.total }, other: r.customer !== INV.me };
  }
  function labIdor(el, done) {
    var st = { inv: '10412', check: false }, leaked = null, closed = false, fired = false;
    var iId = id('inv');
    el.innerHTML = '<div class="lab lab-idor"><div class="lab-brief"><b>The setup:</b> you are testing the customer portal of Oakline Office Supply with your own test account, ' +
      'customer <b>2081</b> (Dana Ruiz). When you open an invoice, the app calls the API below. Find out whether the API checks that an invoice is really yours.</div>' +
      '<div class="lab-cols"><div class="lab-ctl"><form class="lab-req" data-r="form"><label for="' + iId + '"><b>GET /api/v1/invoices/</b></label>' +
      '<div class="row"><input id="' + iId + '" data-k="inv" inputmode="numeric" autocomplete="off" value="' + st.inv + '"><button type="submit" class="ui-btn btn-primary">Send</button></div></form>' +
      '<pre tabindex="0" class="lab-code small">Authorization: Bearer (Dana\'s session token)\nAccept: application/json</pre>' +
      tog('check', 'Server-side ownership check (the fix)', 'Look the invoice up by its id AND the caller\'s customer id, on every request', st.check) +
      '<div data-r="steps"></div><details class="lab-hint"><summary>Stuck? A hint</summary><p>Your invoices are 10412 and 10415. Invoice numbers look sequential. What is next door?</p></details></div>' +
      '<div class="lab-out"><b class="small">Response</b><pre tabindex="0" class="lab-code lab-resp" data-r="resp" aria-live="polite"></pre>' +
      '<p class="lab-verdict" data-r="verdict" role="status"></p></div></div></div>';
    function q(s) { return el.querySelector(s); }
    function send() {
      var r = idorFetch(st.inv, st.check), n = String(parseInt(st.inv, 10));
      q('[data-r=resp]').textContent = 'HTTP/1.1 ' + r.status + ' ' + ({ 200: 'OK', 400: 'Bad Request', 404: 'Not Found' })[r.status] + '\nContent-Type: application/json\n\n' + JSON.stringify(r.body, null, 2);
      if (r.status === 200 && r.other && !st.check) leaked = n;
      if (st.check && leaked && n === leaked && r.status === 404) closed = true;
      draw();
    }
    function draw() {
      q('[data-r=steps]').innerHTML = steps([[!!leaked, 'Read an invoice that belongs to another customer'], [closed, 'Turn on the ownership check and request that same invoice again']]);
      var v = q('[data-r=verdict]'), ok = !!leaked && closed;
      v.className = 'lab-verdict ' + (ok ? 'ok' : '');
      if (ok) v.textContent = 'Fixed: the server now answers 404, the same as for an invoice that does not exist, so nobody can even learn which ids are real. Authorization is checked on the server, per object, on every request.';
      else if (leaked && !st.check) v.textContent = 'That is an IDOR (OWASP calls it broken object level authorization): another customer\'s name, address and order from one changed number. A report shows two accounts, the request and the response. Now turn on the fix.';
      else if (st.check && !leaked) v.textContent = 'Turn the fix off first and find the bug.';
      else v.textContent = 'Change the invoice number and send the request.';
      if (ok && !fired && done) { fired = true; done(100, JSON.stringify({ invoice: leaked })); }
    }
    function onSubmit(e) { e.preventDefault(); send(); }
    var form = q('[data-r=form]');
    form.addEventListener('submit', onSubmit);
    var stop = wire(el, function (e) { st[e.target.getAttribute('data-k')] = val(e); if (e.target.type === 'checkbox') send(); });
    send();
    return function () { stop(); form.removeEventListener('submit', onSubmit); };
  }

  /* ================================================================ jwt: forge a token two ways, then harden the server */
  var K256 = [0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5, 0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3,
    0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174, 0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967, 0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13,
    0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85, 0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3, 0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208,
    0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2];
  function utf8(s) { return Array.prototype.slice.call(new TextEncoder().encode(String(s))); }
  function sha256(bytes) {
    var H = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19];
    var m = bytes.slice(), l = bytes.length * 8;
    m.push(0x80);
    while (m.length % 64 !== 56) m.push(0);
    for (var s = 7; s >= 0; s--) m.push(s >= 4 ? 0 : (l >>> (s * 8)) & 0xff);
    var w = new Array(64);
    for (var i = 0; i < m.length; i += 64) {
      for (var t = 0; t < 16; t++) w[t] = (m[i + 4 * t] << 24) | (m[i + 4 * t + 1] << 16) | (m[i + 4 * t + 2] << 8) | m[i + 4 * t + 3];
      for (t = 16; t < 64; t++) {
        var x = w[t - 15], y = w[t - 2];
        var s0 = ((x >>> 7) | (x << 25)) ^ ((x >>> 18) | (x << 14)) ^ (x >>> 3), s1 = ((y >>> 17) | (y << 15)) ^ ((y >>> 19) | (y << 13)) ^ (y >>> 10);
        w[t] = (w[t - 16] + s0 + w[t - 7] + s1) | 0;
      }
      var a = H[0], b = H[1], c = H[2], d = H[3], e = H[4], f = H[5], g = H[6], h = H[7];
      for (t = 0; t < 64; t++) {
        var S1 = ((e >>> 6) | (e << 26)) ^ ((e >>> 11) | (e << 21)) ^ ((e >>> 25) | (e << 7)), ch = (e & f) ^ (~e & g);
        var t1 = (h + S1 + ch + K256[t] + w[t]) | 0;
        var S0 = ((a >>> 2) | (a << 30)) ^ ((a >>> 13) | (a << 19)) ^ ((a >>> 22) | (a << 10)), mj = (a & b) ^ (a & c) ^ (b & c);
        var t2 = (S0 + mj) | 0;
        h = g; g = f; f = e; e = (d + t1) | 0; d = c; c = b; b = a; a = (t1 + t2) | 0;
      }
      H[0] = (H[0] + a) | 0; H[1] = (H[1] + b) | 0; H[2] = (H[2] + c) | 0; H[3] = (H[3] + d) | 0;
      H[4] = (H[4] + e) | 0; H[5] = (H[5] + f) | 0; H[6] = (H[6] + g) | 0; H[7] = (H[7] + h) | 0;
    }
    var out = [];
    H.forEach(function (v) { out.push((v >>> 24) & 0xff, (v >>> 16) & 0xff, (v >>> 8) & 0xff, v & 0xff); });
    return out;
  }
  function sha256hex(s) { return sha256(utf8(s)).map(function (b) { return ('0' + b.toString(16)).slice(-2); }).join(''); }
  function hmac(key, msg) {
    var k = utf8(key);
    if (k.length > 64) k = sha256(k);
    while (k.length < 64) k.push(0);
    var ip = k.map(function (b) { return b ^ 0x36; }), op = k.map(function (b) { return b ^ 0x5c; });
    return sha256(op.concat(sha256(ip.concat(utf8(msg)))));
  }
  function b64u(bytes) {
    var s = '';
    bytes.forEach(function (b) { s += String.fromCharCode(b); });
    return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  }
  function unb64u(s) {
    try {
      var bin = atob(String(s).replace(/-/g, '+').replace(/_/g, '/')), a = [];
      for (var i = 0; i < bin.length; i++) a.push(bin.charCodeAt(i));
      return new TextDecoder().decode(new Uint8Array(a));
    } catch (e) { return null; }
  }
  var JWT = {
    header: '{"alg":"HS256","typ":"JWT"}',
    payload: '{"sub":"2081","name":"Dana Ruiz","role":"customer","iat":1766188800,"exp":1766192400}',
    weak: 'changeme', strong: 'k7Hc2Qm9Vx4Lp8Zr1Tn6Wy3Bs5Dg0Fa2Je9Ku4Mq7Pt1',
    wordlist: ['secret', 'password', '123456', 'jwt', 'jwtsecret', 'admin', 'letmein', 'changeme', 'supersecret', 'qwerty', 'default', 'key']
  };
  function jwtMake(headerText, payloadText, mode, secret) {   // mode: 'hs' (sign with secret) | 'none' (empty signature) | 'raw:<sig>'
    var hp = b64u(utf8(headerText)) + '.' + b64u(utf8(payloadText));
    if (mode === 'none') return hp + '.';
    if (mode.indexOf('raw:') === 0) return hp + '.' + mode.slice(4);
    return hp + '.' + b64u(hmac(secret, hp));
  }
  /* server: 'legacy' trusts the alg in the header (accepts none) and signs with a weak secret; 'hardened' allows HS256 only, strong secret */
  function jwtVerify(token, server) {
    var parts = String(token).split('.');
    if (parts.length !== 3) return { status: 401, error: 'malformed token' };
    var hj, pj;
    try { hj = JSON.parse(unb64u(parts[0])); pj = JSON.parse(unb64u(parts[1])); } catch (e) { return { status: 401, error: 'token is not valid JSON' }; }
    if (!hj || !pj || typeof pj !== 'object') return { status: 401, error: 'token is not valid JSON' };
    var alg = String(hj.alg || ''), secret = server === 'hardened' ? JWT.strong : JWT.weak;
    if (alg.toLowerCase() === 'none') {
      if (server === 'hardened') return { status: 401, error: 'algorithm not allowed (HS256 only)' };
    } else if (alg === 'HS256') {
      if (b64u(hmac(secret, parts[0] + '.' + parts[1])) !== parts[2]) return { status: 401, error: 'invalid signature' };
    } else return { status: 401, error: 'unsupported algorithm ' + alg };
    if (pj.role !== 'admin') return { status: 403, error: 'admins only' };
    return { status: 200, body: { users: [{ id: 1, email: 'ops@oakline.example', role: 'admin' }, { id: 2081, email: 'dana@oakline.example', role: 'customer' }], more: 4212 } };
  }
  function labJwt(el, done) {
    var st = { server: 'legacy', header: JWT.header, payload: JWT.payload, sign: 'keep', secret: '' }, forged = null, fixed = false, fired = false;
    var hId = id('h'), pId = id('p'), sId = id('s');
    function original() { return jwtMake(JWT.header, JWT.payload, 'hs', st.server === 'hardened' ? JWT.strong : JWT.weak); }
    el.innerHTML = '<div class="lab lab-jwt"><div class="lab-brief"><b>The setup:</b> Oakline\'s API gives you, customer Dana Ruiz, a signed JSON Web Token. The admin endpoint <code>GET /api/admin/users</code> trusts the token\'s <code>role</code> claim. ' +
      'On this authorized test, get a 200 from the admin endpoint with a forged token, then harden the server and replay your forged token.</div>' +
      '<div class="lab-cols"><div class="lab-ctl">' + seg('server', 'The server', [['legacy', 'Legacy config'], ['hardened', 'Hardened config']], st.server) +
      '<label for="' + hId + '"><b>Header</b> <small>decoded</small></label><textarea id="' + hId + '" data-k="header" rows="2" spellcheck="false"></textarea>' +
      '<label for="' + pId + '"><b>Payload</b> <small>the decoded claims</small></label><textarea id="' + pId + '" data-k="payload" rows="4" spellcheck="false"></textarea>' +
      seg('sign', 'Signature', [['keep', 'Keep the original'], ['none', 'Drop it (for alg none)'], ['hs', 'Re-sign with a secret']], st.sign) +
      '<label for="' + sId + '"><b>Secret to sign with</b></label><div class="row"><input id="' + sId + '" data-k="secret" autocomplete="off" spellcheck="false"><button type="button" class="ui-btn btn-ghost btn-sm" data-act="crack">Try a wordlist</button></div>' +
      '<div data-r="steps"></div><details class="lab-hint"><summary>Stuck? A hint</summary><p>Two classic routes: change alg to none and drop the signature, or find out whether the signing secret is a common word, then sign your own token with role admin.</p></details></div>' +
      '<div class="lab-out"><b class="small">Your token</b><pre tabindex="0" class="lab-code lab-tok" data-r="tok"></pre><button type="button" class="ui-btn btn-primary" data-act="send">Send to GET /api/admin/users</button>' +
      '<pre tabindex="0" class="lab-code lab-resp" data-r="resp" aria-live="polite"></pre><p class="lab-verdict" data-r="verdict" role="status"></p></div></div></div>';
    function q(s) { return el.querySelector(s); }
    q('#' + hId).value = st.header; q('#' + pId).value = st.payload;
    function token() {
      if (st.sign === 'keep') return jwtMake(st.header, st.payload, 'raw:' + original().split('.')[2]);
      if (st.sign === 'none') return jwtMake(st.header, st.payload, 'none');
      return jwtMake(st.header, st.payload, 'hs', st.secret);
    }
    function draw(resp) {
      var t = token(), te = q('[data-r=tok]'); te.textContent = '';
      t.split('.').forEach(function (part, i) {
        if (i) te.appendChild(document.createTextNode('.'));
        var s = document.createElement('span'); s.className = 'tk' + i; s.textContent = part; te.appendChild(s);
      });
      if (resp) q('[data-r=resp]').textContent = 'HTTP/1.1 ' + resp.status + ' ' + ({ 200: 'OK', 401: 'Unauthorized', 403: 'Forbidden' })[resp.status] + '\n\n' + JSON.stringify(resp.body || { error: resp.error }, null, 2);
      q('[data-r=steps]').innerHTML = steps([[!!forged, 'Get a 200 from the admin endpoint on the legacy server'], [fixed, 'Switch to the hardened server and replay the same forged token']]);
      var v = q('[data-r=verdict]'), ok = !!forged && fixed;
      v.className = 'lab-verdict ' + (ok ? 'ok' : '');
      if (ok) v.textContent = 'Rejected. The hardened server ignores the token\'s own claim about its algorithm (HS256 only) and signs with a long random secret no wordlist will find. Decoding is not verifying: never trust a claim you did not check.';
      else if (forged && st.server === 'legacy') v.textContent = (forged.how === 'none' ? 'In: the server let the token choose alg none, so no signature was needed at all.' : 'In: the signing secret was a dictionary word, so you signed your own admin token.') + ' Now switch to the hardened server and send the same token.';
      else if (resp && resp.status === 401 && st.sign === 'keep' && st.payload !== JWT.payload) v.textContent = 'Editing the claims breaks the original signature. Either remove the need for a signature, or find the secret.';
      else if (resp && resp.status === 403) v.textContent = 'The signature checks out, but you are a customer. The role claim is what the server trusts.';
      else v.textContent = 'A JWT is base64url text, not encryption: anyone can read and change the claims. The signature is the only protection.';
    }
    function send() {
      var t = token(), r = jwtVerify(t, st.server);
      if (r.status === 200 && st.server === 'legacy') forged = { token: t, how: st.sign === 'none' ? 'none' : 'secret' };
      if (st.server === 'hardened' && forged && t === forged.token && r.status !== 200) fixed = true;
      draw(r);
      if (forged && fixed && !fired && done) { fired = true; done(100, JSON.stringify({ how: forged.how })); }
    }
    function crack() {
      var t = original().split('.'), hit = null;
      JWT.wordlist.forEach(function (w) { if (!hit && b64u(hmac(w, t[0] + '.' + t[1])) === t[2]) hit = w; });
      q('[data-r=resp]').textContent = hit ? 'Wordlist: tried ' + JWT.wordlist.length + ' common secrets against Dana\'s original token. Match: "' + hit + '"' :
        'Wordlist: tried ' + JWT.wordlist.length + ' common secrets against the original token. No match: this secret is not a guessable word.';
      if (hit) { st.secret = hit; q('#' + sId).value = hit; draw(); }
    }
    function onClick(e) {
      var b = e.target.closest && e.target.closest('[data-act]');
      if (!b) return;
      if (b.getAttribute('data-act') === 'send') send(); else crack();
    }
    el.addEventListener('click', onClick);
    var stop = wire(el, function (e) { st[e.target.getAttribute('data-k')] = val(e); draw(); });
    draw();
    return function () { stop(); el.removeEventListener('click', onClick); };
  }

  var LABS = { hash: labHash, scan: labScan, sqli: labSqli, xss: labXss, idor: labIdor, jwt: labJwt };
  PX.lab = function (el, name, onDone) {
    var f = LABS[name];
    if (!el || !f) return function () {};
    return f(el, function (score, detail) { if (onDone) { try { onDone(score, detail); } catch (e) { console.error(e); } } }) || function () {};
  };
  PX.labTest = { HASH: HASH, hashModel: hashModel, hashOk: hashOk, NET: NET, scanRun: scanRun, SQL: SQL, sqlLogin: sqlLogin,
                 xssAnalyze: xssAnalyze, INV: INV, idorFetch: idorFetch, JWT: JWT, jwtMake: jwtMake, jwtVerify: jwtVerify, sha256hex: sha256hex };
})();
