  // first screen: the sun drifts down a little behind the plant as the page starts to move
  if (!REDUCE) gsap.to('.hr-sun i', { yPercent: 30, ease: 'none', scrollTrigger: { trigger: '.hr', start: 'top top', end: 'bottom top', scrub: true } });

  // the system: the statement reads itself in as it comes up the screen, then the five parts follow
  var syLine = el('syLine');
  if (!REDUCE) {
    syLine.innerHTML = syLine.textContent.split(' ').map(function (w) { return '<span>' + w + '</span>'; }).join(' ');
    gsap.fromTo(syLine.children, { opacity: 0.16 }, { opacity: 1, stagger: 0.1, ease: 'none', scrollTrigger: { trigger: syLine, start: 'top 88%', end: 'top 42%', scrub: 0.4 } });
    gsap.from('#syList li', { y: 30, autoAlpha: 0, duration: 0.8, stagger: 0.08, ease: 'power3.out', scrollTrigger: { trigger: '#syList', start: 'top 86%', once: true } });
  }

  /* ---------------- stories: parts that play through one screen (the system, then the 3D design) ----------------
     They play on every screen. Where the device asks for less motion the same pictures fade into each other and nothing flies about. */
  function list(root, q) { return Array.prototype.slice.call(root.querySelectorAll(q)); }
  var STORIES = Array.prototype.map.call(document.querySelectorAll('.stry'), function (root) {
    return { root: root, rail: list(root, '.stry-rail li'), go: null,
      chs: list(root, '.ch').map(function (ch) {
        return { el: ch, steady: ch.hasAttribute('data-steady'), copy: ch.querySelector('.ch-copy'), words: list(ch, '.ch-copy > *'),
          shots: list(ch, '.shot').map(function (s) {
            var b = s.querySelector('.shot-box'), z = (s.getAttribute('data-zoom') || '').split(' ').map(Number);
            return { el: s, box: b, n: figN[b.getAttribute('data-fig')] || 0, over: list(b, '.over'), lift: b.querySelector('.lift'), frames: list(b, '.fr'), rise: list(b, '[data-rise]'), say: list(b, '.say > *'),
              film: s.classList.contains('fl') ? list(s, '.fl-w span').concat(s.querySelector('.cap'), list(s, '.fl-n')) : null, clock: s.querySelector('.clock'), zoom: z.length === 3 ? z : null,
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
        s.box.style.setProperty('--bw', bw + 'px'); s.box.style.setProperty('--bx', bw > w ? Math.round((w - bw) / 2) + 'px' : '0px'); s.box.style.setProperty('--by', s.y + 'px');
      });
    });
  }
  function setClock(c, v) {                       // the day's clock: v is 0 at 9 AM and 1 at 3 PM
    var m = Math.round((540 + v * 360) / 5) * 5, h = Math.floor(m / 60), mm = m % 60;
    c.style.setProperty('--day', v.toFixed(4));
    c.querySelector('output').firstChild.nodeValue = (h > 12 ? h - 12 : h) + ':' + (mm < 10 ? '0' : '') + mm + (h < 12 ? ' AM' : ' PM');
  }
  function play(S, swap) {                        // builds one story's timeline; returns what undoes it
    var root = S.root, tl = gsap.timeline({ defaults: { ease: 'power2.out' } }), t = 0.2, marks = [], rests = [];
    function lines(n, to, d) { var o = vars(n, to); o.duration = d; o.ease = 'none'; return o; }
    root.classList.add('is-live'); root.classList.toggle('is-swap', swap);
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
        s.frames.forEach(function (f, i) { if (i) gsap.set(f, { autoAlpha: 0 }); });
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
        var day = { v: 0.5 }, tick = function () { setClock(s.clock, day.v); };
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
          tl.set(s.lift, { autoAlpha: 1 }, t + 0.1).to(s.over[0], { autoAlpha: 0, duration: 0.5, ease: 'none' }, t + 0.16)
            .to(s.lift, { yPercent: REDUCE ? 0 : -15, duration: 0.95, ease: 'power1.inOut' }, t + 0.12).to(s.lift, { autoAlpha: 0, duration: 0.42, ease: 'none' }, t + 0.66);
          t += 0.95;
        } else if (s.over.length) {
          tl.to(s.over, { autoAlpha: 0, duration: 0.5, ease: 'power1.inOut' }, t + 0.12);
          if (s.clock) tl.to(day, { v: 0, duration: 0.5, ease: 'power1.inOut', onUpdate: tick }, t + 0.12);              // the clock runs back from noon to the morning
          t += 0.55;
        }
        if (s.film) { t = roll(s, t); return; }
        if (s.frames.length > 1) {                // the day plays: each frame fades in over the one before
          var each = 0.24, span = each * (s.frames.length - 1);
          s.frames.forEach(function (f, i) { if (i) tl.to(f, { autoAlpha: 1, duration: each, ease: 'none' }, t + 0.1 + (i - 1) * each); });
          if (s.clock) tl.to(day, { v: 1, duration: span, ease: 'none', onUpdate: tick }, t + 0.1);
          t += span + 0.1;
        }
        if (s.rise.length) { tl.to(s.rise, { autoAlpha: 1, y: 0, duration: 0.5, stagger: 0.14 }, t + 0.05); t += 0.4; }
        if (s.say.length) { tl.to(s.say, { autoAlpha: 1, y: 0, duration: 0.36, stagger: 0.1 }, t + 0.02); t += 0.35; }
        for (var i = 0; i < s.n; i++) { var o = {}; o['--a' + i] = 1; o.duration = 0.42; tl.to(s.box, o, t + 0.05 + i * 0.16); }
        if (!si) rests.push(s.frames.length > 1 ? marks[ci] + 1 : t + 0.5);      // where a link to this part stops: its first picture, label drawn
        t += 0.9 + (s.n ? 0.25 : 0) + (c.shots.length === 1 ? 0.35 : 0);
      });
      var bar = S.rail[ci] && S.rail[ci].querySelector('b');
      if (bar) { gsap.set(bar, { scaleX: 0 }); tl.to(bar, { scaleX: 1, duration: t - t0, ease: 'none' }, t0); }
    });
    function roll(s, t) {                         // the film: it eases into every calm moment and rests there, so the scroll comes to a stop on a picture worth looking at
      var f = { p: REDUCE ? film.fly : 0, c: REDUCE ? 1 : 0 }, w1 = s.film[0], w2 = s.film[1], cap = s.film[2], pre = s.film[3], our = s.film[4];
      gsap.set([w1, w2], { autoAlpha: 0, y: 14 }); gsap.set([cap, pre, our], { autoAlpha: 0 }); gsap.set(s.box, { '--melt': REDUCE ? 1 : 0 });
      function draw() { film.show(f.p, f.c); }
      function to(m, d) { tl.to(f, { p: film.at(m), duration: d, ease: 'sine.inOut', onUpdate: draw }, t); t += d; }
      if (!REDUCE) {
        tl.to(f, { p: film.fly, duration: 2.2, ease: 'sine.inOut', onUpdate: draw }, t).to(s.box, { '--melt': 1, duration: 0.45, ease: 'none' }, t + 0.08);      // from the structure to its own front pillar
        t += 2.2;
      } else tl.to(f, { p: film.fly, duration: 0.01, onUpdate: draw }, t);
      tl.to(our, { autoAlpha: 1, duration: 0.24, ease: 'none' }, t - 0.12);
      if (!REDUCE) { tl.to(f, { c: 1, duration: 0.95, ease: 'power2.out', onUpdate: draw }, t + 0.1); t += 0.85; }      // the other pillar comes in beside it
      tl.to(pre, { autoAlpha: 1, duration: 0.24, ease: 'none' }, t); t += 0.42;
      tl.to([w1, cap], { autoAlpha: 1, y: 0, duration: 0.34 }, t + 0.1);
      t += 0.1; to(3.0, 1.8); t += 0.16;          // rain on both: one rusts from its edge
      tl.to(w1, { autoAlpha: 0, y: -12, duration: 0.2, ease: 'power2.in' }, t + 0.22).to(w2, { autoAlpha: 1, y: 0, duration: 0.32 }, t + 0.46);
      to(4.62, 1.55); t += 0.22;                  // the same scratch on both, and the camera goes in on it
      to(7.0, 1.6); t += 0.5;                     // one rusts, one closes
      to(99, 1.1); t += 0.5;                      // back out: years later
      return t;
    }
    tl.to({}, { duration: 0.3 }, t);
    var W0 = window.innerWidth, H0 = window.innerHeight;
    function size() { root.style.setProperty('--len', Math.round(tl.duration() * 0.42 * H0) + 'px'); }      // how much scrolling the story takes: 0.42 of a screen per second of the timeline
    size(); fit(S, swap);
    var trig = ScrollTrigger.create({ trigger: root, start: 'top top', end: 'bottom bottom', scrub: 0.6, animation: tl,
      onUpdate: function (self) { var now = self.progress * tl.duration(), k = 0; marks.forEach(function (m, i) { if (now >= m - 0.5) k = i; }); S.rail.forEach(function (li, i) { li.classList.toggle('on', i === k); }); } });
    S.go = function (i) { goTo(Math.round(trig.start + (trig.end - trig.start) * (rests[i] / tl.duration()))); };
    function onResize() {                         // a phone's address bar sliding away is not a new layout; a turned phone or a resized window is
      if (Math.abs(window.innerWidth - W0) > 40 || Math.abs(window.innerHeight - H0) > 160) { W0 = window.innerWidth; H0 = window.innerHeight; size(); }
      fit(S, swap);
    }
    window.addEventListener('resize', onResize);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { if (S.go) fit(S, swap); });
    return function () {
      window.removeEventListener('resize', onResize);
      root.classList.remove('is-live', 'is-swap'); root.style.removeProperty('--len'); root.style.removeProperty('--cph'); S.go = null;
      S.rail.forEach(function (li) { li.classList.remove('on'); });
      S.chs.forEach(function (c) { c.shots.forEach(function (s) { ['--bw', '--bh', '--bx', '--by', '--melt'].forEach(function (v) { s.box.style.removeProperty(v); s.el.style.removeProperty(v); }); if (s.arS) s.box.style.setProperty('--ar', s.ar0); if (s.clock) setClock(s.clock, 0.5); }); });
    };
  }
  // the words stand beside the picture on wide screens and on low ones (a phone held sideways), and under it everywhere else
  var mm = gsap.matchMedia();
  mm.add({ all: 'all', swap: '(max-width: 599px), (max-width: 900px) and (min-height: 541px)' }, function (ctx) {
    var undo = STORIES.map(function (S) { return play(S, ctx.conditions.swap); });
    return function () { undo.forEach(function (f) { f(); }); };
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

  // with every plant: the sun moves along the five years
  var evLine = el('evLine');
  if (evLine && !REDUCE) gsap.fromTo(evLine, { '--y': 0 }, { '--y': 1, ease: 'none', scrollTrigger: { trigger: evLine, start: 'top 86%', end: 'top 40%', scrub: 0.5 } });

  // our work: the three numbers count up the first time they come on screen
  if (!REDUCE) Array.prototype.forEach.call(document.querySelectorAll('[data-count]'), function (n) {
    var o = { v: 0 };
    gsap.to(o, { v: +n.getAttribute('data-count'), duration: 1.5, ease: 'power2.out', onUpdate: function () { n.textContent = Math.round(o.v); }, scrollTrigger: { trigger: n, start: 'top 90%', once: true } });
  });
