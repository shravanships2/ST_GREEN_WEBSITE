  /* ---------------- rain, drawn by the page itself. The fine rain is two sheets of streaks that fall at their own speeds; the near drops
     fall one by one; where they land they burst. Everything is drawn once at the start and then only laid down, so it costs a phone very
     little. The film and the steel test use it ---------------- */
  function Rain() {
    // how many streaks on a picture of 960 x 1200, their shortest and longest, how thick, how clear, and how fast they fall (pixels a second)
    var SHEETS = [[900, 18, 46, 1.1, 0.15, 1500], [420, 46, 100, 1.3, 0.19, 2300]], NEAR = [[120, 90, 170, 2.2, 0.14, 3300], [20, 170, 320, 5, 0.07, 4300]], LEAN = -0.115;
    var tiles = [], falls = [], made = 0, burst = null, bursts = [], flash = { at: 3 + Math.random() * 3, k: 0 };
    function sheet(w, h) { var c = document.createElement('canvas'); c.width = Math.ceil(w); c.height = Math.ceil(h); return c; }
    function streak(g, x, y, l, s, k, a) {        // a streak: sharp when thin, soft at its sides when it is close to the eye
      for (var p = s[3] > 2 ? 3 : 1; p > 0; p--) { g.globalAlpha = a / (s[3] > 2 ? 2.2 : 1); g.lineWidth = Math.max(0.8, s[3] * k * p / (s[3] > 2 ? 2.2 : 1)); g.beginPath(); g.moveTo(x, y); g.lineTo(x + LEAN * l, y + l); g.stroke(); }
    }
    function make(k) {                            // k: canvas pixels for one pixel of that picture
      made = k;
      tiles = SHEETS.map(function (s) {
        var c = sheet(500 * k, 740 * k), w = c.width, h = c.height, g = c.getContext('2d'), n = Math.round(s[0] * 500 * 740 / (960 * 1200)), i, dx, dy; g.lineCap = 'round'; g.strokeStyle = '#F6F5F1';
        for (i = 0; i < n; i++) {
          var x = Math.random() * w, y = Math.random() * h, l = (s[1] + Math.random() * (s[2] - s[1])) * k, a = s[4] * (0.45 + 0.55 * Math.random());
          for (dx = 0; dx <= w; dx += w) for (dy = -h; dy <= 0; dy += h) streak(g, x + dx, y + dy, l, s, k, a);      // what runs over one side comes in on the other
        }
        return { c: c, w: w, h: h, v: s[5] * k };
      });
      falls = NEAR.map(function (s) {
        var kinds = [0, 1, 2, 3].map(function (j) { var l = lerp(s[1], s[2], j / 3) * k, e = s[3] * k * 1.6 + 2, c = sheet(-LEAN * l + 2 * e, l + 2 * e), g = c.getContext('2d'); g.lineCap = 'round'; g.strokeStyle = '#F6F5F1'; streak(g, c.width - e, e, l, s, k, s[4]); return c; }), d = [];
        for (var i = 0; i < s[0]; i++) d.push([Math.random(), Math.random(), i % 4, 0.45 + 0.55 * Math.random()]);
        return { kinds: kinds, d: d, v: s[5] * k, n: s[0] };
      });
    }
    function fall(g, W, H, t, level, k) {
      if (Math.abs(made - k) > 0.01) make(k);
      level = Math.min(1, level); g.globalAlpha = level;
      tiles.forEach(function (s) {
        var d = t * s.v, oy = d % s.h, ox = ((LEAN * d) % s.w + s.w) % s.w;
        for (var y = oy - s.h; y < H; y += s.h) for (var x = ox - s.w; x < W; x += s.w) g.drawImage(s.c, Math.round(x), Math.round(y));
      });
      falls.forEach(function (f) {
        var n = Math.min(f.n, Math.round(f.n * W * H / (k * k * 960 * 1200))), top = f.kinds[3].height, span = H + top;
        for (var i = 0; i < n; i++) {
          var q = f.d[i], c = f.kinds[q[2]], way = q[1] * span + t * f.v, y = way % span, x = (q[0] + 0.618 * Math.floor(way / span)) % 1 * (W - LEAN * span) + LEAN * y;
          g.globalAlpha = level * q[3]; g.drawImage(c, x, y - top);
        }
      });
      g.globalAlpha = 1;
    }
    // a burst in eight moments and three shapes, drawn five times life size. S: that scale; every one stands in a place of 96 x 68
    var S = 5, CW = 96, CH = 68;
    function draw() {
      burst = sheet(CW * 8, CH * 3); var g = burst.getContext('2d'); g.fillStyle = '#F7F6F2'; g.strokeStyle = '#EDECE6';
      for (var v = 0; v < 3; v++) for (var m = 0; m < 8; m++) {
        var u = (m + 0.5) / 8, cx = CW * (m + 0.5), cy = CH * v + 10.4 * S; g.globalAlpha = (1 - u) * 0.62;
        for (var j = 0; j < 4; j++) { var an = -2.6 + j * 0.7 + v * 0.17, r = S * (1.5 + 6.5 * u) * (0.7 + 0.3 * Math.sin(j * 5 + v * 3)); g.beginPath(); g.arc(cx + r * Math.cos(an), cy + r * Math.sin(an) * (1.25 - 0.9 * u), S * (0.95 - 0.45 * u), 0, 6.3); g.fill(); }
        g.globalAlpha = (1 - u) * 0.34; g.lineWidth = S * 0.55; g.beginPath(); g.ellipse(cx, cy, S * (2 + 6 * u), S * (0.6 + 1.7 * u), 0, 0, 6.3); g.stroke();
      }
    }
    // land(u): a random place to land and how large it looks there: [x, y, size]
    function splash(g, t, level, n, land) {
      if (!burst) draw(); g.globalAlpha = level;
      for (var i = 0; i < n; i++) {
        var b = bursts[i]; if (!b || t > b.t + b.d || t < b.t - 1) { b = bursts[i] = { t: t + Math.random() * 0.22, d: 0.16 + Math.random() * 0.14, p: null }; }
        if (t < b.t) continue; if (!b.p) b.p = [Math.random(), Math.random(), i];
        var q = land(b.p), s = q[2] / S; g.drawImage(burst, CW * Math.min(7, Math.floor((t - b.t) / b.d * 8)), CH * (i % 3), CW, CH, q[0] - CW * s / 2, q[1] - 10.4 * S * s, CW * s, CH * s);
      }
      g.globalAlpha = 1;
    }
    function lightning(g, W, H, t, level) {       // a far flash now and then: the picture lights up twice, softly
      if (t > flash.at + 0.5 || t < flash.at - 20) flash.at = t + 4 + Math.random() * 5;
      var u = t - flash.at; if (u < 0 || level < 0.8) return;
      var k = Math.max(Math.exp(-u * 16), u > 0.13 ? 0.75 * Math.exp(-(u - 0.13) * 9) : 0) * 0.13; if (k < 0.01) return;
      g.globalCompositeOperation = 'lighter'; g.globalAlpha = k; g.fillStyle = '#C9D6E4'; g.fillRect(0, 0, W, H); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    }
    return { fall: fall, splash: splash, lightning: lightning };
  }

