/* For screenshots of member pages: sign up a fresh account and add one item. Resolves to window.SEED.
   Extend it so every member page has something to show (the app's own main objects). */
(async function () {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  async function until(fn, what, ms) {
    const end = Date.now() + (ms || 30000);
    while (Date.now() < end) { try { const v = fn(); if (v) return v; } catch (e) {} await sleep(150); }
    throw new Error('timed out waiting for: ' + what);
  }
  const $ = (s) => document.querySelector(s), $$ = (s) => Array.from(document.querySelectorAll(s));
  function type(input, value) {
    input.focus(); input.value = value;
    input.dispatchEvent(new Event('input', { bubbles: true })); input.dispatchEvent(new Event('change', { bubbles: true }));
  }
  try {
    if (location.hash !== '#auth/signup') window.UI_READY = false;
    location.hash = '#auth/signup';
    await until(() => window.UI_READY && $$('.au-card input').length >= 3, 'sign-up');
    const inputs = $$('.au-card input[type=text], .au-card input[type=email], .au-card input[type=password]');
    type(inputs[0], 'Alexandria Montgomery-Okonkwo Vandersteenhuyzen'); type(inputs[1], 'shots' + Date.now() + '@example.com'); type(inputs[2], 'Hb-' + Math.random().toString(36).slice(2) + '-Kq7');
    const tick = $('.au-card input[type=checkbox]'); if (tick && !tick.checked) tick.click();
    $$('.anvil-role-btn-block button').find((b) => /Create account/.test(b.textContent)).click();
    await until(() => location.hash === '#home' && window.UI_READY, 'home', 60000);
    // worst-case data: a very long name (above), a plan, one module briefing read
    window.UI_READY = false; location.hash = '#plan';
    await until(() => window.UI_READY && $$('.pl-form .anvil-role-btn-primary button').length, 'plan page');
    $('.pl-form .anvil-role-btn-primary button').click();
    await until(() => $$('.pl-week').length >= 3, 'plan built', 30000);
    window.UI_READY = false; location.hash = '#module/fnd-toolkit';
    await until(() => window.UI_READY && $$('.md-steps .anvil-role-btn button').length, 'module');
    $('.md-steps .anvil-role-btn button').click();
    await sleep(2500);
    // practice: the permission lesson, one finding on a machine, a plan for the office, one alert looked at
    const go = async (h, sel) => { window.UI_READY = false; location.hash = h; await until(() => window.UI_READY && $(sel), h); };
    const idle = () => until(() => !$('.so[aria-busy]'), 'the server');
    const press = async (sel) => { (await until(() => $(sel), sel)).click(); await sleep(60); await idle(); };
    await go('#permission', '[data-f=n0]');
    for (const b of ['n0', 'y1', 'n2', 'y3', 'n4', 'n5']) await press('[data-f=' + b + ']');
    await until(() => $('.so-score a'), 'lesson passed');
    await go('#machines/shares', '[data-f=open]');
    await press('[data-f=open]'); await press('[data-f=row-s1]');
    $('[data-f=sev-s1High]').click(); type($('#so-note-s1'), 'Every stolen password opens the records of every owner.');
    await press('[data-f=rep-s1]');
    await until(() => $('.so-mine li'), 'finding saved');
    await go('#office', '[data-f=m-mfa_mail]');
    for (const m of ['mfa_mail', 'mfa_gate', 'guest', 'copy']) await press('[data-f=m-' + m + ']');
    await go('#shift/a1', '[data-f=look-who]');
    await press('[data-f=look-who]');
    window.UI_READY = false; location.hash = '#home';
    await until(() => window.UI_READY && $('.hm-top h1'), 'home again');
    window.SEED = { home: '#home' };
    return window.SEED;
  } catch (e) {
    return { error: String(e && e.message || e) };
  }
})();
