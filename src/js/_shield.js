
  /* ---------------- Surya Kavach: the shield turns a little to and fro, the light runs over its gold and its glass ---------------- */
  (function () {
    var fig = document.querySelector('[data-shield]'); if (!fig || REDUCE || THIN) return;
    var S = onPage(fig.querySelector('canvas'), { home: 'shield', part: 'shield', w: 540, near: 7, keep: 99 }), N = PACKS.shield[1] - 1, raf = 0, last = 0, clock = 0, why = { off: true, tab: document.hidden, busy: false };
    function size() { S.size(fig.querySelector('img').offsetWidth, 600 / 686); }
    function draw(t) {
      raf = 0; if (why.off || why.tab || why.busy) { last = 0; return; }
      var dt = last ? Math.min(0.05, (t - last) / 1000) : 0; last = t; clock += dt; var k = 0.5 - 0.5 * Math.cos(clock / 7.5 * 2 * Math.PI + Math.PI / 2 - 0.0);
      S.show(k * N); raf = requestAnimationFrame(draw);
    }
    function go() { if (!raf) raf = requestAnimationFrame(draw); }
    window.addEventListener('resize', size); size(); nearing(fig, '120% 0px', S.load); S.show(N / 2); rests(fig, S.reel);
    seen(fig, function (on) { why.off = !on; if (on) { size(); go(); } }, { rootMargin: '10% 0px' });
    document.addEventListener('visibilitychange', function () { why.tab = document.hidden; go(); }); busyWith.push(function (on) { why.busy = on; go(); });
  })();
