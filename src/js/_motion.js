  // first screen: the sun drifts down a little behind the plant as the page starts to move, and the one measurement draws itself
  var heroBox = document.querySelector('.hr-fig .shot-box');
  if (!REDUCE) {
    gsap.to('.hr-sun i', { yPercent: 30, ease: 'none', scrollTrigger: { trigger: '.hr', start: 'top top', end: 'bottom top', scrub: true } });
    gsap.set(heroBox, vars(figN.hero, 0));
    whenIn(function () { gsap.to(heroBox, { '--a0': 1, duration: 1.2, delay: 1.0, ease: 'power3.out' }); });
  }

  // the system: the statement reads itself in as it comes up the screen, then the five parts follow
  var syLine = el('syLine');
  if (!REDUCE) {
    syLine.innerHTML = syLine.textContent.split(' ').map(function (w) { return '<span>' + w + '</span>'; }).join(' ');
    gsap.fromTo(syLine.children, { opacity: 0.16 }, { opacity: 1, stagger: 0.1, ease: 'none', scrollTrigger: { trigger: syLine, start: 'top 88%', end: 'top 42%', scrub: 0.4 } });
    gsap.from('#syList li', { y: 30, autoAlpha: 0, duration: 0.8, stagger: 0.08, ease: 'power3.out', scrollTrigger: { trigger: '#syList', start: 'top 86%', once: true } });
  }

  /* ---------------- stories: parts that play through one screen (the plant, then the design software) ---------------- */
  var STORIES = Array.prototype.map.call(document.querySelectorAll('.stry'), function (root) {
    return { root: root, rail: Array.prototype.slice.call(root.querySelectorAll('.stry-rail li')), go: null,
      chs: Array.prototype.map.call(root.querySelectorAll('.ch'), function (ch) {
        return { el: ch, steady: ch.hasAttribute('data-steady'), head: [ch.querySelector('.eb'), ch.querySelector('.ch-h')], p: ch.querySelector('.ch-p'),
          rows: Array.prototype.slice.call(ch.querySelectorAll('.spec li')),
          shots: Array.prototype.map.call(ch.querySelectorAll('.shot'), function (s) {
            var b = s.querySelector('.shot-box');
            return { el: s, box: b, n: figN[b.getAttribute('data-fig')] || 0, over: b.querySelector('.over'), frames: Array.prototype.slice.call(b.querySelectorAll('.fr')),
              rise: Array.prototype.slice.call(b.querySelectorAll('[data-rise]')), clock: s.querySelector('.clock'), ar: +b.getAttribute('data-ar'),
              arS: +b.getAttribute('data-ar-s') || 0, ar0: b.style.getPropertyValue('--ar') };
          }) };
      }) };
  });
  function fitShots(S) {                          // the largest box of each picture's shape that fits its stage
    S.chs.forEach(function (c) {
      c.shots.forEach(function (s) {
        var ar = (S.root.classList.contains('is-swap') && s.arS) || s.ar;      // some pictures take a taller shape on small screens
        if (s.arS) s.box.style.setProperty('--ar', ar);
        s.box.style.setProperty('--bw', Math.floor(Math.min(s.el.clientWidth, s.el.clientHeight * ar)) + 'px');
      });
    });
  }
  function setClock(c, v) {                       // the day's clock: v is 0 at 9 AM and 1 at 3 PM
    var m = Math.round((540 + v * 360) / 5) * 5, h = Math.floor(m / 60), mm = m % 60;
    c.style.setProperty('--day', v.toFixed(4));
    c.querySelector('output').firstChild.nodeValue = (h > 12 ? h - 12 : h) + ':' + (mm < 10 ? '0' : '') + mm + (h < 12 ? ' AM' : ' PM');
  }
  function play(S, swap) {                        // builds one story's timeline; returns what undoes it
    var root = S.root, tl = gsap.timeline({ defaults: { ease: 'power2.out' } }), t = 0.2, marks = [];
    function lines(n, to, d) { var o = vars(n, to); o.duration = d; o.ease = 'none'; return o; }
    root.classList.add('is-live'); root.classList.toggle('is-swap', swap);
    S.chs.forEach(function (c, ci) {
      var t0 = t, copy = c.head.concat(c.p);
      gsap.set(c.rows, { autoAlpha: 0, y: 12 });
      c.shots.forEach(function (s, si) {
        gsap.set(s.box, vars(s.n, 0));
        if (s.rise.length) gsap.set(s.rise, { autoAlpha: 0, y: 46 });
        s.frames.forEach(function (f, i) { if (i) gsap.set(f, { autoAlpha: 0 }); });
        if ((ci || si) && !(c.steady && !si)) gsap.set(s.el, { autoAlpha: 0, scale: s.over && si ? 1 : 1.05 });
      });
      if (ci) {
        var p = S.chs[ci - 1], last = p.shots[p.shots.length - 1];
        gsap.set(c.el, { autoAlpha: 0 }); gsap.set(copy, { autoAlpha: 0, y: 28 });
        tl.to(last.box, lines(last.n, 0, 0.16), t)
          .to(p.head.concat(p.p, p.rows), { autoAlpha: 0, y: -22, duration: 0.3, stagger: 0.012, ease: 'power2.in' }, t);
        if (c.steady) {                           // the picture stays where it is: only the words change, then its next layer comes in
          tl.set(c.el, { autoAlpha: 1 }, t + 0.3).set(p.el, { autoAlpha: 0 }, t + 0.3)
            .to(copy, { autoAlpha: 1, y: 0, duration: 0.38, stagger: 0.05 }, t + 0.32);
          t += 0.5;
        } else {                                  // the part before leaves, this one arrives; they overlap for a moment, so the screen is never empty
          gsap.set(c.shots[0].el, { y: 30 });
          tl.to(last.el, { autoAlpha: 0, scale: 0.96, y: -24, duration: 0.36, ease: 'power2.in' }, t + 0.04)
            .set(c.el, { autoAlpha: 1 }, t + 0.24)
            .to(c.shots[0].el, { autoAlpha: 1, scale: 1, y: 0, duration: 0.52 }, t + 0.26)
            .to(copy, { autoAlpha: 1, y: 0, duration: 0.38, stagger: 0.05 }, t + 0.36)
            .set(p.el, { autoAlpha: 0 }, t + 0.46);
          t += 0.86;
        }
      }
      marks.push(t);
      var second = 0;                             // when the second picture of this part starts
      c.shots.forEach(function (s, si) {
        var day = { v: 0.5 }, tick = function () { setClock(s.clock, day.v); };
        if (si === 1) second = t;
        if (si) {                                 // the next picture of the same part
          var q = c.shots[si - 1];
          tl.to(q.box, lines(q.n, 0, 0.16), t);
          if (s.over) { tl.set(q.el, { autoAlpha: 0 }, t + 0.17).set(s.el, { autoAlpha: 1 }, t + 0.17); t += 0.2; }      // same camera: the picture stays and its outer layer lifts
          else { tl.to(q.el, { autoAlpha: 0, scale: 0.96, duration: 0.3, ease: 'power2.in' }, t + 0.1).to(s.el, { autoAlpha: 1, scale: 1, duration: 0.42 }, t + 0.24); t += 0.55; }
        }
        if (s.over) {
          tl.to(s.over, { autoAlpha: 0, duration: 0.5, ease: 'power1.inOut' }, t + 0.12);
          if (s.clock) tl.to(day, { v: 0, duration: 0.5, ease: 'power1.inOut', onUpdate: tick }, t + 0.12);              // the clock runs back from noon to the morning
          t += 0.55;
        }
        if (s.frames.length > 1) {                // the day plays: each frame fades in over the one before
          var each = 0.24, span = each * (s.frames.length - 1);
          s.frames.forEach(function (f, i) { if (i) tl.to(f, { autoAlpha: 1, duration: each, ease: 'none' }, t + 0.1 + (i - 1) * each); });
          if (s.clock) tl.to(day, { v: 1, duration: span, ease: 'none', onUpdate: tick }, t + 0.1);
          t += span + 0.1;
        }
        if (s.rise.length) { tl.to(s.rise, { autoAlpha: 1, y: 0, duration: 0.5, stagger: 0.14 }, t + 0.05); t += 0.4; }
        var step = 0.55 / Math.max(1, s.n);
        for (var i = 0; i < s.n; i++) { var o = {}; o['--a' + i] = 1; o.duration = Math.max(0.22, step * 1.5); tl.to(s.box, o, t + 0.08 + i * step); }
        t += c.shots.length === 1 ? 1.4 : 1;
      });
      // the figures of this part come in one by one while its pictures play
      var r0 = swap ? (second ? second + 0.3 : marks[ci] + 0.8) : marks[ci] + 0.4, r1 = t - 0.3;
      if (swap) tl.to(c.p, { autoAlpha: 0, y: -14, duration: 0.22, ease: 'power2.in' }, r0 - 0.26);
      c.rows.forEach(function (r, j) { tl.to(r, { autoAlpha: 1, y: 0, duration: 0.26 }, r0 + (r1 - r0) * j / c.rows.length); });
      var bar = S.rail[ci].querySelector('b'); gsap.set(bar, { scaleX: 0 });
      tl.to(bar, { scaleX: 1, duration: t - t0, ease: 'none' }, t0);
    });
    tl.to({}, { duration: 0.3 }, t);
    var W0 = window.innerWidth, H0 = window.innerHeight;
    function size() { root.style.setProperty('--len', Math.round(tl.duration() * 0.45 * H0) + 'px'); }      // how much scrolling the story takes: 0.45 of a screen per second of the timeline
    size(); fitShots(S);
    var trig = ScrollTrigger.create({ trigger: root, start: 'top top', end: 'bottom bottom', scrub: 0.6, animation: tl,
      onUpdate: function (self) { var now = self.progress * tl.duration(), k = 0; marks.forEach(function (m, i) { if (now >= m - 0.5) k = i; }); S.rail.forEach(function (li, i) { li.classList.toggle('on', i === k); }); } });
    S.go = function (i) { goTo(Math.round(trig.start + (trig.end - trig.start) * ((marks[i] + 0.95) / tl.duration()))); };
    function onResize() {                         // a phone's address bar sliding away is not a new layout; a turned phone or a resized window is
      if (Math.abs(window.innerWidth - W0) > 40 || Math.abs(window.innerHeight - H0) > 160) { W0 = window.innerWidth; H0 = window.innerHeight; size(); }
      fitShots(S);
    }
    window.addEventListener('resize', onResize);
    return function () {
      window.removeEventListener('resize', onResize);
      root.classList.remove('is-live', 'is-swap'); root.style.removeProperty('--len'); S.go = null;
      S.rail.forEach(function (li) { li.classList.remove('on'); });
      S.chs.forEach(function (c) { c.shots.forEach(function (s) { s.box.style.removeProperty('--bw'); if (s.arS) s.box.style.setProperty('--ar', s.ar0); if (s.clock) setClock(s.clock, 0.5); }); });
    };
  }
  var mm = gsap.matchMedia();
  mm.add({ live: '(prefers-reduced-motion: no-preference) and (min-height: 540px)', swap: '(max-width: 900px), (max-height: 660px)' }, function (ctx) {
    if (!ctx.conditions.live) return;             // short or reduced-motion screens read the parts as plain sections
    var undo = STORIES.map(function (S) { return play(S, ctx.conditions.swap); });      // swap: on small screens the paragraph gives way to the figures of the same part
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

  // our work: the three numbers count up the first time they come on screen
  if (!REDUCE) Array.prototype.forEach.call(document.querySelectorAll('[data-count]'), function (n) {
    var o = { v: 0 };
    gsap.to(o, { v: +n.getAttribute('data-count'), duration: 1.5, ease: 'power2.out', onUpdate: function () { n.textContent = Math.round(o.v); }, scrollTrigger: { trigger: n, start: 'top 90%', once: true } });
  });
