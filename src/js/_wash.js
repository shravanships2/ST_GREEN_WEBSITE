
  /* ---------------- the brush: it crosses the dusty panel and leaves it clean, rests, and starts on the next stretch ---------------- */
  (function () {
    all('canvas[data-strip="wash"]').forEach(function (cv) {
      if (REDUCE || THIN || !PACKS.wash) return; var box = cv.parentNode, N = PACKS.wash[1] - 1, raf = 0, last = 0, t0 = 0, why = { off: true, tab: document.hidden, busy: false };
      var S = onPage(cv, { home: 'wash', part: 'wash', w: 560, near: 8, keep: 99 });
      function size() { S.size(box.clientWidth, 0.8); }
      function draw(t) {
        raf = 0; if (why.off || why.tab || why.busy) { last = 0; return; } t0 += last ? Math.min(0.05, (t - last) / 1000) : 0; last = t;
        var c = t0 % 6.2, p = soft(0, 1, clamp(c / 4.2, 0, 1)); box.style.setProperty('--ws', c > 5.5 ? ((c - 5.5) / 0.7).toFixed(3) : c < 0.5 ? (1 - c / 0.5).toFixed(3) : '0');      // it goes back while the picture is veiled for a moment
        S.show(p * N); raf = requestAnimationFrame(draw);
      }
      function go() { if (!raf) raf = requestAnimationFrame(draw); }
      window.addEventListener('resize', size); size(); nearing(box, '100% 0px', S.load); rests(box, S.reel);
      seen(box, function (on) { why.off = !on; if (on) { size(); go(); } }, { threshold: 0.15 });
      document.addEventListener('visibilitychange', function () { why.tab = document.hidden; go(); }); busyWith.push(function (on) { why.busy = on; go(); });
    });
  })();
