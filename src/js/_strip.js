
  /* ---------------- strips: reels with nothing behind them, drawn on a canvas that lies over (or under) the page ----------------
     The foot of the pillar being put together, the roof being built up, turned and followed through its day. */
  function Strip(cv, o) {                         // o.reel; o.base: a picture that lies under every one of the reel; o.w: how wide the pictures are; o.ready: called once something shows
    var g = cv.getContext('2d'), W = 0, H = 0, p = 0, queued = 0, seen = false, slots = [{ i: -1 }, { i: -1 }], base = null, reel = o.reel;
    if (o.base) { base = new Image(); base.decoding = 'async'; base.onload = function () { base.ok = true; slots[0].i = slots[1].i = -1; again(); }; }
    function whole(i, other) {                    // picture i on its base, kept for the next time it is needed
      if (!base) return reel.pic[i];
      var s = slots[0].i === i ? slots[0] : slots[1].i === i ? slots[1] : slots[0].i === other ? slots[1] : slots[0];
      if (s.i !== i) {
        if (!s.c) s.c = document.createElement('canvas'); if (s.c.width !== W || s.c.height !== H) { s.c.width = W; s.c.height = H; }
        var c = s.c.getContext('2d'); c.clearRect(0, 0, W, H); if (base.ok) c.drawImage(base, 0, 0, W, H); c.drawImage(reel.pic[i], 0, 0, W, H); s.i = i;
      }
      return s.c;
    }
    function paint() {
      if (!W || (base && !base.ok)) return;
      var q = reel.pair(p); if (!q) return;
      var k = q[0] === q[1] ? 0 : q[3] ? soft(0.25, 0.75, q[2]) : q[2];
      g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, W, H);
      if (k < 0.02 || k > 0.98) g.drawImage(whole(k < 0.5 ? q[0] : q[1], -1), 0, 0, W, H);
      else {                                      // added up by their shares, so what is clear in both stays clear
        g.globalCompositeOperation = 'lighter'; g.globalAlpha = 1 - k; g.drawImage(whole(q[0], q[1]), 0, 0, W, H); g.globalAlpha = k; g.drawImage(whole(q[1], q[0]), 0, 0, W, H);
        g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
      }
      if (!seen) { seen = true; if (o.ready) o.ready(); }
    }
    function again() { if (W && !queued) queued = requestAnimationFrame(function () { queued = 0; paint(); }); }
    return {
      last: reel.n - 1, again: again,
      load: function () { if (base && !base.src) base.src = o.base; reel.load(); },
      show: function (v) { p = v; reel.at(p); paint(); },
      use: function (r) { if (r !== reel) { reel = r; slots[0].i = slots[1].i = -1; } },
      size: function (w, ar) {
        var d = Math.min(window.devicePixelRatio || 1, 2.5); W = Math.max(1, Math.min(o.w, Math.round(w * d))); H = Math.round(W / ar);
        if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; slots[0].i = slots[1].i = -1; } paint();
      }
    };
  }

  // a strip on the page: its canvas takes the place of the still picture under it once its first picture can be drawn
  var STRIPS = {};
  function onPage(c, o) {                         // o as for Strip, with home, part, near, keep and round as for Reel
    var s, box = c.closest('.shot-box, .pz-house, .sh, .wy-pic, .ws-fig');
    o.ready = function () { box.classList.add('has-strip'); }; o.reel = Reel(o.part, { home: o.home, part: o.part, near: o.near, keep: o.keep, round: o.round, got: function () { if (s) s.again(); } });
    s = Strip(c, o); s.reel = o.reel; return s;
  }
  function rests(node, reel) {                    // far from the screen a reel lets go of the pictures it keeps ready
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { reel.sleep(!es[es.length - 1].isIntersecting, 'far'); }, { rootMargin: '70% 0px' }).observe(node);
  }
