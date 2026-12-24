  /* ---------------- the film: one shot, played by the scroll ----------------
     A row of still pictures. The camera flies from the structure to its front pillar, a Pre-GI pillar slides in beside it, then the weather
     of some years goes over both. The page knows where the camera stood for each picture, lines the two nearest up on the pillar and blends
     them, so the move is smooth however slowly the finger goes. Only the pictures near the one on show are kept unpacked. */
  var film = (function () {
    var box = el('film'); if (!box) return null;
    var cv = box.querySelector('canvas'), g = cv.getContext('2d', { alpha: false });
    var M = {{FILM}}, N = M.cam.length, F = M.fly, K = M.h / M.w, DIR = 'img/pillar/';
    var file = new Array(N), pic = new Array(N), busy = {}, asked = {}, lost = 0, pos = 0, way = 1, started = false, queued = 0, W = 0, H = 0, viaImg = !(window.fetch && window.createImageBitmap);
    var tags = Array.prototype.slice.call(box.querySelectorAll('.fl-n')), tagW = [[0, 0], [0, 0]], boxW = 0, boxH = 0;      // the two names, their size, and the box they stand in
    var guest = null, come = 0, still = { b: 0, y: 0 }, resting = 0, seen = false;      // the second pillar and how far it has come; the picture on the page that the film starts from
    function name(i) { return DIR + ('00' + i).slice(-3) + '.webp'; }
    function lerp(a, b, f) { return a + (b - a) * f; }
    function soft(a, b, v) { v = Math.max(0, Math.min(1, (v - a) / (b - a))); return v * v * (3 - 2 * v); }

    // fetching: a few pictures over the whole length first, then the ones between them, the flight before the rest
    function order() {
      var out = [], had = {}, slow = navigator.connection && (navigator.connection.saveData || /2g/.test(navigator.connection.effectiveType || ''));
      function add(a, b, s) { for (var i = a; i < b; i += s) if (!had[i]) { had[i] = 1; out.push(i); } }
      add(F - 1, F + 1, 1); add(N - 1, N, 1); add(0, N, 16); add(0, F, 4); add(0, N, 8); add(0, F, 2); add(0, N, 4);
      if (!slow) { add(0, F, 1); add(0, N, 2); add(0, N, 1); }
      return out;
    }
    function load() {
      if (started) return; started = true; first();
      var todo = order(), live = 0;
      (function more() {
        while (live < 10 && todo.length) { live++; one(todo.shift(), function () { live--; more(); }); }
      })();
    }
    function first() {                            // its opening picture and the second pillar come early, so the place is never empty
      if (guest) return;
      one(0, function () {}); guest = new Image(); guest.decoding = 'async'; guest.onload = function () { guest.ok = true; again(pos); }; guest.src = DIR + 'pre-gi.webp';
    }
    function one(i, done) {
      if (asked[i]) return done(); asked[i] = 1;
      if (viaImg) return byImg(i, done);
      fetch(name(i)).then(function (r) { if (!r.ok) throw 0; return r.blob(); }).then(function (b) { file[i] = b; if (Math.abs(i - pos) < 10 || i % 16 === 0) unpack(i); done(); }, function () { viaImg = true; byImg(i, done); });
    }
    function byImg(i, done) {                     // where fetch is not allowed: ordinary images
      var im = new Image(); im.decoding = 'async';
      im.onload = function () { pic[i] = im; again(i); done(); }; im.src = name(i);
      im.onerror = function () { if (++lost > 20 && !pic.some(Boolean)) box.classList.add('is-still'); done(); };
    }
    function unpack(i) {
      if (pic[i] || busy[i] || !file[i]) return; busy[i] = 1;
      createImageBitmap(file[i]).then(function (b) { busy[i] = 0; pic[i] = b; again(i); }, function () { busy[i] = 0; });
    }
    function keep() {                             // unpack what comes next, let go of what is far away
      var p = Math.round(pos), a = p - (way > 0 ? 4 : 9), b = p + (way > 0 ? 9 : 4), i;
      for (i = 0; i <= 9; i++) { if (p + i <= Math.min(b, N - 1)) unpack(p + i); if (p - i >= Math.max(a, 0)) unpack(p - i); }
      if (!viaImg) for (i = 0; i < N; i++) if (pic[i] && file[i] && i % 16 && (i < p - 12 || i > p + 12)) { if (pic[i].close) pic[i].close(); pic[i] = null; }
    }
    function again(i) { if (W && Math.abs(i - pos) < 17 && !queued) queued = requestAnimationFrame(function () { queued = 0; paint(); }); }

    // drawing. L: how wide the full picture stands on the canvas now, and how far below the middle
    var L = { b: 0, y: 0 };
    function put(im, c, cam, alpha) {
      var w = L.b * cam[0] / c[0], h = w * K;
      g.globalAlpha = alpha; g.drawImage(im, W / 2 + (c[1] - cam[1]) * cam[0] * L.b - w / 2, H / 2 + L.y + (c[2] - cam[2]) * cam[0] * L.b - h / 2, w, h);
    }
    function paint() {
      if (!W) return;
      var i = Math.min(Math.floor(pos), N - 1), a = i, b = Math.min(i + 1, N - 1), f = pos - i;
      while (a >= 0 && !pic[a]) a--;
      while (b < N && !pic[b]) b++;
      if (a < 0 && b >= N) return;
      if (a < 0) a = b; if (b >= N) b = a;
      var c0 = M.cam[i], c1 = M.cam[Math.min(i + 1, N - 1)], z = Math.exp(lerp(Math.log(c0[0]), Math.log(c1[0]), f)), cam = [z, lerp(c0[1], c1[1], f), lerp(c0[2], c1[2], f)];
      if (i < F - 1) { cam[1] = M.eye[0] - lerp((M.eye[0] - c0[1]) * c0[0], (M.eye[0] - c1[1]) * c1[0], f) / z; cam[2] = M.eye[1] - lerp((M.eye[1] - c0[2]) * c0[0], (M.eye[1] - c1[2]) * c1[0], f) / z; }      // in flight the pillar glides, whatever the zoom
      // it starts exactly on the picture that stands on the page, and grows from there to fill its own place
      var m = still.b ? soft(0, 7, pos) : 1, bw = Math.max(W, H / K), low = -(1 - H / (bw * K)) * (0.45 - (Math.max(1, z) - 1) * 0.97) * bw * K;
      L.b = Math.exp(lerp(Math.log(still.b || bw), Math.log(bw), m)); L.y = lerp(still.y, low, m);
      g.globalAlpha = 1; g.fillStyle = 'rgb(242,239,229)'; g.fillRect(0, 0, W, H);      // the page's ivory as the picture format gives it back
      put(pic[a], M.cam[a], cam, 1);
      if (come > 0 && pos >= F - 1.01 && pos < F && guest && guest.ok) {      // the second pillar, on its way or in its place
        var q = M.guest, s = cam[0] * L.b; g.globalAlpha = 1; g.drawImage(guest, W / 2 + (q[0] - (1 - come) * M.from - cam[1]) * s, H / 2 + L.y + (q[1] - cam[2]) * s, q[2] * s, q[3] * s);
      }
      if (b !== a) {
        var k = (pos - a) / (b - a);
        if (M.cut.some(function (c) { return i >= c[0] && i < c[1]; })) k = k < 0.5 ? 0 : 1;      // while the circles open and close: one picture at a time, or their rings show twice
        else if (b < F && b - a === 1) k = soft(0.28, 0.72, k);                                  // in flight each picture stands clear for a moment
        if (k > 0.02) put(pic[b], M.cam[b], cam, Math.min(1, k));
      }
      g.globalAlpha = 1;
      if (pos < F + 5 || pos > N - 6) { g.globalCompositeOperation = 'lighter'; g.fillStyle = 'rgb(2,1,0)'; g.fillRect(0, 0, W, H); g.globalCompositeOperation = 'source-over'; }      // and what it lost, wherever the page shows behind the pillars: no edge then
      if (!seen) { seen = true; cv.style.visibility = 'visible'; }
      if (pos > F - 4) {
        var y = Math.min(0.9, 0.5 + (L.y + (M.names[2] - cam[2]) * cam[0] * L.b) / H);      // on the block, or as low as the place allows
        chip(0, M.names[0] - (pos < F ? (1 - come) * M.from : 0) - cam[1], cam[0], y); chip(1, M.names[1] - cam[1], cam[0], y);
      }
    }
    function chip(i, x, z, y) {                   // a name stands under its pillar, on whole pixels so it reads sharp, and never runs over the side of the picture
      var n = tags[i], q = tagW[i], d = window.devicePixelRatio || 1;
      x = Math.max(8, Math.min(boxW - q[0] - 8, (0.5 + x * z * L.b / W) * boxW - q[0] / 2)); y = y * boxH - q[1] / 2;
      n.style.left = n.style.top = '0'; n.style.transform = 'translate(' + Math.round(x * d) / d + 'px,' + Math.round(y * d) / d + 'px)';
    }
    function rest() {                             // the page has stopped in mid-flight: settle on the nearest whole picture
      var from = pos, to = Math.round(pos), t0 = 0;
      if (from >= F - 1 || Math.abs(to - from) < 0.02) return;
      (function step(t) {
        if (!t0) t0 = t; var u = Math.min(1, (t - t0) / 260); pos = from + (to - from) * u * (2 - u); paint();
        if (u < 1) resting = -requestAnimationFrame(step); else resting = 0;
      })(performance.now());
    }
    function show(p, c) {
      p = Math.max(0, Math.min(N - 1, p)); if (p !== pos) way = p > pos ? 1 : -1; pos = p; if (c !== undefined) come = c;
      if (resting < 0) cancelAnimationFrame(-resting); else clearTimeout(resting);
      resting = p < F - 1 ? setTimeout(rest, 170) : 0;
      keep(); paint();
    }
    function size(w, h, sb, sy) {                 // the box on screen, in CSS pixels, and the picture the film starts from: its width and how far below the middle it stands
      var d = Math.min(window.devicePixelRatio || 1, 2), k = Math.min(1, 1180 / (w * d));
      W = Math.max(1, Math.round(w * d * k)); H = Math.max(1, Math.round(h * d * k)); still.b = (sb || 0) * d * k; still.y = (sy || 0) * d * k;
      if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
      boxW = w; boxH = h; tagW = tags.map(function (n) { return [n.offsetWidth, n.offsetHeight]; });
      keep(); paint();
    }
    function at(t) {                              // the picture nearest to a moment of the weather (seconds)
      for (var i = F + 1; i < N; i++) if (M.t[i] >= t) return i - 1 + (t - M.t[i - 1]) / (M.t[i] - M.t[i - 1]);
      return N - 1;
    }
    cv.style.visibility = 'hidden';               // until it has something to show, the picture under it stays in sight
    return { first: first, load: load, show: show, size: size, at: at, fly: F - 1, last: N - 1 };
  })();
