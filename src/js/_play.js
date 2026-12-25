
  // the Play button: the story runs by itself, like a film. A wheel, a finger, a key or the button stops it.
  // A link that ends in ?play starts it on its own and plays it round and round: for the screen in the office, or a visit at a client's home
  (function () {
    var b = el('stPlay'), S = STORIES[0], raf = 0, last = 0, y = 0, rest = 0, loop = /[?&]play\b/.test(location.search); if (!b || !S) return; if (REDUCE) { b.hidden = true; el('stRail').classList.remove('has-play'); return; }
    var lock = null;
    function awake(on) { try { if (on && navigator.wakeLock) navigator.wakeLock.request('screen').then(function (l) { if (raf) lock = l; else l.release(); }, function () {}); else if (lock) { lock.release(); lock = null; } } catch (e) {} }      // the screen does not go dark while it plays
    function set(on) { b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); b.lastElementChild.textContent = tr(on ? 'Pause' : 'Play'); b.setAttribute('aria-label', b.lastElementChild.textContent); }
    relang.push(function () { set(!!raf); }); set(false);
    function stop() { if (!raf) return; cancelAnimationFrame(raf); raf = 0; set(false); awake(false); if (lenis) lenis.start(); }
    function step(t) {
      var g = S.span && S.span(); if (!g) return stop();
      var dt = last ? Math.min(0.05, (t - last) / 1000) : 0; last = t; y += g.v * dt * 0.95;      // one second of the story takes about one second
      if (y >= g.b - 1) {
        jump(g.b); if (!loop) return stop();
        rest += dt; if (rest > 3) { rest = 0; y = g.a + 1; }                                       // it stands on the last picture for three seconds, then starts over
      } else jump(y);
      raf = requestAnimationFrame(step);
    }
    function run() {
      var g = S.span && S.span(); if (!g || raf) return;
      y = window.scrollY; if (y < g.a || y > g.b - window.innerHeight * 0.4) y = g.a + 1;
      last = rest = 0; set(true); raf = requestAnimationFrame(step); awake(true);
    }
    b.addEventListener('click', function () { if (raf) stop(); else run(); });
    ['wheel', 'touchstart', 'pointerdown', 'keydown'].forEach(function (ev) { window.addEventListener(ev, function (e) { if (raf && !(e.target.closest && e.target.closest('#stPlay'))) stop(); }, { passive: true, capture: true }); });
    window.addEventListener('stg:stop', stop); document.addEventListener('visibilitychange', function () { if (document.hidden && !loop) stop(); });
    if (loop) window.addEventListener('load', function () { setTimeout(function () { if (film) film.load(); if (STRIPS.anchor) STRIPS.anchor.load(); if (lenis) lenis.resize(); run(); }, 1800); });
    window.__play = { run: run, stop: stop };
  })();

