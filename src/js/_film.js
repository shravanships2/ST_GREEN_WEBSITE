
  /* ---------------- the film: one shot, played by the scroll ----------------
     The camera flies from the structure to its front pillar, a Pre-GI pillar slides in beside it, then the weather of some years goes over
     both. The page knows where the camera stood for each picture, lines the two nearest up on the pillar and blends them, so the move is
     smooth however slowly the finger goes. When the finger stops the picture lives on: the rain keeps falling, the clouds keep drifting. */
  var film = (function () {
    var box = el('film'); if (!box) return null;
    var cv = box.querySelector('canvas'), g = cv.getContext('2d', { alpha: false });
    var M = {{FILM}}, N = M.cam.length, F = M.fly, K = M.h / M.w, DIR = 'img/pillar/', pos = 0, queued = 0, W = 0, H = 0;
    var tags = Array.prototype.slice.call(box.querySelectorAll('.fl-n')), tagW = [[0, 0], [0, 0]], boxW = 0, boxH = 0;      // the two names, their size, and the box they stand in
    var guest = null, come = 0, still = { b: 0, y: 0 }, resting = 0, seen = false;      // the second pillar and how far it has come; the picture on the page that the film starts from
    var reel = Reel(function (i) { return DIR + pad(i, 3) + '.webp'; }, N, { home: 'story', part: 'film', near: 9, keep: 16, order: order, got: again, fail: function () { box.classList.add('is-still'); } }), pic = reel.pic;
    function order(slow) {                        // the flight before the rest
      var out = [], had = {};
      function add(a, b, s) { for (var i = a; i < b; i += s) if (!had[i]) { had[i] = 1; out.push(i); } }
      add(F - 1, F + 1, 1); add(N - 1, N, 1); add(0, N, 16); add(0, F, 4); add(0, N, 8); add(0, F, 2); add(0, N, 4);
      if (!slow) { add(0, F, 1); add(0, N, 2); add(0, N, 1); }
      return out;
    }
    function first() {                            // its opening picture and the second pillar come early, so the place is never empty
      if (guest) return;
      reel.one(0); guest = new Image(); guest.decoding = 'async'; guest.onload = function () { guest.ok = true; again(pos); }; guest.src = DIR + 'pre-gi.webp';
    }
    function load() { first(); reel.load(); }
    function again(i) { if (W && Math.abs(i - pos) < 17 && !queued) queued = requestAnimationFrame(function () { queued = 0; paint(); }); }

    // ---- drawing. L: how wide the full picture stands on the canvas now, and how far below the middle
    var L = { b: 0, y: 0 }, eye = [1, 0, 0];
    function X(u) { return W / 2 + (u - eye[1]) * eye[0] * L.b; }
    function Y(v) { return H / 2 + L.y + (v - eye[2]) * eye[0] * L.b; }
    function put(c, im, m, alpha) { var w = L.b * eye[0] / m[0], h = w * K; c.globalAlpha = alpha; c.drawImage(im, X(m[1]) - w / 2, Y(m[2]) - h / 2, w, h); }
    function paint() {
      if (!W) return;
      var i = Math.min(Math.floor(pos), N - 1), f = pos - i, p = reel.pair(pos); if (!p) return;
      var a = p[0], b = p[1], c0 = M.cam[i], c1 = M.cam[Math.min(i + 1, N - 1)], z = Math.exp(lerp(Math.log(c0[0]), Math.log(c1[0]), f)); eye = [z, lerp(c0[1], c1[1], f), lerp(c0[2], c1[2], f)];
      if (i < F - 1) { eye[1] = M.eye[0] - lerp((M.eye[0] - c0[1]) * c0[0], (M.eye[0] - c1[1]) * c1[0], f) / z; eye[2] = M.eye[1] - lerp((M.eye[1] - c0[2]) * c0[0], (M.eye[1] - c1[2]) * c1[0], f) / z; }      // in flight the pillar glides, whatever the zoom
      // it starts exactly on the picture that stands on the page, and grows from there to fill its own place
      var m = still.b ? soft(0, 7, pos) : 1, bw = Math.max(W, H / K), low = -(1 - H / (bw * K)) * (0.45 - (Math.max(1, z) - 1) * 0.97) * bw * K;
      L.b = Math.exp(lerp(Math.log(still.b || bw), Math.log(bw), m)); L.y = lerp(still.y, low, m);
      g.globalAlpha = 1; g.fillStyle = 'rgb(242,239,229)'; g.fillRect(0, 0, W, H);      // the page's ivory as the picture format gives it back
      put(g, pic[a], M.cam[a], 1);
      if (come > 0 && pos >= F - 1.01 && pos < F && guest && guest.ok) {      // the second pillar, on its way or in its place
        var q = M.guest, s = eye[0] * L.b; g.globalAlpha = 1; g.drawImage(guest, X(q[0] - (1 - come) * M.from), Y(q[1]), q[2] * s, q[3] * s);
      }
      if (b !== a) {
        var k = p[2];
        if (M.cut.some(function (c) { return i >= c[0] && i < c[1]; })) k = k < 0.5 ? 0 : 1;      // while the circles open and close: one picture at a time, or their rings show twice
        else if (b < F && p[3]) k = soft(0.28, 0.72, k);                                         // in flight each picture stands clear for a moment
        if (k > 0.02) put(g, pic[b], M.cam[b], Math.min(1, k));
      }
      g.globalAlpha = 1;
      if (pos < F + 5 || pos > N - 6) { g.globalCompositeOperation = 'lighter'; g.fillStyle = 'rgb(2,1,0)'; g.fillRect(0, 0, W, H); g.globalCompositeOperation = 'source-over'; }      // and what it lost, wherever the page shows behind the pillars: no edge then
      clouds();
      if (!seen) { seen = true; cv.style.visibility = wx.style.visibility = 'visible'; }
      if (pos > F - 4) {
        var y = Math.min(0.9, Y(M.names[2]) / H);      // on the block, or as low as the place allows
        chip(0, X(M.names[0] - (pos < F ? (1 - come) * M.from : 0)) / W, y); chip(1, X(M.names[1]) / W, y);
      }
    }
    function chip(i, x, y) {                      // a name stands under its pillar, on whole pixels so it reads sharp, and never runs over the side of the picture
      var n = tags[i], q = tagW[i], d = window.devicePixelRatio || 1;
      x = Math.max(8, Math.min(boxW - q[0] - 8, x * boxW - q[0] / 2)); y = y * boxH - q[1] / 2;
      n.style.left = n.style.top = '0'; n.style.transform = 'translate(' + Math.round(x * d) / d + 'px,' + Math.round(y * d) / d + 'px)';
    }

    // ---- what goes on by itself
    var moved = 0; window.addEventListener('scroll', function () { moved = performance.now(); }, { passive: true });
    var rain = null, now = 0, turn = 0, last = 0, near = false, sky = { k: 0, on: -1, a: 0 }, skies = {}, veil = null, held = 0;
    function wet() { if (pos < F - 1) return 0; var i = Math.floor(pos) - F + 1, r = M.rain; return lerp(r[i] || 0, r[i + 1] || 0, pos % 1); }
    function skyAt(i) {                           // the clouds of resting place i: small pictures and the mask that keeps them behind the pillars
      if (skies[i]) return skies[i];
      var s = skies[i] = { mask: new Image(), reel: Reel(function (j) { return 'img/sky/' + (i + 1) + pad(j, 2) + '.webp'; }, M.loops[i][1], { home: 'story', near: 30, keep: 1, round: true }) };
      s.mask.src = 'img/sky/' + (i + 1) + '-mask.webp'; s.reel.sleep(true, 'off'); s.reel.load(); return s;      // fetched on the way, unpacked when the page stands still
    }
    // the rain has a canvas of its own over the picture, a little coarser: it is redrawn all the time, and the picture under it only when the page moves
    var wx = document.createElement('canvas'), wg = wx.getContext('2d'), Q = 0.64, wetted = false, shade = 0, blob = null; wx.setAttribute('aria-hidden', 'true'); cv.insertAdjacentElement('afterend', wx);
    function drops() {
      var r = REDUCE ? 0 : wet(), g = wg, w = Math.round(W * Q), h = Math.round(H * Q);
      if (wx.width !== w || wx.height !== h) { wx.width = w; wx.height = h; }
      if (wetted) g.clearRect(0, 0, w, h); wetted = r > 0.01 || shade > 0.01; if (!wetted) return;
      var R = M.ring, open = pos >= R[2][0] && pos <= R[2][1];
      g.save();
      if (shade > 0.01) {                       // dry weather: the shadows of clouds go over the roof
        if (!blob) { blob = document.createElement('canvas'); blob.width = blob.height = 128; var bg = blob.getContext('2d'), gr = bg.createRadialGradient(64, 64, 4, 64, 64, 64); gr.addColorStop(0, 'rgba(18,24,34,1)'); gr.addColorStop(0.55, 'rgba(18,24,34,.55)'); gr.addColorStop(1, 'rgba(18,24,34,0)'); bg.fillStyle = gr; bg.fillRect(0, 0, 128, 128); }
        [[1.5, 1.25, 0.15, 0, 0.30], [1.1, 1.0, 0.21, 1.3, 0.55]].forEach(function (c) { var bw = w * c[0], bh = h * c[1]; g.globalAlpha = 0.24 * shade; g.drawImage(blob, (now * c[2] + c[3]) % (1 + c[0]) * w - bw, h * c[4] - bh / 2, bw, bh); }); g.globalAlpha = 1;
      }
      if (open) { g.beginPath(); g.rect(0, 0, w, h); R[0].forEach(function (c) { var q = R[1] * eye[0] * L.b * Q, x = X(c[0]) * Q, y = Y(c[1]) * Q; g.moveTo(x + q, y); g.arc(x, y, q, 0, 6.2832, true); }); g.clip('evenodd'); }      // it falls behind the glasses
      if (r > 0.01) {
        if (!rain) rain = Rain();
        rain.fall(g, w, h, now, r, w / 960);
        rain.splash(g, now, r, 46, function (u) {
          var s = eye[0] * L.b * Q / 960;
          if (u[2] < 30) { var q = M.tops[u[2] % 2], a = u[0], b = u[1], x = lerp(lerp(q[0][0], q[1][0], a), lerp(q[3][0], q[2][0], a), b), y = lerp(lerp(q[0][1], q[1][1], a), lerp(q[3][1], q[2][1], a), b); return [X(x) * Q, Y(y) * Q, s * (0.8 + 0.5 * b)]; }
          var v = Math.pow(u[1], 0.8), y0 = lerp(M.roof[0], M.roof[1], 0.4); return [X(u[0] * 1.2 - 0.1) * Q, Y(y0 + 0.01 + 0.36 * v) * Q, s * (0.7 + 1.5 * v)];
        });
        rain.lightning(g, w, h, now, r);
      }
      g.restore();
    }
    function clouds() {
      if (sky.on >= 0 && sky.a > 0.01) {          // the clouds: two of their pictures blended, cut out by the mask, laid over the picture at rest
        var S = skyAt(sky.on), at = M.loops[sky.on], t = (now * 3) % at[1], pr = S.reel.pair(t);
        if (pr && S.mask.complete && S.mask.naturalWidth) {
          if (!veil) veil = document.createElement('canvas'); if (veil.width !== W || veil.height !== H) { veil.width = W; veil.height = H; }
          var c = veil.getContext('2d'); c.globalCompositeOperation = 'source-over'; c.clearRect(0, 0, W, H);
          put(c, S.reel.pic[pr[0]], M.cam[at[0]], 1); if (pr[2] > 0.01) put(c, S.reel.pic[pr[1]], M.cam[at[0]], pr[2]);
          c.globalCompositeOperation = 'destination-in'; put(c, S.mask, M.cam[at[0]], 1);
          g.globalAlpha = sky.a; g.drawImage(veil, 0, 0); g.globalAlpha = 1;
        }
      }
    }
    function tick(t) {
      turn = 0; var dt = last ? Math.min(0.05, (t - last) / 1000) : 0.016; last = t; now += dt;
      if (!near || document.hidden || box.parentNode.style.visibility === 'hidden') { last = 0; return; }
      var i = -1; M.loops.forEach(function (l, k) { if (Math.abs(pos - l[0]) < 7) skyAt(k); if (Math.abs(pos - l[0]) < 0.03) i = k; });
      held = i >= 0 && t - moved > 160 ? held + dt : 0;      // only when the page itself stands still: while it moves every picture belongs to the scroll
      if (held > 0 && sky.a < 0.02 && (i !== sky.on || skies[i].reel.asleep())) { if (skies[sky.on] && sky.on !== i) skies[sky.on].reel.sleep(true, 'off'); sky.on = i; skies[i].reel.sleep(false, 'off'); }
      var want = i >= 0 && i === sky.on && held > 0.15 ? 1 : 0; sky.a = clamp(sky.a + (want ? dt / 0.7 : -dt / 0.16), 0, 1);
      sky.k = 1 - sky.k; if (sky.k && sky.a > 0) paint();      // clouds are slow: every second picture is enough for them
      var calm = pos > F + 5 && pos < N - 14; shade = clamp(shade + (calm && wet() < 0.3 && t - moved > 160 ? dt / 1.4 : -dt / 0.4), 0, 1);
      drops();
      if (wet() > 0.01 || i >= 0 || sky.a > 0 || shade > 0 || calm) turn = requestAnimationFrame(tick); else { last = 0; if (wetted) drops(); }
    }
    function wake() { if (!turn && !REDUCE && near && W) turn = requestAnimationFrame(tick); }
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { near = es[es.length - 1].isIntersecting; if (near) wake(); }).observe(box);
    document.addEventListener('visibilitychange', wake);

    function rest() {                             // the page has stopped in mid-flight: settle on the nearest whole picture
      var from = pos, to = Math.round(pos), t0 = 0;
      if (from >= F - 1 || Math.abs(to - from) < 0.02) return;
      (function step(t) {
        if (!t0) t0 = t; var u = Math.min(1, (t - t0) / 260); pos = from + (to - from) * u * (2 - u); paint();
        if (u < 1) resting = -requestAnimationFrame(step); else resting = 0;
      })(performance.now());
    }
    function show(p, c) {
      pos = clamp(p, 0, N - 1); if (c !== undefined) come = c;
      if (resting < 0) cancelAnimationFrame(-resting); else clearTimeout(resting);
      resting = p < F - 1 ? setTimeout(rest, 170) : 0;
      reel.at(pos); paint(); if (pos >= F - 1) wake(); else if (wetted) drops();
    }
    function size(w, h, sb, sy) {                 // the box on screen, in CSS pixels, and the picture the film starts from: its width and how far below the middle it stands
      var d = Math.min(window.devicePixelRatio || 1, 2), k = Math.min(1, 1180 / (w * d));
      W = Math.max(1, Math.round(w * d * k)); H = Math.max(1, Math.round(h * d * k)); still.b = (sb || 0) * d * k; still.y = (sy || 0) * d * k;
      if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
      boxW = w; boxH = h; tagW = tags.map(function (n) { return [n.offsetWidth, n.offsetHeight]; });
      reel.at(pos); paint(); wake();
    }
    function at(t) {                              // the picture nearest to a moment of the weather (seconds)
      for (var i = F + 1; i < N; i++) if (M.t[i] >= t) return i - 1 + (t - M.t[i - 1]) / (M.t[i] - M.t[i - 1]);
      return N - 1;
    }
    cv.style.visibility = wx.style.visibility = 'hidden';               // until it has something to show, the picture under it stays in sight
    return { first: first, load: load, show: show, size: size, at: at, stop: function (i) { return M.loops[i][0]; }, fly: F - 1, last: N - 1 };
  })();

