
  /* ---------------- the foot of the pillar, and the roof that is built up, turned by hand and followed through its day ---------------- */
  var STRIPS = {};
  (function () {
    function cv(n) { return document.querySelector('[data-strip="' + n + '"]'); }
    function shown(c) { return function () { c.closest('.shot-box').classList.add('has-strip'); }; }      // from now on the canvas stands in for the still picture under it
    function strip(c, o) {
      var s; o.ready = shown(c); o.reel = Reel(function (i) { return o.dir + pad(i, 2) + '.webp'; }, o.n, { home: o.home, part: o.part, near: o.near, keep: o.keep, round: o.round, got: function () { if (s) s.again(); } });
      s = Strip(c, o); s.reel = o.reel; return s;
    }
    var a = cv('anchor'), b = cv('build'), d = cv('day');
    if (a) STRIPS.anchor = strip(a, { home: 'story', part: 'anchor', dir: 'img/anchor/', n: {{N_ANCHOR}}, base: 'img/anchor/slab.webp', w: 1080, near: 10, keep: 12 });
    if (!b || !d) return;
    STRIPS.day = strip(d, { home: 'plan', part: 'day', dir: 'img/roof/d', n: 13, w: 1120, near: 13, keep: 1 }); STRIPS.day.show(6);      // it takes over from the finished roof, which stands at noon

    // built up by the scroll; once it stands it turns by itself, and a finger or the mouse can take it round
    var A = strip(b, { home: 'plan', part: 'build', dir: 'img/roof/b', n: {{N_BUILD}}, w: 960, near: 9, keep: 11 }), S = {{N_SPIN}}, box = b.closest('.shot-box'), hint = box.querySelector('.hint');
    var spin = Reel(function (i) { return 'img/roof/s' + pad(i, 2) + '.webp'; }, S, { home: 'plan', part: 'spin', near: 9, keep: 10, round: true, got: function () { if (turning) A.again(); } });
    var ang = 0, vel = 0, auto = 0, idle = 0, down = null, free = false, turning = false, raf = 0, last = 0;
    function mod(x) { return ((x % S) + S) % S; }
    function put() { A.use(spin); A.show(mod(ang)); }
    function tick(t) {
      raf = 0; var dt = last ? Math.min(0.05, (t - last) / 1000) : 0.016; last = t;
      if (!free && !down) {                       // the story goes on: back to where the sun picture stands, the short way round
        var g = Math.round(ang / S) * S, e = g - ang; ang += e * Math.min(1, dt * 11); vel = auto = 0;
        if (Math.abs(e) < 0.04) { ang = 0; turning = false; last = 0; A.use(A.reel); A.show(A.last); return; }
        put(); raf = requestAnimationFrame(tick); return;
      }
      if (!down) {
        idle += dt;
        if (Math.abs(vel) > 0.15) { ang += vel * dt; vel *= Math.exp(-dt * 2.4); idle = 0; }
        else { vel = 0; auto = clamp(auto + (idle > 0.9 ? dt * 0.9 : 0), 0, 1); ang += auto * auto * 1.5 * dt; }      // 9 degrees a second, coming up to speed gently
      }
      if (document.hidden || !near) { last = 0; return; }
      put(); raf = requestAnimationFrame(tick);
    }
    function wake() { if (!raf && (free || down || turning)) { turning = true; raf = requestAnimationFrame(tick); } }
    var near = false; if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { near = es[es.length - 1].isIntersecting; if (near && free) wake(); }).observe(box);
    document.addEventListener('visibilitychange', function () { if (!document.hidden && free) wake(); });
    box.addEventListener('pointerdown', function (e) { if (!free || (e.button && e.button > 0)) return; spin.load(); down = { x: e.clientX, id: e.pointerId, t: e.timeStamp }; vel = auto = idle = 0; try { box.setPointerCapture(e.pointerId); } catch (x) {} box.classList.add('is-held'); wake(); });
    box.addEventListener('pointermove', function (e) {
      if (!down || e.pointerId !== down.id) return; var dx = e.clientX - down.x, k = S / (box.clientWidth * 1.5), dt = Math.max(8, e.timeStamp - down.t);
      ang -= dx * k; vel = lerp(vel, -dx * k / dt * 1000, 0.5); down.x = e.clientX; down.t = e.timeStamp; if (Math.abs(dx) > 2 && hint) hint.classList.add('done');
    });
    ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(function (ev) { box.addEventListener(ev, function (e) { if (!down || e.pointerId !== down.id) return; if (e.timeStamp - down.t > 90) vel = 0; vel = clamp(vel, -70, 70); down = null; idle = 0; box.classList.remove('is-held'); }); });
    STRIPS.build = { last: A.last, load: A.load, size: function (w, ar) { A.size(w, ar); }, show: function (v) { if (v < A.last - 0.01) { turning = false; ang = 0; free = false; A.use(A.reel); A.show(v); } else if (!turning) A.show(A.last); },
      free: function (on) {                       // the story stands still on the finished roof: it may be turned
        if (on === free) return; free = on; box.classList.toggle('is-free', on); idle = 0; auto = 0; if (on && !SLOW) spin.load(); wake();
      } };
  })();

