  /* ---------------- the film: two pillars through the years, played by the scroll ----------------
     A row of still pictures. Each one was taken with the camera a little closer or further; the page knows where it stood, lines the
     two nearest pictures up and blends them, so the move is smooth however slowly the finger goes. Only the pictures near the one on
     show are kept unpacked. */
  var film = (function () {
    var box = el('film'); if (!box) return null;
    var cv = box.querySelector('canvas'), g = cv.getContext('2d', { alpha: false });
    var M = {{FILM}}, N = M.cam.length, K = M.h / M.w;
    var file = new Array(N), pic = new Array(N), busy = {}, asked = {}, lost = 0, pos = 0, way = 1, started = false, queued = 0, W = 0, H = 0, viaImg = !(window.fetch && window.createImageBitmap);
    function name(i) { return 'img/film/' + ('00' + i).slice(-3) + '.webp'; }
    function lerp(a, b, f) { return a + (b - a) * f; }

    // fetching: a few pictures over the whole length first, then the ones between them, so the film can be played from early on
    function order() {
      var out = [], seen = {}, slow = navigator.connection && (navigator.connection.saveData || /2g/.test(navigator.connection.effectiveType || ''));
      (slow ? [16, 8, 4] : [16, 8, 4, 2, 1]).forEach(function (s) { for (var i = 0; i < N; i += s) if (!seen[i]) { seen[i] = 1; out.push(i); } });
      if (!seen[N - 1]) out.splice(8, 0, N - 1);
      return out;
    }
    function load() {
      if (started) return; started = true;
      var todo = order(), live = 0;
      (function more() {
        while (live < 10 && todo.length) { live++; one(todo.shift(), function () { live--; more(); }); }
      })();
    }
    function first() { if (!started) one(0, function () {}); }      // its opening picture comes early, so the place is never empty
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

    // drawing
    function put(i, cam, alpha) {
      var c = M.cam[i], bw = Math.max(W, H / K), r = cam[0] / c[0], w = bw * r, h = w * K;
      var off = (1 - H / (bw * K)) * (0.45 - (cam[0] - 1) * 0.97) * bw * K;      // where the place is wide and low: from close by the tops of the pillars stay in, from further back the names on the blocks
      var x = W / 2 + (c[1] - cam[1]) * cam[0] * bw - w / 2, y = H / 2 - off + (c[2] - cam[2]) * cam[0] * bw - h / 2;
      g.globalAlpha = alpha; g.drawImage(pic[i], x, y, w, h);
    }
    function paint() {
      if (!W) return;
      var i = Math.min(Math.floor(pos), N - 1), a = i, b = Math.min(i + 1, N - 1), f;
      while (a >= 0 && !pic[a]) a--;
      while (b < N && !pic[b]) b++;
      if (a < 0 && b >= N) return;
      if (a < 0) a = b; if (b >= N) b = a;
      f = pos - i; var c0 = M.cam[i], c1 = M.cam[Math.min(i + 1, N - 1)], cam = [lerp(c0[0], c1[0], f), lerp(c0[1], c1[1], f), lerp(c0[2], c1[2], f)];
      put(a, cam, 1);
      if (b !== a) {
        var k = (pos - a) / (b - a);
        if (M.cut.some(function (c) { return i >= c[0] && i < c[1]; })) k = k < 0.5 ? 0 : 1;      // while the circles open and close: one picture at a time, or their rings show twice
        if (k > 0.02) put(b, cam, Math.min(1, k));
      }
      g.globalAlpha = 1;
    }
    function show(p) { p = Math.max(0, Math.min(N - 1, p)); if (p !== pos) way = p > pos ? 1 : -1; pos = p; keep(); paint(); }
    function size(w, h) {                         // the box on screen, in CSS pixels
      var d = Math.min(window.devicePixelRatio || 1, 2), k = Math.min(1, 1180 / (w * d));
      W = Math.max(1, Math.round(w * d * k)); H = Math.max(1, Math.round(h * d * k));
      if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; g.fillStyle = '#F4F0E5'; g.fillRect(0, 0, W, H); }
      keep(); paint();
    }
    function at(t) {                              // the picture nearest to a moment of the film (seconds)
      for (var i = 1; i < N; i++) if (M.t[i] >= t) return i - 1 + (t - M.t[i - 1]) / (M.t[i] - M.t[i - 1]);
      return N - 1;
    }
    return { first: first, load: load, show: show, size: size, at: at, last: N - 1 };
  })();
