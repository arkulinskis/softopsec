/* px-kit.js: SoftOpSec's drawing engines (the parts Python is too slow or clumsy for). window.PX:
     PX.today()                the browser's local date, YYYY-MM-DD (streaks and due dates follow the member's day)
     PX.fmtDate(iso, style)    'short' (6 Nov 2026), 'long' (6 November 2026), 'month', 'time'
     PX.weekday(day)           'M', 'T', ...
     PX.verifyUrl(code)        the public verification address of a credential
     PX.seal(size, label)      the verification stamp (SVG string): a hexagon with the SoftOpSec mark
     PX.ring(pct, size, label) a progress ring (SVG string)
     PX.confetti()             a short burst of paper squares (skipped under reduced motion)
     PX.cert(c)                the 1000x707 certificate; c = {holder, credential, code, issued, status, demo, modules, track}
     PX.fitCert(wrap)          scale a certificate to its wrapper; returns a cleanup function
     PX.fig(name, opts)        a line diagram (SVG string) for a module or program (FIGS below). Colours come from CSS
                               variables, so it themes itself.
     PX.attackmap(el)          the landing hero: a fictional breach replayed step by step, then each step defended
     PX.radar(rows, opts)      the Threat Sense Check radar (SVG string): one spoke per program, weak spokes in orange
   Python reaches these through client_code/px.py and the Certificate / Seal / Ring / Hero / AttackMap components. */
(function () {
  'use strict';
  var PX = window.PX = window.PX || {};
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function reduced() { return !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches); }

  PX.today = function () {
    var d = new Date();
    return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  };
  PX.fmtDate = function (iso, style) {
    if (!iso) return '';
    var d = iso.length <= 10 ? new Date(iso + 'T12:00:00') : new Date(iso);
    if (isNaN(d.getTime())) return '';
    if (style === 'time') return d.toLocaleString(undefined, { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
    var opts = style === 'long' ? { day: 'numeric', month: 'long', year: 'numeric' }
      : style === 'month' ? { month: 'long', year: 'numeric' } : { day: 'numeric', month: 'short', year: 'numeric' };
    return d.toLocaleDateString(undefined, opts);
  };
  PX.weekday = function (day) { return 'SMTWTFS'[new Date(day + 'T12:00:00').getDay()]; };
  PX.verifyUrl = function (code) { return location.origin + location.pathname + '#verify/' + encodeURIComponent(code); };

  /* ---------------------------------------------------------------- the stamp */
  PX.seal = function (size, label) {
    var s = size || 120, id = 'sl' + Math.random().toString(36).slice(2, 7);
    var hex = function (r) {
      var p = [];
      for (var i = 0; i < 6; i++) { var a = Math.PI / 6 + i * Math.PI / 3; p.push((50 + r * Math.cos(a)).toFixed(2) + ',' + (50 + r * Math.sin(a)).toFixed(2)); }
      return p.join(' ');
    };
    return '<svg class="px-seal" width="' + s + '" height="' + s + '" viewBox="0 0 100 100" role="img" aria-label="SoftOpSec verification stamp">' +
      '<defs><path id="' + id + '" d="M50 50m-33 0a33 33 0 1 1 66 0a33 33 0 1 1-66 0"/></defs>' +
      '<polygon points="' + hex(48) + '" fill="var(--seal-bg, #0b6e6e)"/>' +
      '<polygon points="' + hex(43.5) + '" fill="none" stroke="var(--seal-ink, #fff)" stroke-width=".9" opacity=".75"/>' +
      '<text font-family="JetBrains Mono, ui-monospace, monospace" font-weight="700" font-size="6.4" letter-spacing="1.2" fill="var(--seal-ink, #fff)"><textPath href="#' + id + '" startOffset="0">' +
      esc(label || 'SOFTOPSEC · VERIFIED · SIGNED ·') + '</textPath></text>' +
      '<g fill="var(--seal-ink, #fff)"><rect x="36" y="36" width="28" height="5.6" rx="2.8"/><rect x="40.2" y="45" width="19.6" height="5.6" rx="2.8"/>' +
      '<rect x="44.4" y="54" width="11.2" height="5.6" rx="2.8"/></g>' +
      '<circle cx="59" cy="62" r="4.2" fill="var(--seal-accent, #b8741a)" stroke="var(--seal-bg, #0b6e6e)" stroke-width="1.6"/></svg>';
  };

  PX.ring = function (pct, size, label) {
    var s = size || 64, r = s / 2 - 5, c = 2 * Math.PI * r, p = Math.max(0, Math.min(100, pct || 0));
    return '<span class="px-ring" style="width:' + s + 'px;height:' + s + 'px" role="img" aria-label="' + p + '% complete"><svg width="' + s + '" height="' + s + '" aria-hidden="true">' +
      '<circle cx="' + s / 2 + '" cy="' + s / 2 + '" r="' + r + '" fill="none" stroke="var(--c-surface-2)" stroke-width="5"/>' +
      '<circle cx="' + s / 2 + '" cy="' + s / 2 + '" r="' + r + '" fill="none" stroke="var(--c-brand)" stroke-width="5" stroke-linecap="round" stroke-dasharray="' + (c * p / 100).toFixed(1) + ' ' + c.toFixed(1) + '" transform="rotate(-90 ' + s / 2 + ' ' + s / 2 + ')"/></svg>' +
      '<b aria-hidden="true">' + esc(label != null && label !== '' ? label : p + '%') + '</b></span>';
  };

  PX.confetti = function () {
    if (reduced()) return;
    var box = document.createElement('div'); box.className = 'px-confetti'; box.setAttribute('aria-hidden', 'true');
    var cols = ['#0b6e6e', '#3fc1b5', '#0d2326', '#b8741a', '#e8a54b'];
    for (var i = 0; i < 64; i++) {
      var p = document.createElement('i');
      p.style.left = Math.random() * 100 + 'vw';
      p.style.background = cols[i % cols.length];
      p.style.animationDuration = (1.6 + Math.random() * 1.6) + 's';
      p.style.animationDelay = (Math.random() * .35) + 's';
      p.style.transform = 'rotate(' + Math.random() * 180 + 'deg)';
      box.appendChild(p);
    }
    document.body.appendChild(box);
    setTimeout(function () { box.remove(); }, 3800);
  };

  /* ---------------------------------------------------------------- diagrams */
  /* A diagram spec: nodes [id, x, y, w, label, kind] on a 400x225 grid, edges [from, to, dashed?].
     kind: '' (plain box), 'b' (brand: the good move), 'a' (accent: the risk, the gate, the signature), 'g' (ghost: context/data) */
  /* Generic diagrams. Every module and program has its own, written next to its content (FIGS in
     server_code/content_*.py) and built into window.SOS_FIGS by tools/build_figs.py; those are merged in below. */
  var FIGS = {
    director: { cap: 'Recon, find the weakness, prove it safely, report, fix', n: [
      ['r', 10, 30, 110, 'recon', 'g'], ['s', 145, 30, 110, 'scan + map', ''], ['w', 280, 30, 110, 'weakness', 'a'],
      ['p', 280, 140, 110, 'safe proof', ''], ['t', 145, 140, 110, 'report', 'b'], ['f', 10, 140, 110, 'fix + retest', 'b']],
      e: [['r', 's'], ['s', 'w'], ['w', 'p'], ['p', 't'], ['t', 'f'], ['f', 'r', 1]] },
    judgement: { cap: 'Solid move or red flag: the same action, judged by its risk', n: [
      ['c', 10, 100, 100, 'the action', 'g'], ['g', 150, 40, 110, 'solid move', 'b'], ['x', 150, 160, 110, 'red flag', 'a'],
      ['w', 290, 100, 100, 'the why', '']],
      e: [['c', 'g'], ['c', 'x'], ['g', 'w'], ['x', 'w']] },
    strategy: { cap: 'Defense in depth: every layer buys time to detect', n: [
      ['u', 10, 100, 100, 'identity', 'b'], ['n', 150, 30, 110, 'network', ''], ['h', 150, 100, 110, 'host', ''],
      ['a', 150, 170, 110, 'application', ''], ['d', 295, 100, 95, 'data', 'a']],
      e: [['u', 'n'], ['u', 'h'], ['u', 'a'], ['n', 'd'], ['h', 'd'], ['a', 'd']] },
    influence: { cap: 'Four phases, one engagement, one verdict', n: [
      ['s', 10, 30, 110, 'recon', 'b'], ['t', 145, 30, 110, 'foothold', ''], ['r', 280, 30, 110, 'escalation', 'a'],
      ['e', 280, 140, 110, 'the report', ''], ['v', 145, 140, 110, 'verdict', 'b'], ['d', 10, 140, 110, 'debrief', 'g']],
      e: [['s', 't'], ['t', 'r'], ['r', 'e'], ['e', 'v'], ['v', 'd']] },
    metrics: { cap: 'Fix what attackers exploit, not what scores highest', n: [
      ['a', 10, 40, 110, 'CVSS score', 'g'], ['b', 10, 150, 110, 'scanner count', 'g'], ['e', 160, 40, 110, 'exploited now', 'b'],
      ['f', 160, 150, 110, 'exposed asset', 'b'], ['o', 300, 95, 90, 'fix first', 'a']],
      e: [['a', 'e', 1], ['b', 'f', 1], ['e', 'o'], ['f', 'o']] },
    casefile: { cap: 'Initial access, what failed, what it cost, the lesson', n: [
      ['h', 10, 100, 100, 'way in', 'a'], ['g', 150, 40, 110, 'what failed', ''], ['c', 150, 160, 110, 'the cost', 'g'],
      ['l', 290, 100, 100, 'the lesson', 'b']],
      e: [['h', 'g'], ['h', 'c'], ['g', 'l'], ['c', 'l', 1]] },
    library: { cap: 'Primary sources, checked, sorted by program', n: [
      ['b', 10, 40, 90, 'books', 'g'], ['p', 10, 110, 90, 'labs', 'g'], ['t', 10, 180, 90, 'standards', 'g'],
      ['l', 160, 110, 90, 'library', 'b'], ['m', 300, 110, 90, 'modules', 'a']],
      e: [['b', 'l'], ['p', 'l'], ['t', 'l'], ['l', 'm']] },
    studio: { cap: 'A finding a busy client can act on', n: [
      ['t', 10, 20, 110, 'clear title', 'b'], ['s', 10, 100, 110, 'evidence', ''], ['o', 10, 180, 110, 'impact', ''],
      ['a', 150, 100, 100, 'severity', 'a'], ['i', 285, 60, 105, 'the fix', 'b'], ['f', 285, 140, 105, 'a retest', 'g']],
      e: [['t', 'a'], ['s', 'a'], ['o', 'a'], ['a', 'i'], ['i', 'f']] },
    riskplan: { cap: 'An incident runbook: owners, steps, deadlines', n: [
      ['r', 10, 100, 100, 'detection', 'a'], ['d', 150, 30, 110, 'contain', 'b'], ['l', 150, 100, 110, 'eradicate', ''],
      ['a', 150, 170, 110, 'recover', 'g'], ['s', 295, 100, 95, 'lessons', 'b']],
      e: [['r', 'd'], ['d', 'l'], ['l', 'a'], ['a', 's'], ['r', 's', 1]] },
    hash: { cap: 'Slow, salted hashes make every guess expensive', n: [
      ['p', 10, 40, 110, 'password', 'g'], ['s', 10, 150, 110, 'unique salt', 'b'], ['h', 160, 95, 100, 'slow hash', 'b'],
      ['d', 295, 40, 95, 'stolen table', 'a'], ['g', 295, 150, 95, 'GPU rig', 'a']],
      e: [['p', 'h'], ['s', 'h'], ['h', 'd'], ['g', 'd', 1]] },
    scan: { cap: 'Discover, enumerate, identify: inside the scope', n: [
      ['s', 10, 30, 110, 'scope', 'g'], ['d', 145, 30, 110, 'live hosts', ''], ['p', 280, 30, 110, 'open ports', ''],
      ['v', 280, 140, 110, 'versions', 'b'], ['f', 145, 140, 110, 'odd service', 'a'], ['n', 10, 140, 110, 'notes', 'g']],
      e: [['s', 'd'], ['d', 'p'], ['p', 'v'], ['v', 'f'], ['f', 'n']] },
    sqli: { cap: 'Input glued into SQL becomes code; parameters keep it data', n: [
      ['i', 10, 100, 90, 'user input', 'g'], ['c', 135, 40, 120, 'string concat', 'a'], ['p', 135, 160, 120, 'bound params', 'b'],
      ['q', 290, 40, 100, 'query rewritten', 'a'], ['d', 290, 160, 100, 'data only', 'b']],
      e: [['i', 'c'], ['i', 'p'], ['c', 'q'], ['p', 'd']] },
    xss: { cap: 'Stored input, rendered raw, runs in the next visitor', n: [
      ['a', 10, 30, 110, 'comment saved', 'g'], ['r', 145, 30, 110, 'raw output', 'a'], ['v', 280, 30, 110, 'victim browser', 'a'],
      ['e', 145, 140, 110, 'encoding', 'b'], ['c', 280, 140, 110, 'CSP', 'b']],
      e: [['a', 'r'], ['r', 'v'], ['a', 'e'], ['e', 'v', 1], ['c', 'v', 1]] },
    idor: { cap: 'Check ownership on the server, for every object', n: [
      ['u', 10, 100, 100, 'request id', 'g'], ['n', 150, 40, 110, 'no check', 'a'], ['o', 150, 160, 110, 'owner check', 'b'],
      ['l', 295, 40, 95, 'data leak', 'a'], ['f', 295, 160, 95, '404', 'b']],
      e: [['u', 'n'], ['u', 'o'], ['n', 'l'], ['o', 'f']] },
    jwt: { cap: 'Decode is not verify: pin the algorithm, guard the key', n: [
      ['h', 10, 30, 100, 'header', 'g'], ['c', 10, 100, 100, 'claims', 'g'], ['s', 10, 170, 100, 'signature', ''],
      ['v', 160, 100, 100, 'verify', 'b'], ['a', 295, 40, 95, 'alg none', 'a'], ['k', 295, 160, 95, 'weak key', 'a']],
      e: [['h', 'v'], ['c', 'v'], ['s', 'v'], ['a', 'v', 1], ['k', 'v', 1]] },
  };
  if (window.SOS_FIGS) { for (var fk in window.SOS_FIGS) { if (Object.prototype.hasOwnProperty.call(window.SOS_FIGS, fk)) FIGS[fk] = window.SOS_FIGS[fk]; } }
  function renderFig(spec, opts) {
    opts = opts || {};
    var H = 26, byId = {}, out = '';
    spec.n.forEach(function (n) { byId[n[0]] = n; });
    var mid = function (n) { return [n[1] + n[3] / 2, n[2] + H / 2]; };
    var aid = 'ar' + Math.random().toString(36).slice(2, 7);
    out += '<defs><marker id="' + aid + '" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 8 4 0 8z" fill="var(--fig-line)"/></marker></defs>';
    spec.e.forEach(function (e) {
      var a = byId[e[0]], b = byId[e[1]];
      if (!a || !b) return;
      var p = mid(a), q = mid(b), x1, y1, x2, y2;
      if (Math.abs(q[0] - p[0]) > Math.abs(q[1] - p[1]) * 1.2) {
        x1 = p[0] < q[0] ? a[1] + a[3] : a[1]; y1 = p[1]; x2 = p[0] < q[0] ? b[1] : b[1] + b[3]; y2 = q[1];
      } else {
        x1 = p[0]; y1 = p[1] < q[1] ? a[2] + H : a[2]; x2 = q[0]; y2 = p[1] < q[1] ? b[2] : b[2] + H;
      }
      var cx = (x1 + x2) / 2;
      var d = Math.abs(y2 - y1) < 2 || Math.abs(x2 - x1) < 2 ? 'M' + x1 + ' ' + y1 + 'L' + x2 + ' ' + y2
        : (Math.abs(x2 - x1) > Math.abs(y2 - y1) ? 'M' + x1 + ' ' + y1 + 'C' + cx + ' ' + y1 + ' ' + cx + ' ' + y2 + ' ' + x2 + ' ' + y2
          : 'M' + x1 + ' ' + y1 + 'C' + x1 + ' ' + (y1 + y2) / 2 + ' ' + x2 + ' ' + (y1 + y2) / 2 + ' ' + x2 + ' ' + y2);
      out += '<path class="fe" d="' + d + '" fill="none" stroke="var(--fig-line)" stroke-width="1.3"' + (e[2] ? ' stroke-dasharray="4 3"' : '') + ' marker-end="url(#' + aid + ')"/>';
    });
    spec.n.forEach(function (n) {
      var k = n[5] || '';
      out += '<g class="fn' + (k ? ' k-' + k : '') + '"><rect x="' + n[1] + '" y="' + n[2] + '" width="' + n[3] + '" height="' + H + '" rx="5"/>' +
        '<text x="' + (n[1] + n[3] / 2) + '" y="' + (n[2] + 17) + '" text-anchor="middle">' + esc(n[4]) + '</text></g>';
    });
    var title = opts.title || spec.cap;
    return '<svg class="px-fig" viewBox="0 0 400 225" role="img" aria-label="' + esc(title) + '">' + out + '</svg>';
  }
  PX.fig = function (name, opts) { return renderFig(FIGS[name] || FIGS.director, opts); };
  PX.figCaption = function (name) { return (FIGS[name] || FIGS.director).cap; };

  /* ---------------------------------------------------------------- the landing hero: the attack path replay */
  /* A fictional company's network. The attacker's path lights up one step at a time (recon, foothold, escalation,
     lateral movement, exfiltration), then every step flips to the defense that stops it. Each step links to the
     module that teaches it. Reduced motion: the finished, defended map with a fade. */
  var NODES = [   // [id, x, y, label, sub]
    ['net', 54, 150, 'Internet', 'attacker'], ['web', 196, 70, 'Web app', 'shop.example'], ['vpn', 196, 230, 'VPN', 'remote access'],
    ['fs', 340, 150, 'File server', 'Windows'], ['dc', 484, 70, 'Domain', 'controller'], ['db', 484, 230, 'Database', 'customer data']];
  var LINKS = [['net', 'web'], ['net', 'vpn'], ['web', 'fs'], ['vpn', 'fs'], ['fs', 'dc'], ['fs', 'db'], ['dc', 'db']];
  var PATH = [    // [from, to, attack, defense, module]
    ['net', 'web', 'Recon finds a forgotten admin page', 'Asset inventory and external scans', 'rec-scan'],
    ['net', 'web', 'SQL injection in the login form', 'Parameterized queries', 'web-sqli'],
    ['web', 'fs', 'A reused admin password opens the file server', 'Unique passwords and MFA everywhere', 'wsa-auth'],
    ['fs', 'dc', 'Kerberoasting cracks a service account', 'Long managed service account passwords', 'net-ad'],
    ['dc', 'db', 'Bulk export of customer records', 'Alerts on unusual data transfers', 'dfn-detect']];
  PX.attackmap = function (el) {
    if (!el) return function () {};
    var timers = [], byId = {};
    NODES.forEach(function (n) { byId[n[0]] = n; });
    var svg = '<svg class="am-map" viewBox="0 0 560 300" role="img" aria-label="A fictional company network: internet, web app, VPN, file server, domain controller and database">';
    LINKS.forEach(function (l) {
      var a = byId[l[0]], b = byId[l[1]];
      svg += '<line class="am-ln" data-l="' + l[0] + '-' + l[1] + '" x1="' + a[1] + '" y1="' + a[2] + '" x2="' + b[1] + '" y2="' + b[2] + '"/>';
    });
    NODES.forEach(function (n) {
      svg += '<g class="am-nd" data-n="' + n[0] + '"><rect x="' + (n[1] - 50) + '" y="' + (n[2] - 22) + '" width="100" height="44" rx="6"/>' +
        '<text class="t" x="' + n[1] + '" y="' + (n[2] - 3) + '" text-anchor="middle">' + esc(n[3]) + '</text>' +
        '<text class="s" x="' + n[1] + '" y="' + (n[2] + 13) + '" text-anchor="middle">' + esc(n[4]) + '</text></g>';
    });
    svg += '</svg>';
    var list = PATH.map(function (p, i) {
      return '<li class="am-st" data-i="' + i + '"><a href="#module/' + p[4] + '"><span class="n">0' + (i + 1) + '</span>' +
        '<span class="atk">' + esc(p[2]) + '</span><span class="def">' + esc(p[3]) + '</span></a></li>';
    }).join('');
    el.innerHTML = '<div class="am"><div class="am-top"><span class="am-title">Incident replay: Halden Logistics <small>(fictional)</small></span>' +
      '<span class="am-phase" data-r="phase" aria-live="polite">Attack</span></div>' + svg +
      '<ol class="am-steps">' + list + '</ol>' +
      '<div class="am-foot"><span class="am-cap">Five steps from the internet to the customer database. Each one is a module in this course.</span>' +
      '<button type="button" class="ui-btn btn-ghost btn-sm" data-r="replay">Replay</button></div></div>';
    var root = el.querySelector('.am'), phase = el.querySelector('[data-r=phase]');
    function q(sel) { return root.querySelectorAll(sel); }
    function lineFor(p) { return root.querySelector('[data-l="' + p[0] + '-' + p[1] + '"]') || root.querySelector('[data-l="' + p[1] + '-' + p[0] + '"]'); }
    function reset() {
      timers.forEach(clearTimeout); timers = [];
      root.className = 'am';
      Array.prototype.forEach.call(q('.hit, .safe, .on'), function (x) { x.classList.remove('hit', 'safe', 'on'); });
      phase.textContent = 'Attack';
    }
    function attackStep(i) {
      var p = PATH[i], ln = lineFor(p);
      if (ln) ln.classList.add('hit');
      root.querySelector('[data-n="' + p[1] + '"]').classList.add('hit');
      root.querySelector('[data-n="' + p[0] + '"]').classList.add('hit');
      q('.am-st')[i].classList.add('on');
    }
    function defendStep(i) {
      var p = PATH[i], ln = lineFor(p);
      if (ln) { ln.classList.remove('hit'); ln.classList.add('safe'); }
      root.querySelector('[data-n="' + p[1] + '"]').classList.add('safe');
      q('.am-st')[i].classList.add('safe');
    }
    function finished() {
      PATH.forEach(function (p, i) { attackStep(i); defendStep(i); });
      root.querySelector('[data-n="net"]').classList.remove('hit');
      phase.textContent = 'Defended';
      root.classList.add('done');
    }
    function play() {
      reset();
      if (reduced()) { finished(); root.classList.add('calm'); return; }
      var t = 500;
      PATH.forEach(function (p, i) { timers.push(setTimeout(function () { attackStep(i); }, t)); t += 900; });
      timers.push(setTimeout(function () { phase.textContent = 'Defend'; root.classList.add('defend'); }, t)); t += 700;
      PATH.forEach(function (p, i) { timers.push(setTimeout(function () { defendStep(i); }, t)); t += 520; });
      timers.push(setTimeout(finished, t));
    }
    var btn = el.querySelector('[data-r=replay]');
    btn.addEventListener('click', play);
    play();
    return function () { timers.forEach(clearTimeout); btn.removeEventListener('click', play); };
  };

  /* ---------------------------------------------------------------- the certificate */
  PX.cert = function (c) {
    var arch = c.track === 'fellow';
    var issued = c.issued ? new Date(c.issued).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' }) : '';
    var mods = c.modules || [];
    var grid = '';
    for (var y = 40; y < 707; y += 40) grid += '<line x1="0" y1="' + y + '" x2="1000" y2="' + y + '"/>';
    return '<div class="px-cert' + (arch ? ' arch' : '') + '" data-cert>' +
      '<svg class="grid" viewBox="0 0 1000 707" aria-hidden="true"><g>' + grid + '</g></svg>' +
      '<div class="frame"></div>' +
      (c.demo ? '<div class="sample">SAMPLE RECORD</div>' : '') +
      '<div class="inner">' +
      '<div class="top"><div class="mark">' + PX.seal(64) + '</div><div><div class="inst">SOFTOPSEC</div><div class="sub">' +
      (arch ? 'PROFESSIONAL CREDENTIAL' : 'PROGRAM CERTIFICATE') + ' · VERIFIED RECORD</div></div>' +
      '<div class="docno">DOC. ' + esc(c.code) + '</div></div>' +
      '<div class="certify">This certifies that</div>' +
      '<div class="holder">' + esc(c.holder) + '</div>' +
      '<div class="has">' + (arch ? 'holds the Security Foundations certificate and five specialist certificates, and is recognised as' :
        'completed every module, drill and challenge of the program and passed its final examination for the') + '</div>' +
      '<div class="cred">' + esc(c.credential) + '</div>' +
      (mods.length ? '<div class="mods">' + mods.map(function (m, i) { return '<span><b>' + String(i + 1).padStart(2, '0') + '</b> ' + esc(m) + '</span>'; }).join('') + '</div>' : '') +
      '<div class="bottom"><div class="cell"><span>ISSUED</span><b>' + esc(issued) + '</b></div>' +
      '<div class="cell"><span>CREDENTIAL ID</span><b>' + esc(c.code) + '</b></div>' +
      '<div class="cell"><span>VERIFY</span><b>SoftOpSec register, #verify</b></div>' +
      '<div class="stampbox">' + PX.seal(110) + '</div></div>' +
      '</div>' + (c.status === 'revoked' ? '<div class="stamp">REVOKED</div>' : '') + '</div>';
  };
  PX.fitCert = function (wrap) {
    function fit() {
      var cert = wrap.querySelector('[data-cert]');
      if (!cert) return;
      var w = wrap.clientWidth || 1000, s = Math.min(1, w / 1000);
      cert.style.transform = 'scale(' + s + ')';
      wrap.style.height = Math.ceil(707 * s) + 'px';
    }
    fit();
    var ro = window.ResizeObserver ? new ResizeObserver(fit) : null;
    if (ro) ro.observe(wrap);
    window.addEventListener('resize', fit);
    setTimeout(fit, 60);
    return function () { window.removeEventListener('resize', fit); if (ro) ro.disconnect(); };
  };
  /* ---------------------------------------------------------------- the readiness radar (#check) */
  // PX.radar(rows, opts) -> SVG string. rows = [{code, title, score, of}] (one spoke each, clockwise from the top).
  // Full spokes are teal; any spoke short of full is a weak area and is drawn in brass. Themes itself (CSS vars).
  PX.radar = function (rows, opts) {
    rows = rows || []; opts = opts || {};
    var n = rows.length || 1, W = 340, H = 290, cx = W / 2, cy = H / 2 + 2, R = 96;
    var pt = function (i, f) {
      var a = -Math.PI / 2 + i * 2 * Math.PI / n;
      return [cx + Math.cos(a) * R * f, cy + Math.sin(a) * R * f];
    };
    var ring = function (f) {
      var p = [];
      for (var i = 0; i < n; i++) p.push(pt(i, f).map(function (v) { return v.toFixed(1); }).join(','));
      return '<polygon points="' + p.join(' ') + '" fill="none" stroke="var(--c-line)" stroke-width="1"/>';
    };
    var s = '<svg class="px-radar-svg" viewBox="0 0 ' + W + ' ' + H + '" width="100%" role="img" aria-label="' +
      esc(opts.label || ('Readiness by program: ' + rows.map(function (r) { return r.title + ' ' + r.score + ' of ' + r.of; }).join(', '))) + '">';
    s += ring(1) + ring(0.5);
    for (var i = 0; i < n; i++) {
      var e = pt(i, 1);
      s += '<line x1="' + cx + '" y1="' + cy + '" x2="' + e[0].toFixed(1) + '" y2="' + e[1].toFixed(1) + '" stroke="var(--c-line)" stroke-width="1"/>';
    }
    var poly = [];
    rows.forEach(function (r, i) { poly.push(pt(i, Math.max(0.06, (r.score || 0) / (r.of || 1))).map(function (v) { return v.toFixed(1); }).join(',')); });
    var anim = reduced() ? '' : ' class="px-radar-shape"';
    s += '<polygon' + anim + ' points="' + poly.join(' ') + '" fill="color-mix(in srgb, var(--c-brand) 16%, transparent)" stroke="var(--c-brand)" stroke-width="2" stroke-linejoin="round"/>';
    rows.forEach(function (r, i) {
      var weak = (r.score || 0) < (r.of || 1), p = pt(i, Math.max(0.06, (r.score || 0) / (r.of || 1))), l = pt(i, 1.18);
      s += '<circle cx="' + p[0].toFixed(1) + '" cy="' + p[1].toFixed(1) + '" r="' + (weak ? 5.5 : 4.5) + '" fill="' + (weak ? 'var(--c-accent)' : 'var(--c-brand)') + '" stroke="var(--c-surface)" stroke-width="2"/>';
      var anchor = Math.abs(l[0] - cx) < 8 ? 'middle' : (l[0] > cx ? 'start' : 'end');
      s += '<text x="' + l[0].toFixed(1) + '" y="' + (l[1] + 4).toFixed(1) + '" text-anchor="' + anchor + '" font-family="JetBrains Mono, ui-monospace, monospace" font-size="12" font-weight="700" fill="' +
        (weak ? 'var(--c-accent-text)' : 'var(--c-muted)') + '">' + esc(r.code) + ' ' + (r.score || 0) + '/' + (r.of || 1) + '</text>';
    });
    return s + '</svg>';
  };
  /* ---------------------------------------------------------------- the Watch section: YouTube loads only after a press */
  if (!window.__ytFilm) {
    window.__ytFilm = true;
    document.addEventListener('click', function (e) {
      var b = e.target && e.target.closest ? e.target.closest('[data-yt-film]') : null;
      if (!b) return;
      var f = document.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + b.getAttribute('data-yt-film') + '?autoplay=1&rel=0&playsinline=1';
      f.title = b.getAttribute('data-yt-title') || 'Video';
      f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
      f.allowFullscreen = true;
      f.referrerPolicy = 'strict-origin-when-cross-origin';
      b.parentNode.replaceChild(f, b);
    });
  }
})();
