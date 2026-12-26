/* so-office.js: the 3D office of Marlowe & Finch. Rooms, doors and an intruder who walks the easiest way that is left.
   SO.office(el, state, onPick) -> { set(state), destroy() }     state = range_office.result(): rooms, doors, way
   Every colour and position follows the computed state: orange = an intruder gets there, blue = closed. The same facts stand next to
   the scene in words (el's .nd-still and the page), so nothing is only in the picture. Uses ND.stage (nd-stage.js). */
(function () {
  'use strict';
  var SO = window.SO = window.SO || {};
  var AT = { street: [-6.6, 0.2], mail: [-3.2, -2.9], gate: [-3.2, 0], wifi: [-3.2, 2.9], desks: [0.5, -1.5], files: [0.5, 2], money: [4.2, -2.9], admin: [4.2, 0], backup: [4.2, 2.9] };
  var SIZE = { mail: [2.1, 1.9], gate: [2.1, 1.7], wifi: [2.1, 1.9], desks: [2.9, 2.9], files: [2.9, 2.2], money: [2.1, 1.9], admin: [2.1, 1.7], backup: [2.1, 1.9] };
  var NAME = { street: 'Outside', mail: 'Mail', gate: 'Remote access', wifi: 'Wi-Fi', desks: 'Desks', files: 'Files', money: 'Payments', admin: 'Admin', backup: 'Backups' };

  SO.office = function (el, state, onPick) {
    if (!window.ND || !el) return null;
    var H = null, live = null, dead = false;
    function build(ctx) {
      var T = ctx.THREE, S = ctx.scene, C = {}, tint = [], doors = {}, tiles = {}, group = new T.Group(), labels = [], walker, trail, wayPts = [], wayLen = 0, u = 0, cur = null, paths = {};
      S.add(group);
      ctx.renderer.shadowMap.enabled = !ctx.small; ctx.renderer.shadowMap.type = T.PCFSoftShadowMap;
      function palette() {
        C.floor = ctx.color('--c-surface-2', '#1e2530'); C.wall = ctx.color('--c-line', '#2a313c'); C.ink = ctx.color('--c-ink', '#e6e8e3'); C.muted = ctx.color('--c-muted', '#a9b0ba');
        C.hot = ctx.color('--c-accent', '#ff6b3d'); C.cool = ctx.color('--c-brand', '#3d8bfd'); C.ground = ctx.color('--c-surface', '#161b22');
        C.dark = C.ground.r + C.ground.g + C.ground.b < 1.2;
        if (C.dark) { C.wall.offsetHSL(0, 0, .12); C.floor.offsetHSL(0, 0, .04); }
      }
      palette();
      function mat(role, o) { var m = new T.MeshStandardMaterial(Object.assign({ roughness: .75, metalness: .05 }, o || {})); m.color.copy(C[role]); tint.push([m, role]); return m; }
      var M = { floor: mat('floor'), wall: mat('wall'), ground: mat('ground'), muted: mat('muted'), ink: mat('ink'), glass: mat('muted', { transparent: true, opacity: .28, roughness: .2 }) };
      function box(w, h, d, x, y, z, m, p) { var b = new T.Mesh(new T.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = h > .06; b.receiveShadow = true; (p || group).add(b); return b; }
      var hemi = new T.HemisphereLight(0xffffff, 0x223344, C.dark ? 1.5 : 2.1), sun = new T.DirectionalLight(0xffffff, C.dark ? 2.2 : 2.4);
      sun.position.set(-5, 11, 7); sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024); sun.shadow.radius = 4; sun.shadow.bias = -.0006;
      Object.assign(sun.shadow.camera, { left: -10, right: 9, top: 8, bottom: -8, near: 1, far: 30 }); S.add(hemi, sun);
      /* ground: pavement outside, the office slab with outer walls cut low */
      box(2.6, .12, 9.4, -6.4, -.06, 0, M.ground); box(11, .24, 9.4, .55, -.12, 0, M.ground);
      box(11, .75, .12, .55, .37, -4.64, M.wall); box(.12, .75, 9.4, 6.05, .37, 0, M.wall); box(11, .3, .12, .55, .15, 4.64, M.wall);
      box(.12, .75, 2.4, -4.95, .37, -3.5, M.wall); box(.12, .75, 1.6, -4.95, .37, -1.45 + .1, M.wall); box(.12, .75, 1.2, -4.95, .37, 1.45, M.wall); box(.12, .75, .9, -4.95, .37, 4.25, M.wall);
      Object.keys(SIZE).forEach(function (k) {
        var p = AT[k], s = SIZE[k], m = new T.MeshStandardMaterial({ roughness: .7 }), t = box(s[0], .07, s[1], p[0], .05, p[1], m);
        t.userData.room = k; ctx.pickables.push(t); tiles[k] = { mesh: t, mat: m };
        box(s[0], .5, .06, p[0], .3, p[1] - s[1] / 2, M.glass); box(.06, .5, s[1] * .42, p[0] + s[0] / 2, .3, p[1] - s[1] * .29, M.glass);
      });
      props();
      /* ways between rooms and a door on each */
      var post = new T.InstancedMesh(new T.BoxGeometry(.07, .74, .07), M.ink, state.doors.length * 2), lint = new T.InstancedMesh(new T.BoxGeometry(.66, .07, .07), M.ink, state.doors.length), o = new T.Object3D();
      state.doors.forEach(function (d, i) {
        var a = AT[d.a], b = AT[d.b], dx = b[0] - a[0], dz = b[1] - a[1], L = Math.hypot(dx, dz), ang = Math.atan2(dx, dz), f = d.a === 'street' ? .56 : .5, x = a[0] + dx * f, z = a[1] + dz * f;
        var lm = new T.MeshStandardMaterial({ roughness: .6 }), strip = new T.Mesh(new T.PlaneGeometry(.13, L), lm); strip.rotation.set(-Math.PI / 2, 0, ang, 'YXZ'); strip.position.set(a[0] + dx / 2, .1 + i * .0015, a[1] + dz / 2); strip.receiveShadow = true; group.add(strip);
        var hinge = new T.Group(), dm = new T.MeshStandardMaterial({ roughness: .5 }), leaf = new T.Mesh(new T.BoxGeometry(.56, .62, .045), dm);
        leaf.position.set(.28, .33, 0); leaf.castShadow = true; hinge.add(leaf);
        var c = Math.cos(ang), s = Math.sin(ang); hinge.position.set(x - c * .28, .06, z + s * .28); hinge.rotation.y = ang; group.add(hinge);
        [-1, 1].forEach(function (e, k) { o.position.set(x + c * .32 * e, .43, z - s * .32 * e); o.rotation.set(0, ang, 0); o.updateMatrix(); post.setMatrixAt(i * 2 + k, o.matrix); });
        o.position.set(x, .8, z); o.rotation.set(0, ang, 0); o.updateMatrix(); lint.setMatrixAt(i, o.matrix);
        doors[d.a + '>' + d.b] = { hinge: hinge, base: ang, leaf: dm, strip: lm, open: d.open ? 1 : 0, to: 0 };
      });
      post.castShadow = lint.castShadow = true; group.add(post, lint);
      /* the intruder: a plain figure, always orange */
      walker = new T.Group(); var wm = mat('hot', { roughness: .4 }), body = new T.Mesh(new T.CapsuleGeometry(.17, .38, 4, 12), wm), head = new T.Mesh(new T.SphereGeometry(.15, 16, 12), wm);
      body.position.y = .45; head.position.y = .93; body.castShadow = head.castShadow = true; walker.add(body, head); group.add(walker);
      Object.keys(AT).forEach(label);

      function props() {
        function at(k, fn) { var p = AT[k]; fn(p[0], p[1]); }
        at('desks', function (x, z) {   // instanced: ten desks with screens
          var n = 8, dk = new T.InstancedMesh(new T.BoxGeometry(.52, .05, .3), M.muted, n), leg = new T.InstancedMesh(new T.BoxGeometry(.46, .24, .04), M.wall, n), sc = new T.InstancedMesh(new T.BoxGeometry(.3, .2, .02), M.ink, n), o = new T.Object3D();
          for (var i = 0; i < n; i++) { var px = x - .95 + (i % 4) * .63, pz = z - .95 + Math.floor(i / 4) * .62; o.position.set(px, .35, pz); o.updateMatrix(); dk.setMatrixAt(i, o.matrix); o.position.y = .21; o.updateMatrix(); leg.setMatrixAt(i, o.matrix); o.position.set(px, .49, pz - .06); o.updateMatrix(); sc.setMatrixAt(i, o.matrix); }
          [dk, leg, sc].forEach(function (m) { m.castShadow = true; group.add(m); });
        });
        at('files', function (x, z) { [0, 1, 2].forEach(function (i) { box(.42, .95, .42, x - .95 + i * .48, .56, z - .72, M.ink); box(.32, .04, .02, x - .95 + i * .48, .78, z - .5, M.muted); box(.32, .04, .02, x - .95 + i * .48, .6, z - .5, M.muted); }); });
        at('mail', function (x, z) { box(.9, .55, .05, x - .3, .55, z - .7, M.ink); box(.08, .25, .08, x - .3, .2, z - .7, M.muted); });
        at('gate', function (x, z) { box(.5, .34, .5, x - .6, .25, z - .45, M.ink); box(.04, .5, .04, x - .45, .62, z - .45, M.muted); });
        at('wifi', function (x, z) { box(.06, .85, .06, x - .6, .5, z - .6, M.ink); [.2, .33, .46].forEach(function (r) { var g = new T.Mesh(new T.TorusGeometry(r, .02, 6, 24, Math.PI / 2), M.muted); g.position.set(x - .6, .92, z - .6); g.rotation.z = Math.PI / 4; group.add(g); }); });
        at('admin', function (x, z) { box(.85, .06, .42, x + .3, .42, z - .5, M.ink); box(.7, .3, .04, x + .3, .2, z - .5, M.muted); box(.4, .28, .03, x + .3, .62, z - .58, M.ink); });
        at('backup', function (x, z) { box(.8, .8, .6, x + .4, .48, z - .5, M.ink); var w = new T.Mesh(new T.TorusGeometry(.15, .035, 8, 20), M.muted); w.position.set(x + .4, .5, z - .18); group.add(w); });
        at('money', function (x, z) { [0, 1, 2].forEach(function (i) { var c = new T.Mesh(new T.CylinderGeometry(.17, .17, .1 + i * .12, 20), M.muted); c.position.set(x + .05 + i * .36, .14 + i * .06, z - .55); c.castShadow = true; group.add(c); }); });
        box(.08, 1.9, .08, -7.4, .95, -3.6, M.muted); box(.5, .06, .12, -7.2, 1.9, -3.6, M.muted);   // street lamp
      }
      function label(k) {
        var c = document.createElement('canvas'), g = c.getContext('2d'); c.width = 512; c.height = 112;
        var t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4;
        var s = new T.Sprite(new T.SpriteMaterial({ map: t, transparent: true, depthTest: false })), w = ctx.small ? 3.1 : 2.45;
        s.scale.set(w, w * 112 / 512, 1); s.position.set(AT[k][0], k === 'street' ? 1.55 : .42, AT[k][1] + (SIZE[k] ? SIZE[k][1] / 2 - .02 : 0)); s.renderOrder = 5; group.add(s);
        labels.push({ k: k, paint: function (hot) {
          g.clearRect(0, 0, 512, 112); g.font = '600 54px "IBM Plex Sans", system-ui, sans-serif'; var tw = Math.min(480, g.measureText(NAME[k]).width);
          g.fillStyle = '#' + C.ground.getHexString(T.SRGBColorSpace); g.beginPath(); g.roundRect(256 - tw / 2 - 22, 14, tw + 44, 84, 12); g.fill();
          g.lineWidth = 5; g.strokeStyle = '#' + (hot ? C.hot : C.cool).getHexString(T.SRGBColorSpace); g.stroke();
          g.fillStyle = '#' + C.ink.getHexString(T.SRGBColorSpace); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(NAME[k], 256, 58, 480); t.needsUpdate = true;
        } });
      }
      function set(st, now) {
        cur = st; var hot = { street: true };
        st.rooms.forEach(function (r) {
          hot[r.id] = r.open; var t = tiles[r.id]; t.to = C.floor.clone().lerp(r.open ? C.hot : C.cool, r.open ? .35 + .5 * Math.min(1, r.pct / 60) : .3); if (now) t.mat.color.copy(t.to);
        });
        st.doors.forEach(function (d) { var x = doors[d.a + '>' + d.b]; x.to = d.open ? 1 : 0; x.col = d.open ? C.hot : C.cool; if (now) { x.open = x.to; x.leaf.color.copy(x.col); } x.strip.color.copy(d.open ? C.hot : C.wall); });
        labels.forEach(function (l) { l.paint(!!hot[l.k]); });
        wayPts = st.way.map(function (k) { return new T.Vector3(AT[k][0], .06, AT[k][1] + (k === 'street' ? 0 : .3)); }); wayLen = 0;
        for (var i = 1; i < wayPts.length; i++) wayLen += wayPts[i].distanceTo(wayPts[i - 1]);
        u = Math.min(u, wayLen); if (now && (ctx.still || !u)) u = ctx.still ? wayLen : 0;
        if (trail) { group.remove(trail); trail.geometry.dispose(); trail.material.dispose(); trail = null; }
        if (wayPts.length > 1) {
          var cp = new T.CurvePath(); for (i = 1; i < wayPts.length; i++) cp.add(new T.LineCurve3(wayPts[i - 1].clone().setY(.17), wayPts[i].clone().setY(.17)));
          trail = new T.Mesh(new T.TubeGeometry(cp, 90, .055, 6), new T.MeshBasicMaterial({ color: C.hot })); group.add(trail);
        }
        pose();
      }
      function pose() {
        for (var k in doors) { var d = doors[k]; d.hinge.rotation.y = d.base - d.open * 1.75; }
        if (!wayPts.length) return;
        var left = Math.max(0, Math.min(u, wayLen)), i = 1, a = wayPts[0], p = a.clone();
        for (; i < wayPts.length; i++) { var L = wayPts[i].distanceTo(a); if (left <= L) { p.copy(a).lerp(wayPts[i], left / L); break; } left -= L; a = wayPts[i]; p.copy(a); }
        walker.position.copy(p);
      }
      set(state, true);
      var mo = new MutationObserver(retint); mo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
      var mq = matchMedia('(prefers-color-scheme: dark)'); if (mq.addEventListener) mq.addEventListener('change', retint);
      function retint() { palette(); tint.forEach(function (x) { x[0].color.copy(C[x[1]]); }); hemi.intensity = C.dark ? 1.5 : 2.1; sun.intensity = C.dark ? 2.2 : 2.4; set(cur, true); if (H) H.redraw(); }
      live = function (st) { set(st, ctx.still); if (H) H.redraw(); };
      return {
        frame: function (t, dt) {
          if (ctx.still) return;
          u += dt * 1.5; if (u > wayLen + 2.6) u = 0;   // walks the way, waits, starts again
          for (var k in doors) { var d = doors[k]; d.open += (d.to - d.open) * Math.min(1, dt * 5); d.leaf.color.lerp(d.col, Math.min(1, dt * 5)); }
          for (k in tiles) tiles[k].mat.color.lerp(tiles[k].to, Math.min(1, dt * 5));
          group.rotation.y = Math.sin(t * .18) * .04; pose();
        },
        pick: function (m) { if (m.userData.room && onPick) onPick(m.userData.room); },
        resize: function (w, h) {
          // stand back until the whole office fits into the free part of the picture (--so-left: the share kept clear for text)
          var cam = ctx.camera, f = parseFloat(getComputedStyle(el).getPropertyValue('--so-left')) || 0, d = 18, b, v = new T.Vector3(), narrow = w / h < 1.25;
          cam.clearViewOffset();
          for (; d < 90; d += 1.2) {
            cam.position.set(-d * (narrow ? .2 : .34), d * .64, d * .68); cam.lookAt(-.3, 0, 0); cam.updateMatrixWorld(); b = [9, -9, 9, -9];
            [[-7.7, 0, -4.7], [-7.7, 0, 4.7], [6.1, 0, 4.7], [6.1, .8, -4.7], [-5, .8, -4.7], [6.1, 0, -4.7]].forEach(function (p) { v.fromArray(p).project(cam); b[0] = Math.min(b[0], v.x); b[1] = Math.max(b[1], v.x); b[2] = Math.min(b[2], v.y); b[3] = Math.max(b[3], v.y); });
            if ((b[1] - b[0]) / 2 < (1 - f) * .95 && (b[3] - b[2]) / 2 < .92) break;
          }
          cam.setViewOffset(w, h, ((b[0] + b[1]) / 2 - f) / 2 * w, -(b[2] + b[3]) / 4 * h, w, h);
        },
        dispose: function () { mo.disconnect(); if (mq.removeEventListener) mq.removeEventListener('change', retint); }
      };
    }
    H = window.ND.stage(el, { build: build, fov: 20, camera: [-2.4, 11, 10], look: [-.6, 0, .25] });
    return { set: function (st) { if (dead) return; state = st; if (live) live(st); }, destroy: function () { dead = true; if (H) H.dispose(); } };
  };
})();
