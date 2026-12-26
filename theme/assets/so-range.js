/* so-range.js: draws the practice exercises (machines, permission lesson, alert desk, office, inbox, logs, stories, route).
   SO.mount(el, view, act) -> { update(view), destroy() }
     view   what the server sent (Range.py). The page never knows more than that: verdicts arrive after the learner has decided.
     act    act(action, dataJson) returns a Promise of the next view as JSON, or "" when the server refused (Python shows why).
   All text goes in through textContent, nothing typed is ever read as HTML, and nothing here contacts any other machine.
   Python wraps it in Components/RangeStage. */
(function () {
  'use strict';
  var SO = window.SO = window.SO || {};
  function h(tag, a) {
    var e = document.createElement(tag), i, k;
    for (k in (a || {})) {
      if (a[k] == null || a[k] === false) continue;
      if (k === 'on') { for (var ev in a.on) e.addEventListener(ev, a.on[ev]); }
      else if (k === 'c') e.className = a.c;
      else if (k === 'value' || k === 'checked') e[k] = a[k];
      else e.setAttribute(k, a[k] === true ? '' : a[k]);
    }
    for (i = 2; i < arguments.length; i++) add(e, arguments[i]);
    return e;
  }
  function add(e, x) {
    if (x == null || x === false) return;
    if (Array.isArray(x)) x.forEach(function (y) { add(e, y); });
    else e.appendChild(typeof x === 'object' ? x : document.createTextNode(String(x)));
  }
  function ic(n) { return h('i', { c: 'ic ic-' + n, 'aria-hidden': 'true' }); }
  function badge(kind, icon, text) { return h('span', { c: 'ui-badge ' + kind }, icon && ic(icon), text); }
  function btn(label, fn, cls, f, icon) { return h('button', { type: 'button', c: 'ui-btn ' + (cls || ''), 'data-f': f, on: { click: fn } }, icon && ic(icon), label); }
  function link(label, href, cls, icon) { return h('a', { c: 'ui-btn ' + (cls || ''), href: href }, icon && ic(icon), label); }
  function save(name, text) {
    var a = h('a', { href: URL.createObjectURL(new Blob([text], { type: 'text/markdown' })), download: name });
    document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000);
  }
  function docButtons(name, text) {
    var said = h('span', { c: 'small muted', role: 'status' });
    return h('div', { c: 'ui-row so-doc' }, btn('Download', function () { save(name, text); }, 'primary', 'dl', 'download'),
      btn('Copy the text', function () { navigator.clipboard.writeText(text).then(function () { said.textContent = 'Copied.'; }, function () { said.textContent = 'Copying is blocked here. Use Download.'; }); }, '', 'cp', 'copy'), said);
  }
  function sources(list) { return h('p', { c: 'small muted so-src' }, 'Sources: ', list.map(function (s, i) { return [i ? ', ' : '', h('a', { href: s[1], target: '_blank', rel: 'noopener' }, s[0])]; })); }
  function meter(label, pct, tone) {
    return h('div', { c: 'so-meter ' + (tone || '') }, h('span', null, label), h('i', { role: 'img', 'aria-label': label + ' ' + pct + ' percent' }, h('b', { style: 'width:' + Math.max(2, Math.min(100, pct)) + '%' })), h('em', null, pct + '%'));
  }
  SO.save = save;

  var draw = {};

  /* ---------------------------------------------------------------- machines */
  draw.machines = function (v, ui, go, re) {
    var STEPS = [['brief', 'Brief'], ['inspect', 'Inspect'], ['repair', 'Repair'], ['done', 'Proof']], at = STEPS.findIndex(function (s) { return s[0] === v.phase; });
    var out = [h('ol', { c: 'so-steps', 'aria-label': 'Steps' }, STEPS.map(function (s, i) { return h('li', { c: i < at ? 'past' : i === at ? 'now' : '', 'aria-current': i === at ? 'step' : null }, s[1]); }))];
    var paper = h('div', { c: 'so-paper' }, h('h3', null, 'Written permission'), h('dl', null, h('dt', null, 'Signed by'), h('dd', null, v.by), h('dt', null, 'When and how'), h('dd', null, v.window),
      h('dt', null, 'In scope'), h('dd', null, h('ul', null, v.inside.map(function (t) { return h('li', null, t); }))), h('dt', null, 'Out of scope'), h('dd', null, h('ul', null, v.outside.map(function (t) { return h('li', null, t); })))),
      h('p', { c: 'small muted' }, 'An invented organisation. Nothing real is contacted.'));
    if (v.phase === 'brief') {
      out.push(h('div', { c: 'so-two' }, h('div', { c: 'so-lead' }, h('p', null, v.brief), h('ol', { c: 'so-plain' }, h('li', null, 'Read the settings and logs, and mark the lines that are a problem. Some odd lines are perfectly fine.'),
        h('li', null, 'For each problem write how serious it is and what could happen.'), h('li', null, 'Repair it. The re-check looks at the holes and at the people who still have to work.')),
        btn('Open the machine', function () { go('open'); }, 'primary lg', 'open', 'arrow')), paper));
      return out;
    }
    if (v.phase === 'inspect') {
      var tab = v.panels.find(function (p) { return p.id === ui.tab; }) || v.panels[0], n = Object.keys(v.flags).length;
      var all = {}; v.panels.forEach(function (p) { p.rows.forEach(function (r) { all[r.id] = r; }); });
      out.push(h('div', { c: 'so-work' },
        h('div', { c: 'so-tabs', role: 'tablist', 'aria-label': 'Parts of the machine' }, v.panels.map(function (p) {
          var marked = p.rows.filter(function (r) { return v.flags[r.id]; }).length;
          return h('button', { type: 'button', role: 'tab', 'aria-selected': p === tab ? 'true' : 'false', 'data-f': 'tab-' + p.id, on: { click: function () { ui.tab = p.id; ui.row = ''; re(); } } }, p.title, marked ? h('em', null, marked) : null);
        })),
        h('div', { c: 'so-screen' }, h('p', { c: 'small' }, tab.intro), tab.rows.map(function (r) {
          var open = ui.row === r.id, f = v.flags[r.id];
          return h('div', { c: 'so-line' + (open ? ' open' : '') + (f ? ' flagged' : '') },
            h('button', { type: 'button', 'aria-expanded': open ? 'true' : 'false', 'data-f': 'row-' + r.id, on: { click: function () { ui.row = open ? '' : r.id; re(); } } }, h('code', null, r.line), f ? badge('accent', 'bookmark', f.sev) : null),
            open ? lineForm(v, ui, go, r, f) : null);
        })),
        h('aside', { c: 'so-side' }, h('h3', null, 'Your findings'), n ? h('ul', { c: 'so-mine' }, Object.keys(v.flags).map(function (k) {
          return h('li', null, h('b', null, v.flags[k].sev), h('span', null, all[k].line), btn('Remove', function () { go('unflag', { row: k }); }, 'sm ghost', 'un-' + k));
        })) : h('p', { c: 'muted small' }, 'None yet. Open a line, read it, decide.'),
        h('p', { c: 'small muted' }, 'This machine has ' + v.count + ' problems. You don\'t have to find them all, and a wrong report costs points.'),
        btn('Hand in my findings', function () { go('hand_in'); }, n ? 'primary' : '', 'hand', 'check'), h('details', null, h('summary', null, 'The written permission'), paper))));
      return out;
    }
    /* repair and done */
    var got = v.found.filter(function (f) { return f.found; }).length;
    if (!ui.conf) { ui.conf = {}; v.settings.forEach(function (s) { ui.conf[s.key] = s.value; }); }
    if (v.phase === 'done') {
      out.push(h('div', { c: 'so-score' }, h('b', null, v.score), h('div', null, h('h3', null, v.score >= 85 ? 'Closed, proven, and people can still work' : 'Closed and proven'),
        h('p', null, got + ' of ' + v.found.length + ' problems found, ' + v.wrong.length + ' wrong reports, first re-check ' + v.first + '% green, ' + v.tries + (v.tries === 1 ? ' try' : ' tries') + '.'))));
      out.push(h('h3', null, 'Your report'), h('pre', { c: 'so-report', tabindex: '0' }, v.report), docButtons('practice-report-' + v.id + '.md', v.report));
    }
    out.push(h('div', { c: 'so-two' },
      h('div', null, h('h3', null, 'What was wrong: you found ' + got + ' of ' + v.found.length), h('div', { c: 'nd-rows so-found' }, v.found.map(function (f) {
        return h('details', { open: v.phase === 'repair' && !f.found ? true : null }, h('summary', null, badge(f.found ? 'good' : 'warn', f.found ? 'check' : 'search', f.found ? 'Found' : 'Missed'), h('b', null, f.title), h('span', { c: 'small muted' }, f.sev)),
          h('p', null, f.why), h('ul', { c: 'so-ev' }, f.rows.map(function (r) { return h('li', null, h('code', null, r)); })), f.my_note ? h('p', { c: 'small' }, h('b', null, 'You wrote (' + f.my_sev + '): '), f.my_note) : null,
          h('p', { c: 'small' }, h('b', null, 'Cause: '), f.cause), h('p', { c: 'small' }, h('b', null, 'Notice it next time: '), f.detect));
      }), v.wrong.map(function (w) { return h('div', null, badge('bad', 'x', w.kind), h('code', null, w.row), h('p', { c: 'small' }, w.why)); }))),
      h('div', null, h('h3', null, 'Repair it'), h('div', { c: 'so-set' }, v.settings.map(function (s, i) {
        var id = 'so-set-' + i;
        return h('label', { 'for': id }, h('span', null, s.label), h('select', { id: id, 'data-f': id, on: { change: function (e) { ui.conf[s.key] = e.target.value; } } }, s.options.map(function (o) { return h('option', { value: o.v, selected: ui.conf[s.key] === o.v }, o.t); })));
      })), btn(v.tries ? 'Run the re-check again' : 'Run the re-check', function () { go('recheck', { conf: ui.conf }); }, 'primary', 'recheck', 'refresh'),
      v.checks.length ? h('div', { c: 'so-checks', role: 'status' }, [['close', 'Is it closed?'], ['work', 'Can people still work?']].map(function (g) {
        return [h('h4', null, g[1]), h('ul', null, v.checks.filter(function (c) { return c.kind === g[0]; }).map(function (c) { return h('li', { c: c.ok ? 'ok' : 'no' }, ic(c.ok ? 'check' : 'x'), h('div', null, h('b', null, c.q), h('span', null, c.text))); }))];
      })) : h('p', { c: 'small muted' }, 'The re-check repeats every test, and also asks whether people can still do their work.'))));
    if (v.phase === 'done') out.push(h('div', { c: 'ui-row' }, link('All practice', '#practice', 'primary', 'arrow'), btn('Start this machine again', function () { ui.conf = null; ui.row = ''; go('restart'); }, 'ghost', 're')));
    return out;
  };
  function lineForm(v, ui, go, r, f) {
    var d = ui.draft[r.id] = ui.draft[r.id] || { sev: f ? f.sev : '', note: f ? f.note : '' }, id = 'so-note-' + r.id;
    return h('div', { c: 'so-form' }, h('p', null, r.detail),
      h('fieldset', { c: 'lab-seg' }, h('legend', null, 'If this is a problem: how serious?'), v.severities.map(function (s) { return h('label', null, h('input', { type: 'radio', name: 'so-sev-' + r.id, value: s, checked: d.sev === s, 'data-f': 'sev-' + r.id + s, on: { change: function () { d.sev = s; } } }), s); })),
      h('label', { c: 'ui-field', 'for': id }, h('span', null, 'What could happen because of it?'), h('textarea', { id: id, rows: 2, maxlength: 600, value: d.note, 'data-f': id, on: { input: function (e) { d.note = e.target.value; } } })),
      h('div', { c: 'ui-row' }, btn(f ? 'Update my finding' : 'Report this line', function () { go('bookmark', { row: r.id, sev: d.sev, note: d.note }, function () { ui.row = ''; }); }, 'primary sm', 'rep-' + r.id, 'bookmark'),
        h('span', { c: 'small muted' }, 'If it is fine, just close it.')));
  }

  /* ---------------------------------------------------------------- permission lesson */
  draw.permission = function (v, ui, go, re) {
    var f = ui.form = ui.form || { owner: '', tester: '', systems: '', allowed: 'Read settings and logs', never: 'Flooding, changing data, looking at private data', from: '', to: '', contact: '' };
    var labels = [['owner', 'Who owns the system and signs', 'Name, role, organisation'], ['tester', 'Who tests', 'Name'], ['systems', 'Which systems', 'Names or addresses, one after another'], ['allowed', 'What is allowed', ''], ['never', 'What is never allowed', ''], ['from', 'From', '1 March, 18:00'], ['to', 'Until', '3 March, 22:00'], ['contact', 'Who to call, day and night', 'Name and phone']];
    function sheet() {
      return ['# Permission to test (practice draft)', '', 'General template for learning. The law differs from country to country. Have a lawyer check a real one.', ''].concat(labels.map(function (l) { return '- **' + l[1] + ':** ' + (f[l[0]] || '____________').replace(/\s+/g, ' '); }),
        ['', 'If something breaks, or private data or signs of a break-in appear: stop, note the time, call the contact.', 'Systems that aren\'t named here are out of scope.', '', 'Date and signature of the owner: ____________________', 'Date and signature of the tester: ____________________', '']).join('\n');
    }
    return [
      h('div', { c: 'so-lesson nd-rows' }, v.lesson.map(function (s) { return h('section', null, h('h3', null, s.t), h('p', null, s.p)); })),
      h('h2', null, 'What the law says, in four places'),
      h('p', { c: 'muted' }, 'General information, read at the sources on ' + v.read_on + '. The law differs from country to country, and this isn\'t legal advice.'),
      h('div', { c: 'nd-rows so-laws' }, v.laws.map(function (l) { return h('div', null, h('b', null, l.place), h('div', null, h('p', null, l.text), h('a', { href: l.url, target: '_blank', rel: 'noopener' }, l.law))); }),
        h('div', null, h('b', null, v.cloud.place), h('div', null, h('p', null, v.cloud.text), h('a', { href: v.cloud.url, target: '_blank', rel: 'noopener' }, 'Amazon Web Services: penetration testing')))),
      h('h2', null, 'May you test it?'), h('p', { c: 'muted' }, 'Six cases. With ' + v.need + ' right the practice machines open.'),
      h('div', { c: 'nd-rows so-cases' }, v.cases.map(function (c) {
        var done = c.mine !== undefined, ok = c.mine === c.right;
        return h('div', null, h('p', null, c.q), done ? h('div', { c: 'so-ans ' + (ok ? 'ok' : 'no') }, badge(ok ? 'good' : 'bad', ok ? 'check' : 'x', (c.right ? 'Yes, you may' : 'No, not yet') + (ok ? '' : '. You said ' + (c.mine ? 'yes' : 'no'))), h('p', null, c.why))
          : h('div', { c: 'ui-row' }, btn('Yes, I may', function () { go('answer', { i: c.i, yes: true }); }, '', 'y' + c.i), btn('No, not yet', function () { go('answer', { i: c.i, yes: false }); }, '', 'n' + c.i)));
      })),
      v.all ? h('div', { c: 'so-score', role: 'status' }, h('b', null, v.right + '/' + v.of), h('div', null, h('h3', null, v.done ? 'The practice machines are open' : 'Not quite: ' + v.need + ' are needed'),
        v.done ? link('Go to the first machine', '#machines/shares', 'primary', 'arrow') : btn('Read the reasons, then try again', function () { go('restart'); }, 'primary', 're', 'refresh'))) : null,
      h('h2', null, 'Try it: write the paper'), h('p', { c: 'muted' }, 'Fill it in for a system you know. It stays in your browser and isn\'t sent anywhere.'),
      h('div', { c: 'so-two' }, h('div', { c: 'so-set' }, labels.map(function (l, i) { return h('label', { 'for': 'so-p' + i }, h('span', null, l[1]), h('input', { type: 'text', id: 'so-p' + i, maxlength: 300, placeholder: l[2], value: f[l[0]], 'data-f': 'so-p' + i, on: { input: function (e) { f[l[0]] = e.target.value; ui.pre.textContent = sheet(); } } })); })),
        h('div', null, ui.pre = h('pre', { c: 'so-report', tabindex: '0' }, sheet()), h('div', { c: 'ui-row so-doc' }, btn('Download', function () { save('permission-to-test.md', sheet()); }, 'primary', 'dl', 'download'))))];
  };

  /* ---------------------------------------------------------------- alert desk */
  draw.shift = function (v, ui, go, re) {
    if (v.done) return debrief(v, ui, go);
    var cur = v.alerts.find(function (a) { return a.id === ui.sel && !a.done; }) || v.alerts.find(function (a) { return !a.done; }), left = v.alerts.filter(function (a) { return !a.done; }).length;
    ui.sel = cur ? cur.id : '';
    var d = ui.draft[ui.sel] = ui.draft[ui.sel] || { why: '', note: '' };
    return [h('div', { c: 'so-clock' }, h('b', { 'aria-label': 'Time' }, v.clock), h('div', null, h('span', null, v.left + ' minutes left'), h('i', null, h('b', { style: 'width:' + (100 * v.left / v.sim) + '%' }))), h('span', { c: 'muted' }, left + ' open'),
        btn('Wait for the next alert', function () { go('wait'); }, '', 'wait', 'clock'), btn('End the shift', function () { if (ui.sure) go('end'); else { ui.sure = true; re(); } }, 'ghost', 'end'), ui.sure ? h('span', { c: 'small', role: 'status' }, 'Open alerts count as missed. Press again to end.') : null),
      h('div', { c: 'so-desk' }, h('ul', { c: 'so-queue', 'aria-label': 'Alerts' }, v.alerts.slice().reverse().map(function (a) {
        return h('li', null, h('button', { type: 'button', c: (cur && a.id === cur.id ? 'on ' : '') + (a.done ? 'gone' : ''), disabled: a.done ? true : null, 'data-f': 'q-' + a.id, on: { click: function () { ui.sel = a.id; re(); } } },
          h('span', { c: 'so-sev s-' + a.sev.toLowerCase() }, a.sev), h('b', null, a.title), h('small', null, a.at + (a.done === 'close' ? ', closed' : a.done ? ', escalated' : ''))));
      })), cur ? h('div', { c: 'so-alert' }, h('h3', null, cur.title), h('code', { c: 'so-raw' }, cur.line),
        h('p', { c: 'small muted' }, 'Each look-up costs a minute.'), h('dl', { c: 'so-looks' }, v.looks.map(function (l) {
          return h('div', null, h('dt', null, l.t), h('dd', null, cur.seen[l.id] || btn('Look up', function () { go('look', { id: cur.id, what: l.id }); }, 'sm', 'look-' + l.id, 'search')));
        })),
        h('fieldset', { c: 'lab-seg' }, h('legend', null, 'Close it as harmless, because'), v.reasons.map(function (r) { return h('label', null, h('input', { type: 'radio', name: 'so-why', checked: d.why === r.id, 'data-f': 'why-' + r.id, on: { change: function () { d.why = r.id; } } }), r.t); })),
        btn('Close (1 minute)', function () { go('close', { id: cur.id, why: d.why }); }, '', 'close', 'check'),
        h('label', { c: 'ui-field', 'for': 'so-esc' }, h('span', null, 'Or escalate: what did you see, and why does it worry you?'), h('textarea', { id: 'so-esc', rows: 2, maxlength: 400, value: d.note, 'data-f': 'so-esc', on: { input: function (e) { d.note = e.target.value; } } })),
        btn('Escalate (2 minutes)', function () { go('escalate', { id: cur.id, note: d.note }); }, 'primary', 'esc', 'alert')) : h('div', { c: 'so-alert so-quiet' }, h('h3', null, 'Nothing open'), h('p', null, 'Wait for the next alert, or use the time to think about which ones belong together.')))];
  };
  var RES = { caught: ['good', 'check', 'Real, escalated'], closed: ['bad', 'x', 'Real, but closed'], open: ['warn', 'clock', 'Left open'], right: ['good', 'check', 'Harmless, right reason'], reason: ['brand', 'check', 'Harmless, other reason'], 'false': ['warn', 'alert', 'Harmless, escalated'] };
  function debrief(v, ui, go) {
    var d = v.debrief;
    return [h('div', { c: 'so-score', role: 'status' }, h('b', null, d.score), h('div', null, h('h3', null, d.caught === d.real ? 'You caught everything that was real' : 'You caught ' + d.caught + ' of ' + d.real + ' real alerts'),
        h('p', null, d.calm_ok + ' of ' + d.calm + ' harmless ones closed, ' + d['false'] + ' false alarms, ' + d.open + ' left open' + (d.wait !== null ? ', ' + d.wait + ' minutes from arrival to escalation on average' : '') + '.'))),
      d.chains.map(function (c) { return h('div', { c: 'so-chain' }, h('h3', null, c.title), h('p', null, c.story), h('p', { c: 'small' }, c.caught_at === 1 ? 'You stopped it at the first sign.' : c.caught_at ? 'You stopped it at sign ' + c.caught_at + ' of ' + c.of + '.' : 'It went through. Look for what the three lines have in common: a person, a computer or an address.')); }),
      h('h3', null, 'Every alert, with the answer'), h('div', { c: 'nd-rows so-deb' }, d.rows.map(function (r) {
        var x = RES[r.real && r.result === 'open' ? 'open' : r.result];
        return h('details', null, h('summary', null, badge(x[0], x[1], x[2] + (r.result === 'open' && r.real ? ', and real' : '')), h('b', null, r.title), h('small', { c: 'muted' }, r.at)), h('code', { c: 'so-raw' }, r.line), h('p', null, r.why), r.said ? h('p', { c: 'small' }, h('b', null, 'You said: '), r.said, ' (' + r.looked + ' looked up)') : null);
      })), h('div', { c: 'ui-row' }, link('All practice', '#practice', 'primary', 'arrow'), btn('Take this shift again', function () { ui.sel = ''; ui.sure = false; ui.draft = {}; go('restart'); }, 'ghost', 're'))];
  }

  /* ---------------------------------------------------------------- office */
  draw.office = function (v, ui, go, re) {
    var plan = v.plan;
    function flip(id, on) { go('set', { plan: on ? plan.concat([id]) : plan.filter(function (p) { return p !== id; }) }); }
    return [h('div', { c: 'so-sums', role: 'status' }, h('div', { c: v.cost > v.budget ? 'over' : '' }, h('b', null, v.cost.toLocaleString('en-US')), h('span', null, 'of ' + v.budget.toLocaleString('en-US') + ' euros')), h('div', { c: v.hours > v.budget_hours ? 'over' : '' }, h('b', null, v.hours), h('span', null, 'of ' + v.budget_hours + ' hours')),
        h('div', null, h('b', null, v.open), h('span', null, 'of 8 rooms still reached')), h('div', null, h('b', null, v.days), h('span', null, v.days === 1 ? 'day to recover' : 'days to recover'))),
      h('p', { c: 'so-way' }, h('b', null, 'The easiest way in: '), v.way_text.join(', then ') + '.'),
      h('div', { c: 'so-two so-office' }, h('div', null, h('h3', null, 'Choose what to do'), h('div', { c: 'nd-rows so-meas' }, v.measures.map(function (m) {
        return h('label', { c: m.on ? 'on' : '' }, h('input', { type: 'checkbox', checked: m.on, 'data-f': 'm-' + m.id, on: { change: function (e) { flip(m.id, e.target.checked); } } }), h('span', null, h('b', null, m.label), h('small', null, m.text)), h('em', null, (m.cost ? m.cost.toLocaleString('en-US') + ' €' : 'free') + ', ' + m.hours + ' h'));
      }))), h('div', { c: 'so-rooms' }, h('h3', null, 'How easily an intruder gets there'), v.rooms.map(function (r) { return meter(r.name, r.pct, r.open ? 'hot' : 'cool'); }), h('p', { c: 'small muted' }, 'Orange rooms count as reached (10% or more). A simplified model with invented prices and chances: it shows which doors matter, not the risk of a real office.'),
        v.hint ? h('p', { c: 'so-hint', role: 'status' }, ic('bulb'), ' Worth most right now: ', h('b', null, v.hint.label), '.') : btn('Which one helps most now?', function () { go('hint'); }, 'sm', 'hint', 'bulb'),
        h('div', { c: 'ui-row' }, btn(v.done ? 'Score this plan again' : 'This is my plan', function () { go('finish'); }, 'primary', 'fin', 'check'), plan.length ? btn('Clear', function () { go('set', { plan: [] }); }, 'ghost', 'clr') : null),
        v.done ? h('div', { c: 'so-chain', role: 'status' }, h('p', null, 'Your plan leaves ' + v.left + '% of the risk in this model. The best plan inside the budget leaves ' + v.best + '%.'), docButtons('hardening-plan.md', v.report)) : null))];
  };

  /* ---------------------------------------------------------------- inbox */
  var PART = { from: 'From', subject: 'Subject', link: 'Button', file: 'Attachment' };
  draw.inbox = function (v, ui, go, re) {
    var m = v.messages.find(function (x) { return x.id === ui.sel; }) || v.messages.find(function (x) { return !x.done; }) || v.messages[0], marks = ui.draft[m.id] = ui.draft[m.id] || [];
    ui.sel = m.id;
    var next = v.messages.find(function (x) { return !x.done; }), clue = {}; (m.clues || []).forEach(function (c) { clue[c.k] = c.t; });
    return [v.done ? h('div', { c: 'so-score', role: 'status' }, h('b', null, v.right + '/' + v.of), h('div', null, h('h3', null, v.missed ? v.missed + (v.missed === 1 ? ' bad message' : ' bad messages') + ' got through' : 'Nothing bad got through'), h('p', null, v['false'] + ' ordinary messages reported, ' + v.clues + ' of ' + v.clues_of + ' clues marked. '), h('div', { c: 'ui-row' }, link(v.ref === 'morning' ? 'Afternoon mail' : 'All practice', v.ref === 'morning' ? '#inbox/afternoon' : '#practice', 'primary', 'arrow'), btn('Again', function () { ui.sel = ''; ui.draft = {}; go('restart'); }, 'ghost', 're')))) : null,
      h('p', { c: 'so-you' }, v.you),
      h('div', { c: 'so-desk' }, h('ul', { c: 'so-queue', 'aria-label': 'Messages' }, v.messages.map(function (x) {
        return h('li', null, h('button', { type: 'button', c: x === m ? 'on' : '', 'data-f': 'q-' + x.id, on: { click: function () { ui.sel = x.id; re(); } } }, h('b', null, x.name), h('span', null, x.subject), x.done ? h('small', null, x.right ? 'Right call' : 'Wrong call') : null));
      })), h('div', { c: 'so-alert' }, h('p', { c: 'small muted' }, m.done ? 'The parts that decide it are marked.' : 'Mark the parts that make you suspicious, then decide.'),
        h('div', { c: 'so-mail' }, m.parts.map(function (p) {
          var on = m.done ? m.marks.indexOf(p.k) >= 0 : marks.indexOf(p.k) >= 0;
          var body = [h('small', null, PART[p.k] || ''), h('span', null, p.t)];
          return m.done ? h('div', { c: 'so-part ' + p.k.replace(/\d/, '') + (clue[p.k] ? ' clue' : '') }, body, clue[p.k] ? h('em', null, (on ? 'You marked it. ' : 'Missed. ') + clue[p.k]) : null)
            : h('button', { type: 'button', c: 'so-part ' + p.k.replace(/\d/, '') + (on ? ' on' : ''), 'aria-pressed': on ? 'true' : 'false', 'data-f': 'p-' + p.k, on: { click: function () { if (on) marks.splice(marks.indexOf(p.k), 1); else marks.push(p.k); re(); } } }, body);
        })),
        m.done ? h('div', { c: 'so-ans ' + (m.right ? 'ok' : 'no'), role: 'status' }, badge(m.right ? 'good' : 'bad', m.right ? 'check' : 'x', m.bad ? 'This one belongs to IT' : 'Simply mail'), h('p', null, m.lesson), next ? btn('Next message', function () { ui.sel = next.id; re(); }, 'primary', 'next', 'arrow') : null)
          : h('div', { c: 'ui-row' }, btn('Report to IT', function () { go('decide', { id: m.id, bad: true, marks: marks }); }, 'primary', 'bad', 'bookmark'), btn('It is fine', function () { go('decide', { id: m.id, bad: false, marks: marks }); }, '', 'fine', 'check'))))];
  };

  /* ---------------------------------------------------------------- log drill */
  draw.logs = function (v, ui, go, re) {
    var done = v.pick !== null, ok = v.pick === v.right;
    if (!done && !ui.t0) ui.t0 = Date.now();
    if (done && ui.t0) { ui.took = Math.round((Date.now() - ui.t0) / 1000); ui.t0 = 0; }
    ui.timer = !done && h('span', { c: 'muted' }, '');
    return [h('pre', { c: 'so-log', tabindex: '0', 'aria-label': 'Log' }, v.lines.map(function (l, i) { return h('span', { c: done && v.key.indexOf(i) >= 0 ? 'key' : '' }, l + '\n'); })),
      h('h2', null, v.q), h('div', { c: 'so-opts' }, v.options.map(function (o) {
        return h('button', { type: 'button', c: done ? (o.i === v.right ? 'ok' : o.i === v.pick ? 'no' : '') : '', disabled: done ? true : null, 'data-f': 'o' + o.i, on: { click: function () { go('pick', { i: o.i }); } } }, o.t);
      })), done ? h('div', { c: 'so-ans ' + (ok ? 'ok' : 'no'), role: 'status' }, badge(ok ? 'good' : 'bad', ok ? 'check' : 'x', ok ? 'Right' : 'Not this time'), h('p', null, v.why), h('p', null, h('b', null, 'Then: '), v.then), ui.took ? h('p', { c: 'small muted' }, 'You took ' + ui.took + ' seconds.') : null,
        h('div', { c: 'ui-row' }, link('Next drill', '#logs/' + v.next, 'primary', 'arrow'), link('All practice', '#practice', 'ghost'), btn('Again', function () { go('restart'); }, 'ghost', 're'))) : h('p', { c: 'small' }, 'Two minutes is a good pace. Nothing happens when they are over. ', ui.timer),
      sources([v.source])];
  };

  /* ---------------------------------------------------------------- close it and prove it (after a lab) */
  draw.prove = function (v, ui, go, re) {
    if (!ui.fx) ui.fx = v.fixes.filter(function (f) { return f.on; }).map(function (f) { return f.id; });
    return [h('div', { c: 'so-two' }, h('div', null, h('h3', null, 'Which repairs do you order?'), h('div', { c: 'nd-rows so-meas' }, v.fixes.map(function (f) {
        var on = ui.fx.indexOf(f.id) >= 0;
        return h('label', { c: on ? 'on' : '' }, h('input', { type: 'checkbox', checked: on, 'data-f': 'x-' + f.id, on: { change: function (e) { if (e.target.checked) ui.fx.push(f.id); else ui.fx.splice(ui.fx.indexOf(f.id), 1); re(); } } }), h('span', null, h('b', null, f.label), f.text ? h('small', null, f.text) : null));
      })), btn(v.tries ? 'Repeat the tests' : 'Repair and repeat the tests', function () { go('recheck', { fixes: ui.fx }); }, 'primary', 'recheck', 'refresh')),
      h('div', { c: 'so-checks', role: 'status' }, h('h3', null, 'The proof'), v.checks.length ? h('ul', null, v.checks.map(function (c) { return h('li', { c: c.ok ? 'ok' : 'no' }, ic(c.ok ? 'check' : 'x'), h('div', null, h('small', { c: 'muted' }, c.kind), h('b', null, c.q), h('span', null, c.text))); }))
        : h('p', { c: 'muted' }, 'A repair is finished when the same test fails, a variation fails too, normal use still works, and you would hear about the next try.'),
        v.done ? [h('h3', null, 'Your retest note'), h('pre', { c: 'so-report', tabindex: '0' }, v.note), docButtons('retest-' + v.id + '.md', v.note)] : null))];
  };

  /* ---------------------------------------------------------------- breach story */
  draw.stories = function (v, ui, go, re) {
    var done = v.pick !== null;
    return [h('ol', { c: 'so-time' }, v.steps.map(function (s, i) { return h('li', null, h('b', null, s.when), h('p', null, s.what), done ? v.stops.map(function (t, k) { return t.at === i ? h('div', { c: 'so-stop' + (v.pick === k ? ' mine' : '') }, h('b', null, t.what + (v.pick === k ? ' (your choice)' : '')), h('p', null, v.effects[k])) : null; }) : null); })),
      done ? h('div', { c: 'so-chain', role: 'status' }, h('h3', null, 'Something to do today'), h('p', null, v.today)) : h('div', null, h('h2', null, 'Where would you have stopped it?'), h('p', { c: 'muted' }, 'Choose one. There is no single right answer.'), h('div', { c: 'so-opts' }, v.stops.map(function (t, k) { return h('button', { type: 'button', 'data-f': 's' + k, on: { click: function () { go('pick', { i: k }); } } }, t.what); }))),
      sources(v.sources), h('p', { c: 'small muted' }, 'Told from public reports, read on ' + v.read_on + '.'), done ? h('div', { c: 'ui-row' }, link('All stories', '#stories', 'primary', 'book')) : null];
  };

  /* ---------------------------------------------------------------- interview route */
  draw.route = function (v, ui, go, re) {
    var have = v.tasks.filter(function (t) { return t.on; }).map(function (t) { return t.id; });
    return [h('p', { c: 'so-you' }, v.fact), h('h2', null, 'What do you do today?'), h('div', { c: 'so-ticks' }, v.tasks.map(function (t) {
        return h('label', { c: t.on ? 'on' : '' }, h('input', { type: 'checkbox', checked: t.on, 'data-f': 't-' + t.id, on: { change: function (e) { go('have', { ids: e.target.checked ? have.concat([t.id]) : have.filter(function (x) { return x !== t.id; }) }); } } }), t['do']);
      })), have.length ? [h('h2', null, 'Where that already counts'), h('div', { c: 'so-match' }, v.match.map(function (m) { return h('div', null, meter(m.role, Math.round(100 * m.have / m.of), 'cool'), m.missing.length ? h('p', { c: 'small muted' }, 'Would add to it: ' + m.missing.join('; ') + '.') : null); })), h('p', { c: 'small muted' }, 'The share of matching tasks in this list. It doesn\'t predict whether you get a job.'),
        h('h2', null, 'Your stories'), h('p', { c: 'muted' }, 'Write your own example first. Then the outline of a good answer appears. Three examples complete the route.'),
        h('div', { c: 'nd-rows so-cards' }, v.cards.map(function (c) {
          var id = 'so-n-' + c.id; if (ui.draft[c.id] === undefined) ui.draft[c.id] = c.note;
          return h('section', null, h('div', null, h('h3', null, c.name), h('p', { c: 'small muted' }, c['do'] + '.'), h('p', null, h('b', null, 'Proof to make: '), c.proof), h('a', { href: '#' + c.link }, 'Practise it here')),
            h('div', null, h('label', { c: 'ui-field', 'for': id }, h('span', null, c.q), h('textarea', { id: id, rows: 4, maxlength: 1200, value: ui.draft[c.id], 'data-f': id, on: { input: function (e) { ui.draft[c.id] = e.target.value; } } })), btn(c.note ? 'Save again' : 'Save and compare', function () { go('note', { id: c.id, note: ui.draft[c.id] }); }, 'sm primary', 'sv-' + c.id, 'check'),
              c.outline ? h('ul', { c: 'so-ev' }, c.outline.map(function (o) { return h('li', null, o); })) : null));
        }))] : h('p', { c: 'muted' }, 'Tick at least one line.'),
      v.sheet ? h('div', null, h('h2', null, 'Your evidence sheet'), h('pre', { c: 'so-report', tabindex: '0' }, v.sheet), docButtons('security-evidence.md', v.sheet)) : null, sources(v.sources)];
  };

  /* the staff kit's papers: "# " and "## " lines become headings, everything else stays text */
  SO.docs = function (el, docs, cards) {
    el.textContent = '';
    docs.forEach(function (d) {
      var page = h('article', { c: 'so-sheet' }), list = null;
      d.text.split('\n').forEach(function (l) {
        var m = /^(#+|-) (.*)$/.exec(l);
        if (m && m[1] === '-') { if (!list) { list = h('ul'); page.appendChild(list); } list.appendChild(h('li', null, m[2])); return; }
        list = null;
        if (m) page.appendChild(h(m[1].length === 1 ? 'h3' : 'h4', null, m[2])); else if (l.trim()) page.appendChild(h('p', null, l));
      });
      el.appendChild(page);
      if (d.id === 'plan') el.appendChild(h('div', { c: 'so-paper-cards' }, cards.map(function (c) {
        return h('article', { c: 'so-card' }, h('small', null, 'Card ' + c.n), c.parts.map(function (p) { return h('p', null, PART[p.k] ? h('b', null, PART[p.k] + ': ') : null, p.t); }));
      })));
    });
  };

  SO.mount = function (el, view, act) {
    var ui = { draft: {} }, dead = false, busy = false, tick = 0, root = h('div', { c: 'so so-' + view.kind });
    el.textContent = ''; el.appendChild(root);
    function re() {
      var a = document.activeElement, f = a && root.contains(a) && a.getAttribute('data-f'), y = window.scrollY;
      root.textContent = ''; add(root, draw[view.kind](view, ui, go, re));
      if (f) { var n = root.querySelector('[data-f="' + (window.CSS && CSS.escape ? CSS.escape(f) : f) + '"]'); if (n && !n.disabled) n.focus({ preventScroll: true }); }
      window.scrollTo(0, y);
    }
    function go(action, data, then) {
      if (busy || dead) return; busy = true; root.setAttribute('aria-busy', 'true');
      var was = view.phase || !!view.done;
      Promise.resolve(act(action, JSON.stringify(data || {}))).then(function (r) {
        busy = false; root.removeAttribute('aria-busy');
        if (dead) return;
        if (!r) return re();
        view = JSON.parse(r); if (then) then(); re();
        if ((view.phase || !!view.done) !== was) { var top = el.getBoundingClientRect().top; if (top < 0) window.scrollTo(0, Math.max(0, window.scrollY + top - 90)); }
      }, function (e) { busy = false; root.removeAttribute('aria-busy'); console.warn(e); re(); });
    }
    re();
    tick = setInterval(function () {
      if (!ui.timer || !ui.t0) return;
      var s = Math.round((Date.now() - ui.t0) / 1000); ui.timer.textContent = Math.floor(s / 60) + ':' + ('0' + s % 60).slice(-2);
    }, 1000);
    return { update: function (v) { view = v; ui = { draft: {} }; re(); }, destroy: function () { dead = true; clearInterval(tick); el.textContent = ''; } };
  };
})();
