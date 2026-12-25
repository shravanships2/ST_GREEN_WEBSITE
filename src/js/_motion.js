  // first screen: the sun drifts down a little behind the plant as the page starts to move
  if (!REDUCE && document.querySelector('.hr-sun')) gsap.to('.hr-sun i', { yPercent: 30, ease: 'none', scrollTrigger: { trigger: '.hr', start: 'top top', end: 'bottom top', scrub: true } });

  // the system: the statement reads itself in as it comes up the screen, then the five parts follow
  var syLine = el('syLine'), syText = syLine ? syLine.textContent : '', syRun = null;
  function readIn() {
    if (!syLine) return; var s = LANG === 'hi' ? HI[flat(syText)] : syText; if (REDUCE) { syLine.textContent = s; return; }
    if (syRun) { if (syRun.scrollTrigger) syRun.scrollTrigger.kill(); syRun.kill(); }
    syLine.innerHTML = s.split(' ').map(function (w) { return '<span>' + w + '</span>'; }).join(' ');
    syRun = gsap.fromTo(syLine.children, { opacity: 0.16 }, { opacity: 1, stagger: 0.1, ease: 'none', scrollTrigger: syLine.tagName === 'H1' ? null : { trigger: syLine, start: 'top 88%', end: 'top 42%', scrub: 0.4 }, duration: 0.4, delay: 0.3 });
  }
  readIn(); relang.push(readIn);
  if (!REDUCE && el('syList')) {
    gsap.from('#syList li', { y: 30, autoAlpha: 0, duration: 0.8, stagger: 0.08, ease: 'power3.out', scrollTrigger: { trigger: '#syList', start: 'top 86%', once: true } });
  }

  /* ---------------- stories: parts that play through one screen (the system, then the 3D design) ----------------
     They play on every screen. Where the device asks for less motion the same pictures fade into each other and nothing flies about. */
  function list(root, q) { return Array.prototype.slice.call(root.querySelectorAll(q)); }
  var STORIES = Array.prototype.map.call(document.querySelectorAll('.stry'), function (root) {
    return { root: root, rail: list(root, '.stry-rail li'), go: null, brief: root.hasAttribute('data-brief'),      // brief: the front page's version, the same parts at a quicker pace
      chs: list(root, '.ch').map(function (ch) {
        return { el: ch, steady: ch.hasAttribute('data-steady'), copy: ch.querySelector('.ch-copy'), words: list(ch, '.ch-copy > *'),
          shots: list(ch, '.shot').map(function (s) {
            var b = s.querySelector('.shot-box'), z = (s.getAttribute('data-zoom') || '').split(' ').map(Number), k = b.querySelector('[data-strip]'), sn = k ? k.getAttribute('data-strip') : '';
            if (REDUCE && k && sn !== 'day') { k.parentNode.removeChild(k); k = null; }      // less motion: the finished picture stands there from the start
            return { el: s, box: b, n: figN[b.getAttribute('data-fig')] || 0, over: list(b, '.over'), lift: b.querySelector('.lift'), strip: k ? STRIPS[sn] : null, sname: sn, hint: b.querySelector('.hint'), rise: list(b, '[data-rise]'), say: list(b, '.say:not(.beat) > *'), beat: list(b, '.beat > *'),
              film: s.classList.contains('fl') ? list(s, '.fl-w span').concat(s.querySelector('.cap'), list(s, '.fl-n')) : null, clock: s.querySelector('.clock'), live: (b.querySelector('[data-live]') || { getAttribute: function () {} }).getAttribute('data-live'), zoom: z.length === 3 ? z : null,
              ar: +b.getAttribute('data-ar'), arS: +b.getAttribute('data-ar-s') || 0, bleed: +b.getAttribute('data-bleed') || 0, top: +b.getAttribute('data-top') || 0, ar0: b.style.getPropertyValue('--ar') };
          }) };
      }) };
  });
  function fit(S, swap) {                         // the largest box of each picture's shape that fits its stage; on small screens a picture may run off both sides
    var most = 0;
    if (swap) { S.root.style.removeProperty('--cph'); S.chs.forEach(function (c) { most = Math.max(most, c.copy.offsetHeight); }); S.root.style.setProperty('--cph', most + 'px'); }
    S.chs.forEach(function (c) {
      c.shots.forEach(function (s, i) {
        var w = s.el.clientWidth, h = s.el.clientHeight, ar = (swap && s.arS) || s.ar, bw, bh;
        if (s.arS) s.box.style.setProperty('--ar', ar);
        if (s.film) {                             // the film takes the whole stage, between tall and nearly square
          bw = Math.floor(Math.min(w, h * (swap ? 1.12 : h < 420 ? 0.88 : 1))); bh = Math.floor(Math.min(h, bw / s.ar));
          s.el.classList.toggle('is-inset', bw < w - 1);      // not as wide as its place: its sides melt too
          s.el.style.setProperty('--bw', bw + 'px'); s.el.style.setProperty('--bh', bh + 'px'); film.size(bw, bh, i && c.shots[i - 1].w, i && c.shots[i - 1].y); return;
        }
        bw = Math.floor(Math.min(w * (swap ? s.bleed || 0.92 : 1), h / (1 + s.top) * ar)); s.el.classList.toggle('is-inset', bw < w - 1); s.w = bw; s.y = Math.round(bw / ar * s.top / 2);
        if (s.strip) s.strip.size(bw, ar);
        s.box.style.setProperty('--bw', bw + 'px'); s.box.style.setProperty('--bx', bw > w ? Math.round((w - bw) / 2) + 'px' : '0px'); s.box.style.setProperty('--by', s.y + 'px');
      });
    });
  }
  function setClock(c, v) {                       // the day's clock: v is 0 at 9 AM and 1 at 3 PM
    var m = Math.round((540 + v * 360) / 5) * 5, h = Math.floor(m / 60), mm = m % 60;
    c.style.setProperty('--day', v.toFixed(4));
    var say = (h > 12 ? h - 12 : h) + ':' + (mm < 10 ? '0' : '') + mm + (h < 12 ? ' AM' : ' PM'), bar = c.querySelector('[role=slider]');
    c.querySelector('output').firstChild.nodeValue = say; bar.setAttribute('aria-valuenow', Math.round(v * 12)); bar.setAttribute('aria-valuetext', say);
  }
  function play(S, swap) {                        // builds one story's timeline; returns what undoes it
    var root = S.root, tl = gsap.timeline({ defaults: { ease: 'power2.out' } }), t = 0.2, marks = [], rests = [], zones = [], trig;
    var B = S.brief, PACE = B ? 0.25 : 0.42, L = B ? 0.72 : 1, AN = B ? 2.2 : 3.6, REST = B ? 0.55 : 1;      // the brief version: quicker parts, shorter rests, less scroll for each second
    function lines(n, to, d) { var o = vars(n, to); o.duration = d; o.ease = 'none'; return o; }
    root.classList.add('is-live'); root.classList.toggle('is-swap', swap);
    function ready(part, a, b) { zones.push({ a: a - 2.2, b: b + 1.6, on: function (v) { REELS.forEach(function (r) { if (r.part === part) r.sleep(!v, 'off'); }); } }); }      // the pictures of a part that is not near lie packed
    function leave(s, at) {                       // the picture on show goes: the camera moves in on one spot of it, or it simply steps back
      if (s.n) tl.to(s.box, lines(s.n, 0, 0.14), at);
      if (s.say.length) tl.to(s.say, { autoAlpha: 0, duration: 0.16, ease: 'none' }, at);
      if (s.film) tl.to(s.film, { autoAlpha: 0, duration: 0.16, ease: 'none' }, at);
      if (REDUCE) { tl.to(s.el, { autoAlpha: 0, duration: 0.3, ease: 'none' }, at + 0.1); return 0.26; }
      if (s.zoom) {
        gsap.set(s.box, { transformOrigin: s.zoom[0] * 100 + '% ' + s.zoom[1] * 100 + '%' });
        tl.to(s.box, { scale: s.zoom[2], duration: 0.62, ease: 'power2.in' }, at + 0.06).to(s.el, { autoAlpha: 0, duration: 0.3, ease: 'none' }, at + 0.36);
        return 0.5;                               // how long after `at` the next picture starts to show
      }
      tl.to(s.el, { autoAlpha: 0, scale: 0.96, y: -24, duration: 0.36, ease: 'power2.in' }, at + 0.04);
      return 0.26;
    }
    function arrive(s, at, after) {               // the next picture comes: still settling when the one before came in close
      gsap.set(s.el, { autoAlpha: 0 });
      if (REDUCE) { tl.to(s.el, { autoAlpha: 1, duration: 0.3, ease: 'none' }, at); return; }
      if (after) { gsap.set(s.box, { scale: 0.9 }); tl.to(s.el, { autoAlpha: 1, duration: 0.28, ease: 'none' }, at).to(s.box, { scale: 1, duration: 0.6 }, at); }
      else { gsap.set(s.el, { scale: 1.05, y: 30 }); tl.to(s.el, { autoAlpha: 1, scale: 1, y: 0, duration: 0.52 }, at); }
    }
    S.chs.forEach(function (c, ci) {
      var t0 = t;
      c.shots.forEach(function (s) {
        gsap.set(s.box, vars(s.n, 0));
        if (s.rise.length) gsap.set(s.rise, { autoAlpha: 0, y: REDUCE ? 0 : 46 });
        if (s.say.length) gsap.set(s.say, { autoAlpha: 0, y: 16 });
        if (s.lift) gsap.set(s.lift, { autoAlpha: 0 });
        if (s.strip) gsap.set(s.box, { '--end': 0 }); if (s.beat.length) gsap.set(s.beat, { autoAlpha: 0, y: REDUCE ? 0 : 14 });
        if (s.hint) gsap.set(s.hint, { autoAlpha: 0 });
      });
      if (ci) {
        var p = S.chs[ci - 1], last = p.shots[p.shots.length - 1];
        gsap.set(c.el, { autoAlpha: 0 }); gsap.set(c.words, { autoAlpha: 0, y: 26 });
        tl.to(p.words, { autoAlpha: 0, y: -20, duration: 0.28, stagger: 0.02, ease: 'power2.in' }, t);
        if (c.steady) {                           // the picture stays where it is: only the words change, then its next layer comes in
          if (last.n) tl.to(last.box, lines(last.n, 0, 0.16), t);
          tl.set(c.el, { autoAlpha: 1 }, t + 0.3).set(p.el, { autoAlpha: 0 }, t + 0.3).to(c.words, { autoAlpha: 1, y: 0, duration: 0.38, stagger: 0.05 }, t + 0.32);
          t += 0.5;
        } else {                                  // they overlap for a moment, so the screen is never empty
          var d = leave(last, t);
          tl.set(c.el, { autoAlpha: 1 }, t + d - 0.02);
          arrive(c.shots[0], t + d, !!last.zoom);
          tl.to(c.words, { autoAlpha: 1, y: 0, duration: 0.38, stagger: 0.05 }, t + d + 0.08).set(p.el, { autoAlpha: 0 }, t + d + 0.3);
          t += d + 0.5;
        }
      }
      marks.push(t);
      if (!ci && c.shots[0].over.length) t += 0.4;      // a story that opens on a covered picture shows it for a moment first
      c.shots.forEach(function (s, si) {
        var came = t, day = { v: 0.5 }, tick = function () { setClock(s.clock, day.v); if (s.strip) s.strip.show(day.v * s.strip.last); };
        if (si) {                                 // the next picture of the same part
          var q = c.shots[si - 1];
          if (s.film) {                           // the film starts on this very picture: its label goes, the picture stays under it until the camera is on its way
            if (q.n) tl.to(q.box, lines(q.n, 0, 0.16), t);
            gsap.set(s.el, { autoAlpha: 0 }); tl.to(s.el, { autoAlpha: 1, duration: REDUCE ? 0.3 : 0.01, ease: 'none' }, t + 0.18).set(q.el, { autoAlpha: 0 }, t + (REDUCE ? 0.5 : 0.9)); t += REDUCE ? 0.5 : 0.2;
          }
          else if (s.over.length) { if (q.n) tl.to(q.box, lines(q.n, 0, 0.16), t); gsap.set(s.el, { autoAlpha: 0 }); tl.set(q.el, { autoAlpha: 0 }, t + 0.17).set(s.el, { autoAlpha: 1 }, t + 0.17); t += 0.2; }      // same camera: the picture stays and its outer layer goes
          else { var e = leave(q, t); arrive(s, t + e, !!q.zoom); t += e + 0.4; }
        }
        if (s.lift) {                             // the panels lift off their structure
          tl.set(s.lift, { autoAlpha: 1 }, t + 0.1).to(s.over[0], { autoAlpha: 0, duration: 0.5 * L, ease: 'none' }, t + 0.16 * L)
            .to(s.lift, { yPercent: REDUCE ? 0 : -15, duration: 0.95 * L, ease: 'power1.inOut' }, t + 0.12).to(s.lift, { autoAlpha: 0, duration: 0.42 * L, ease: 'none' }, t + 0.66 * L);
          t += 0.95 * L;
        }
        if (s.film) { t = roll(s, t); ready('film', came, t); return; }
        if (s.sname === 'anchor' && s.strip) {    // drilled, filled, the rods set, the pillar on them: then the still picture takes over, sharper, with its label
          var an = { p: 0 }; tl.to(an, { p: s.strip.last, duration: AN, ease: 'none', onUpdate: function () { s.strip.show(an.p); } }, t + 0.05).to(s.box, { '--end': 1, duration: 0.14, ease: 'none' }, t + AN + 0.06);
          [[0, 21], [23, 40], [42, 50], [56, 63]].forEach(function (f, i) {      // one word for what is being done, from picture to picture
            var a = t + 0.05 + f[0] / 63 * AN, z = t + 0.05 + f[1] / 63 * AN; tl.to(s.beat[i], { autoAlpha: 1, y: 0, duration: 0.2 * L }, a).to(s.beat[i], { autoAlpha: 0, y: -10, duration: 0.14, ease: 'power2.in' }, z);
          }); t += AN + 0.26;
        }
        if (s.sname === 'build') {                // the plant goes up on the roof while the roof turns; then it stands there to be turned by hand
          if (s.strip) {
            var bu = { p: 0 }; tl.to(bu, { p: s.strip.last, duration: 2.9, ease: 'none', onUpdate: function () { s.strip.show(bu.p); } }, t + 0.05); t += 2.95;
            zones.push({ a: t, b: t + 2.1, on: s.strip.free }); tl.to(s.hint, { autoAlpha: 1, duration: 0.25, ease: 'none' }, t + 0.05).to(s.hint, { autoAlpha: 0, duration: 0.2, ease: 'none' }, t + 2); t += 0.35;
          }
          t += 0.6;
        }
        if (s.clock) {                            // the clock runs back from noon to the morning, then the day goes by; S.sun: where in the scroll the day lies, for the finger on the clock
          tl.to(day, { v: 0, duration: 0.55, ease: 'power1.inOut', onUpdate: tick }, t + 0.1); t += 0.7; S.sun = { a: t, d: 3 };
          tl.to(day, { v: 1, duration: 3, ease: 'none', onUpdate: tick }, t); t += 3;
        }
        if (s.rise.length) { tl.to(s.rise, { autoAlpha: 1, y: 0, duration: 0.5, stagger: 0.14 }, t + 0.05); t += 0.4; }
        if (s.say.length) { tl.to(s.say, { autoAlpha: 1, y: 0, duration: 0.36, stagger: 0.1 }, t + 0.02); t += 0.35; }
        for (var i = 0; i < s.n; i++) { var o = {}; o['--a' + i] = 1; o.duration = 0.42; tl.to(s.box, o, t + 0.05 + i * 0.16); }
        if (!si) rests.push(t + 0.5);             // where a link to this part stops: its first picture, label drawn
        t += (0.9 + (s.n ? 0.25 : 0) + (c.shots.length === 1 ? 0.35 : 0) + (s.live === 'wire' || s.live === 'inverter' ? 0.35 : 0)) * REST;
        if (s.sname) { ready(s.sname, came, t); if (s.sname === 'build') ready('spin', came, t); }
        if (s.live && !REDUCE) zones.push({ a: came - 0.3, b: ci === S.chs.length - 1 ? 1e6 : t + 0.3, on: ALIVE[s.live] });      // the last picture stays alive while the page moves on
      });
      var bar = S.rail[ci] && S.rail[ci].querySelector('b');
      if (bar) { gsap.set(bar, { scaleX: 0 }); tl.to(bar, { scaleX: 1, duration: t - t0, ease: 'none' }, t0); }
    });
    function roll(s, t) {                         // the film: it eases into every calm moment and rests there, so the scroll comes to a stop on a picture worth looking at
      var f = { p: REDUCE ? film.fly : 0, c: REDUCE ? 1 : 0 }, w1 = s.film[0], w2 = s.film[1], cap = s.film[2], pre = s.film[3], our = s.film[4];
      gsap.set([w1, w2], { autoAlpha: 0, y: 14 }); gsap.set([cap, pre, our], { autoAlpha: 0 }); gsap.set(s.box, { '--melt': REDUCE ? 1 : 0 });
      function draw() { film.show(f.p, f.c); }
      function to(m, d, stop) { tl.to(f, { p: stop ? film.stop(m) : film.at(m), duration: d, ease: 'sine.inOut', onUpdate: draw }, t); t += d; }      // a moment of the weather, or one of its resting places
      if (!REDUCE) {
        var FLY = B ? 1.7 : 2.2; tl.to(f, { p: film.fly, duration: FLY, ease: 'sine.inOut', onUpdate: draw }, t).to(s.box, { '--melt': 1, duration: 0.45, ease: 'none' }, t + 0.08);      // from the structure to its own front pillar
        t += FLY;
      } else tl.to(f, { p: film.fly, duration: 0.01, onUpdate: draw }, t);
      tl.to(our, { autoAlpha: 1, duration: 0.24, ease: 'none' }, t - 0.12);
      if (!REDUCE) { tl.to(f, { c: 1, duration: B ? 0.7 : 0.95, ease: 'power2.out', onUpdate: draw }, t + 0.1); t += B ? 0.55 : 0.85; }      // the other pillar comes in beside it
      tl.to(pre, { autoAlpha: 1, duration: 0.24, ease: 'none' }, t); t += B ? 0.22 : 0.42;
      if (B) {                                    // rain and rust, the scratch, the healing: in one go
        tl.to([w1, cap], { autoAlpha: 1, y: 0, duration: 0.3 }, t); to(2.12, 1.1); t += 0.22;
        tl.to(w1, { autoAlpha: 0, y: -12, duration: 0.2, ease: 'power2.in' }, t + 0.1).to(w2, { autoAlpha: 1, y: 0, duration: 0.3 }, t + 0.32);
        to(1, 1.0, true); t += 0.1; to(2, 1.25, true); t += 0.4; to(99, 0.75); t += 0.25; return t;
      }
      tl.to([w1, cap], { autoAlpha: 1, y: 0, duration: 0.34 }, t + 0.1);
      t += 0.1; to(2.12, 1.2); t += 0.34;         // rain on both: one rusts from its edge
      to(0, 0.85, true); t += 0.36;               // the sky clears
      tl.to(w1, { autoAlpha: 0, y: -12, duration: 0.2, ease: 'power2.in' }, t + 0.22).to(w2, { autoAlpha: 1, y: 0, duration: 0.32 }, t + 0.46);
      to(1, 1.55, true); t += 0.4;                  // the same scratch on both, and the camera goes in on it
      to(2, 1.6, true); t += 0.5;                     // one rusts, one closes
      to(99, 1.1); t += 0.5;                      // back out: years later
      return t;
    }
    tl.to({}, { duration: 0.3 }, t);
    var W0 = window.innerWidth, H0 = window.innerHeight;
    function size() { root.style.setProperty('--len', Math.round(tl.duration() * PACE * H0) + 'px'); }      // how much scrolling the story takes: 0.42 of a screen per second of the timeline, a quarter in the brief version
    size(); fit(S, swap); S.refit = function () { fit(S, swap); };
    if (zones.length) tl.eventCallback('onUpdate', function () { var n = tl.time(); zones.forEach(function (z) { var v = n >= z.a && n <= z.b; if (v !== z.v) z.on(z.v = v); }); });
    trig = ScrollTrigger.create({ trigger: root, start: 'top top', end: 'bottom bottom', scrub: 0.6, animation: tl,
      onUpdate: function (self) { var now = self.progress * tl.duration(), k = 0; marks.forEach(function (m, i) { if (now >= m - 0.5) k = i; }); S.rail.forEach(function (li, i) { li.classList.toggle('on', i === k); }); if (k && root.id === 'story' && STRIPS.anchor && !REDUCE) STRIPS.anchor.load(); } });
    S.go = function (i) { goTo(Math.round(trig.start + (trig.end - trig.start) * (rests[i] / tl.duration()))); };
    S.seek = function (time) { jump(trig.start + (trig.end - trig.start) * time / tl.duration()); };
    S.span = function () { return { a: trig.start, b: trig.end, v: (trig.end - trig.start) / tl.duration() }; };      // where the story lies on the page, and how much page one second of it is
    function onResize() {                         // a phone's address bar sliding away is not a new layout; a turned phone or a resized window is
      if (Math.abs(window.innerWidth - W0) > 40 || Math.abs(window.innerHeight - H0) > 160) { W0 = window.innerWidth; H0 = window.innerHeight; size(); }
      fit(S, swap);
    }
    window.addEventListener('resize', onResize);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { if (S.go) fit(S, swap); });
    return function () {
      window.removeEventListener('resize', onResize);
      root.classList.remove('is-live', 'is-swap'); root.style.removeProperty('--len'); root.style.removeProperty('--cph'); S.go = S.seek = S.span = S.sun = S.refit = null; zones.forEach(function (z) { z.on(false); });
      S.rail.forEach(function (li) { li.classList.remove('on'); });
      S.chs.forEach(function (c) { c.shots.forEach(function (s) { ['--bw', '--bh', '--bx', '--by', '--melt', '--end'].forEach(function (v) { s.box.style.removeProperty(v); s.el.style.removeProperty(v); }); if (s.arS) s.box.style.setProperty('--ar', s.ar0); if (s.clock) setClock(s.clock, 0.5); }); });
    };
  }
  // the words stand beside the picture on wide screens and on low ones (a phone held sideways), and under it everywhere else
  var mm = gsap.matchMedia();
  mm.add({ all: 'all', swap: '(max-width: 599px), (max-width: 900px) and (min-height: 541px)' }, function (ctx) {
    var undo = STORIES.map(function (S) { return play(S, ctx.conditions.swap); });
    return function () { undo.forEach(function (f) { f(); }); };
  });
  relang.push(function () { STORIES.forEach(function (S) { if (S.refit) S.refit(); }); ScrollTrigger.refresh(); });      // the words have another length now
  // the sun can be taken along its line by finger, mouse or arrow keys: the page follows, so the scroll and the sun never disagree
  STORIES.forEach(function (S) {
    S.chs.forEach(function (c) { c.shots.forEach(function (s) {
      if (!s.clock) return; var bar = s.clock.querySelector('[role=slider]'), on = false;
      function to(x) { var r = bar.getBoundingClientRect(), v = clamp((x - r.left - 7) / (r.width - 14), 0, 1); if (S.sun) S.seek(S.sun.a + S.sun.d * v); }
      bar.addEventListener('pointerdown', function (e) { if (!S.sun) return; on = true; try { bar.setPointerCapture(e.pointerId); } catch (x) {} s.clock.classList.add('is-held'); to(e.clientX); e.preventDefault(); });
      bar.addEventListener('pointermove', function (e) { if (on) to(e.clientX); });
      ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(function (ev) { bar.addEventListener(ev, function () { on = false; s.clock.classList.remove('is-held'); }); });
      bar.addEventListener('keydown', function (e) { var d = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1 }[e.key]; if (!d || !S.sun) return; e.preventDefault(); S.seek(S.sun.a + S.sun.d * clamp((+bar.getAttribute('aria-valuenow') + d) / 12, 0.001, 0.999)); });
    }); });
  });
  // the part links (in the list above the first story and on the rails) go to that part
  Array.prototype.forEach.call(document.querySelectorAll('[data-ch]'), function (a) {
    a.addEventListener('click', function (e) {
      var to = document.querySelector(a.getAttribute('href')); if (!to) return;
      e.preventDefault();
      var S = STORIES.filter(function (x) { return x.root.contains(to); })[0];
      if (S && S.go) S.go(+a.getAttribute('data-ch'));
      else goTo(Math.round(to.getBoundingClientRect().top + window.scrollY - 70));
    });
  });

  // our work: the three numbers count up the first time they come on screen
  if (!REDUCE) Array.prototype.forEach.call(document.querySelectorAll('[data-count]'), function (n) {
    var o = { v: 0 };
    gsap.to(o, { v: +n.getAttribute('data-count'), duration: 1.5, ease: 'power2.out', onUpdate: function () { n.textContent = Math.round(o.v); }, scrollTrigger: { trigger: n, start: 'top 90%', once: true } });
  });
