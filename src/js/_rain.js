
  /* ---------------- rain, drawn by the page itself: four sheets of streaks that fall at their own speeds, and drops that burst where they land. The film and the steel test use it ---------------- */
  function Rain() {
    // how many streaks on a picture of 960 x 1200, their shortest and longest, how thick, how clear, and how fast they fall (pixels a second)
    var SHEETS = [[900, 18, 46, 1.1, 0.15, 1500], [420, 46, 100, 1.3, 0.19, 2300], [120, 90, 170, 2.2, 0.14, 3300], [20, 170, 320, 5, 0.07, 4300]], LEAN = -0.115;
    var tiles = [], made = 0, bursts = [], flash = { at: 3 + Math.random() * 3, k: 0 };
    function make(k) {                            // k: canvas pixels for one pixel of that picture
      made = k; tiles = SHEETS.map(function (s) {
        var c = document.createElement('canvas'), w = c.width = Math.round(500 * k), h = c.height = Math.round(740 * k), g = c.getContext('2d'), n = Math.round(s[0] * 500 * 740 / (960 * 1200)), i, dx, dy;
        g.lineCap = 'round'; g.strokeStyle = '#F6F5F1';
        for (i = 0; i < n; i++) {
          var x = Math.random() * w, y = Math.random() * h, l = (s[1] + Math.random() * (s[2] - s[1])) * k, a = s[4] * (0.45 + 0.55 * Math.random());
          for (dx = 0; dx <= w; dx += w) for (dy = -h; dy <= 0; dy += h) {      // what runs over one side comes in on the other
            for (var p = s[3] > 2 ? 3 : 1; p > 0; p--) { g.globalAlpha = a / (s[3] > 2 ? 2.2 : 1); g.lineWidth = Math.max(0.8, s[3] * k * p / (s[3] > 2 ? 2.2 : 1)); g.beginPath(); g.moveTo(x + dx, y + dy); g.lineTo(x + dx + LEAN * l, y + dy + l); g.stroke(); }
          }
        }
        return { c: c, w: w, h: h, v: s[5] * k };
      });
    }
    function fall(g, W, H, t, level, k) {
      if (Math.abs(made - k) > 0.01) make(k);
      g.globalAlpha = Math.min(1, level);
      tiles.forEach(function (s) {
        var d = t * s.v, oy = d % s.h, ox = ((LEAN * d) % s.w + s.w) % s.w;
        for (var y = oy - s.h; y < H; y += s.h) for (var x = ox - s.w; x < W; x += s.w) g.drawImage(s.c, Math.round(x), Math.round(y));
      });
      g.globalAlpha = 1;
    }
    // land(u): a random place to land and how large it looks there: [x, y, size]
    function splash(g, t, level, n, land) {
      g.fillStyle = '#F7F6F2'; g.strokeStyle = '#EDECE6';
      for (var i = 0; i < n; i++) {
        var b = bursts[i]; if (!b || t > b.t + b.d || t < b.t - 1) { b = bursts[i] = { t: t + Math.random() * 0.22, d: 0.16 + Math.random() * 0.14, p: null, a: Math.random() }; }
        if (t < b.t) continue; if (!b.p) b.p = [Math.random(), Math.random(), i];
        var q = land(b.p), u = (t - b.t) / b.d, s = q[2]; if (!q) continue;
        g.globalAlpha = level * (1 - u) * 0.62;
        for (var j = 0; j < 4; j++) { var an = -2.6 + j * 0.7 + b.a * 0.5, r = s * (1.5 + 6.5 * u) * (0.7 + 0.3 * Math.sin(j * 5 + b.a * 9)); g.beginPath(); g.arc(q[0] + r * Math.cos(an), q[1] + r * Math.sin(an) * (1.25 - 0.9 * u), s * (0.95 - 0.45 * u), 0, 6.3); g.fill(); }
        g.globalAlpha = level * (1 - u) * 0.34; g.lineWidth = Math.max(0.7, s * 0.55); g.beginPath(); g.ellipse(q[0], q[1], s * (2 + 6 * u), s * (0.6 + 1.7 * u), 0, 0, 6.3); g.stroke();
      }
      g.globalAlpha = 1;
    }
    function sheet(g, W, H, t, level) {           // a far flash of lightning now and then: the picture lights up twice, softly
      if (t > flash.at + 0.5 || t < flash.at - 20) flash.at = t + 4 + Math.random() * 5;
      var u = t - flash.at; if (u < 0 || level < 0.8) return;
      var k = Math.max(Math.exp(-u * 16), u > 0.13 ? 0.75 * Math.exp(-(u - 0.13) * 9) : 0) * 0.13; if (k < 0.01) return;
      g.globalCompositeOperation = 'lighter'; g.globalAlpha = k; g.fillStyle = '#C9D6E4'; g.fillRect(0, 0, W, H); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    }
    return { fall: fall, splash: splash, lightning: sheet };
  }

