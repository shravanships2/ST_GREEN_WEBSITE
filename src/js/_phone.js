
  /* ---------------- the 3D design on a client's phone ----------------
     One timeline: the message comes in, the page opens, the house stands up out of the glass and is built, the sun goes over it, the
     units grow, the design is approved. settings.js says who plays it: 'loop' the clock, 'scroll' the visitor's scrolling, 'picture'
     nobody (it stands at its end, every card out). All places are in hundredths of the phone's width, counted from its middle. */
  var PHONE3D = window.__phone3d = (function () {
    var root = el('design'), pz = el('phone'); if (!root || !pz) return null;
    var q = function (s) { return pz.querySelector(s); }, rig = q('.pz-rig'), tilt = q('.pz-tilt'), house = q('.pz-house'), pic = q('.pz-house > img'), note = q('.pz-note'), turnC = q('.pz-turn'), sunC = q('.pz-sun'), unitsC = q('.pz-units'), sign = q('.pz-sign');
    var lock = q('.pz-lock'), page = q('.pz-page'), roll = q('.pz-roll'), bars = all('.pz-bars i', pz), btns = all('[data-step]', root), lis = btns.map(function (b) { return b.parentNode; }), fills = lis.map(function (l) { return l.querySelector('em'); });
    var clock = el('pzClock'), when = el('pzWhen'), units = el('pzUnits'), pause = el('pzPause');
    var H = onPage(q('[data-strip="pop"]'), { home: 'design', part: 'pop', w: 760, near: 10, keep: 9 }), DAY = Reel('popday', { home: 'design', part: 'popday', near: 13, keep: 1, got: function () { if (st.d >= 0) H.again(); } });
    var st = { b: 0, d: -1, n: 0 }, AT = [0, 2.1, 6.9, 11.1, 14.1], END = 18.3, BUILD = PACKS.pop[1] - 1, tl = null, trig = null, u = 3, W0 = 0, now = -1;
    var asked = { loop: 1, scroll: 1, picture: 1 }[SET.design3d] ? SET.design3d : 'loop', mode = '';
    (function () { var d = new Date(), h = d.getHours(), m = d.getMinutes(); el('pzTime').textContent = (h % 12 || 12) + ':' + (m < 10 ? '0' : '') + m; el('pzDate').textContent = d.toLocaleDateString('en-IN', { weekday: 'long', day: 'numeric', month: 'long' }); })();

    function draw() {
      if (st.d >= 0) { H.use(DAY); H.show(st.d); } else { H.use(H.reel); H.show(st.b); }
    }
    function tell() {                             // the clock on the card and on the phone, from the place of the sun
      var v = st.d < 0 ? 0.5 : st.d / 12, m = Math.round((540 + v * 360) / 10) * 10, h = Math.floor(m / 60), mm = m % 60, s = (h > 12 ? h - 12 : h) + (mm ? ':' + (mm < 10 ? '0' : '') + mm : '') + (h < 12 ? ' AM' : ' PM');
      if (clock.textContent !== s) { clock.textContent = s; when.textContent = s.toLowerCase(); } sunC.style.setProperty('--day', v.toFixed(4));
    }
    function count() { units.textContent = (Math.round(st.n / 10) * 10).toLocaleString('en-IN'); }
    function step(t) {                            // which of the five lines is on, and how far it has come
      var k = 0; while (k < 4 && t >= AT[k + 1]) k++;
      if (k !== now) { now = k; lis.forEach(function (l, i) { l.classList.toggle('on', i === k); }); }
      fills.forEach(function (f, i) { f.style.transform = 'scaleX(' + (i < k ? 1 : i > k ? 0 : clamp((t - AT[k]) / ((AT[k + 1] || END) - AT[k]), 0, 1)).toFixed(3) + ')'; });
    }

    function build() {
      if (tl) { tl.kill(); tl = null; } if (trig) { trig.kill(); trig = null; }
      var small = pz.clientWidth < 520, loop = mode === 'loop'; u = rig.offsetWidth / 100; W0 = window.innerWidth;
      root.classList.toggle('is-small', small);
      H.size(house.offsetWidth * (small ? 1.5 : 1.55), 900 / 800);
      var P = small ? {
        note: { x: 0, y: -46, s: 1.1 }, house: { y: -45, s: 1.48 }, low: { y: -53, s: 1.32 }, turn: { x: 15, y: 20, s: 1.02, z: 50 }, sun: { x: 0, y: 46, s: 1.15 }, units: { x: 0, y: 44, s: 1.15 }, sign: { x: 0, y: 44, s: 1.15 }
      } : {
        note: { x: -44, y: -58, p: { x: -91, y: -96, s: 0.76 } }, house: { y: -44, s: 1.48 }, low: { y: -50, s: 1.28 }, turn: { x: 84, y: -84, z: 46, p: { x: 92, y: -84, s: 0.88 } },
        sun: { x: 60, y: 22, p: { x: 92, y: -4, s: 0.80 } }, units: { x: -56, y: 40, p: { x: -90, y: 34, s: 0.80 } }, sign: { x: 56, y: 62 }
      };
      gsap.set([note, turnC, sunC, unitsC, sign, house], { xPercent: -50, yPercent: -50, autoAlpha: 0 });
      gsap.set(lock, { autoAlpha: 1, scale: 1 }); gsap.set(page, { autoAlpha: 0, y: 5 * u }); gsap.set(roll, { yPercent: 0 }); gsap.set(bars, { scaleY: 0 });
      st.b = 0; st.d = -1; st.n = 0; draw(); tell(); count();
      tl = gsap.timeline({ paused: true, defaults: { ease: 'power2.out' }, onUpdate: function () { step(Math.min(this.time(), END)); } });
      function out(c, t, p, y0) {                 // a part of the page comes out of the glass, towards us
        gsap.set(c, { x: 0, y: y0 * u, z: 1, scale: 0.7 });
        tl.to(c, { autoAlpha: 1, duration: 0.18, ease: 'none' }, t).to(c, { x: p.x * u, y: p.y * u, z: (p.z || 32) * u, scale: p.s || 1, duration: 0.9, ease: 'back.out(1.35)' }, t);
      }
      function away(c, t, p) {                    // it makes room: to its place beside the phone, or back into it
        if (p.p) tl.to(c, { x: p.p.x * u, y: p.p.y * u, z: 10 * u, scale: p.p.s, duration: 0.9, ease: 'power2.inOut' }, t);
        else tl.to(c, { autoAlpha: 0, z: 2, scale: 0.78, duration: 0.42, ease: 'power2.in' }, t);
      }
      function lean(t, d, y, x) { tl.to(rig, { rotationY: y, rotationX: x === undefined ? 5 : x, duration: d, ease: 'sine.inOut' }, t); }
      gsap.set(rig, { rotationY: small ? -15 : -20, rotationX: 7, rotationZ: 0 });

      // it lands on WhatsApp; a tap opens it
      lean(0, 1.8, small ? -7 : -10); out(note, 0.35, P.note, -30);
      tl.fromTo('.pz-tap', { scale: 0.2, autoAlpha: 0.9 }, { scale: 1, autoAlpha: 0, duration: 0.6, ease: 'power1.out', immediateRender: false }, 1.72).to(note, { scale: 0.95 * (P.note.s || 1), duration: 0.12 }, 1.68).to(note, { scale: P.note.s || 1, duration: 0.18 }, 1.8);
      tl.to(lock, { autoAlpha: 0, scale: 1.06, duration: 0.4, ease: 'none' }, 1.95).to(page, { autoAlpha: 1, y: 0, duration: 0.5 }, 1.98); away(note, 2.05, P.note);
      // the house stands up out of the glass; the plant goes up on its roof while it turns
      gsap.set(house, { x: 0, y: -55 * u, z: 1, scale: 0.6 });
      tl.to(house, { autoAlpha: 1, duration: 0.3, ease: 'none' }, 2.1).to(house, { y: P.house.y * u, z: 40 * u, scale: P.house.s, duration: 1.25, ease: 'power3.out' }, 2.3);
      tl.to(st, { b: BUILD, duration: 4.1, ease: 'sine.inOut', onUpdate: draw }, 2.45); lean(2.0, 4.6, small ? 8 : 12, 4); out(turnC, 3.9, P.turn, -60);
      // the sun goes over it
      away(turnC, 6.8, P.turn); tl.to(house, { y: P.low.y * u, scale: P.low.s, z: 30 * u, duration: 0.9, ease: 'power2.inOut' }, 6.9).to(roll, { yPercent: -25, duration: 0.8, ease: 'power2.inOut' }, 6.9);
      out(sunC, 7.05, P.sun, 40); lean(6.9, 1.6, small ? -6 : -9);
      tl.set(st, { d: 6 }, 7.0).to(st, { d: 0, duration: 0.7, ease: 'power1.inOut', onUpdate: function () { draw(); tell(); } }, 7.05).to(st, { d: 12, duration: 2.7, ease: 'sine.inOut', onUpdate: function () { draw(); tell(); } }, 7.95);
      // the units, month by month
      away(sunC, 11.0, P.sun); tl.to(roll, { yPercent: -50, duration: 0.8, ease: 'power2.inOut' }, 11.0).to(st, { d: 6, duration: 1.1, ease: 'sine.inOut', onUpdate: function () { draw(); tell(); } }, 11.1);
      out(unitsC, 11.15, P.units, 40); lean(11.0, 1.8, small ? 6 : 9);
      tl.to(bars, { scaleY: 1, duration: 0.6, stagger: 0.05, ease: 'power3.out' }, 11.45).to(st, { n: 8180, duration: 1.2, ease: 'power2.out', onUpdate: count }, 11.45);
      // approved, with a name
      away(unitsC, 14.0, P.units); tl.to(roll, { yPercent: -75, duration: 0.8, ease: 'power2.inOut' }, 14.0); out(sign, 14.15, P.sign, 40); lean(14.0, 2.2, small ? -4 : -6);
      tl.fromTo(sign.querySelector('path'), { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 1.3, ease: 'power1.inOut' }, 14.95).to('.pz-go', { scale: 0.95, duration: 0.1 }, 16.4).to('.pz-go', { scale: 1, duration: 0.35, ease: 'back.out(2)' }, 16.5)
        .fromTo('.pz-go', { '--ok': 0 }, { '--ok': 1, duration: 0.3, ease: 'none' }, 16.5).fromTo(sign.querySelector('.pz-go path'), { strokeDasharray: 24, strokeDashoffset: 24 }, { strokeDashoffset: 0, duration: 0.4 }, 16.65);
      tl.to({}, { duration: 0.01 }, END - 0.01);
      if (loop) {                                 // and from the beginning
        tl.to([sign, unitsC, sunC, turnC, note, house], { autoAlpha: 0, duration: 0.5, ease: 'power1.in', overwrite: false }, END).to(page, { autoAlpha: 0, duration: 0.4, ease: 'none' }, END + 0.25).to(lock, { autoAlpha: 1, scale: 1, duration: 0.45, ease: 'none' }, END + 0.3);
        lean(END, 1.1, small ? -15 : -20, 7); tl.to({}, { duration: 0.2 }, END + 1.0); tl.repeat(-1);
      }
    }

    var why = { off: true, tab: document.hidden, busy: false, hand: false };
    function go() { if (!tl) return; var stop = false; for (var k in why) if (why[k]) stop = true; if (mode === 'loop') tl[stop ? 'pause' : 'play'](); }
    function set(m) {                             // from one way of playing to another: also used by the preview's switch
      m = REDUCE ? 'picture' : m; if (m === mode) return; mode = m; root.classList.toggle('is-scroll', m === 'scroll'); root.classList.toggle('is-still', m === 'picture'); root.classList.toggle('is-loop', m === 'loop'); fresh();
    }
    function fresh() {
      var was = tl && mode === 'loop' ? tl.time() : 0; build();
      if (mode === 'scroll') trig = ScrollTrigger.create({ trigger: root, start: 'top top', end: 'bottom bottom', scrub: 0.6, animation: tl });
      else if (mode === 'picture') { tl.time(END - 0.02); tl.pause(); lis.forEach(function (l) { l.classList.remove('on'); }); }
      else { tl.time(Math.min(was, END - 0.1)); step(tl.time()); go(); }
      ScrollTrigger.refresh();
    }
    set(asked);
    window.addEventListener('resize', function () { if (Math.abs(window.innerWidth - W0) > 1 || Math.abs(rig.offsetWidth / 100 - u) > 0.02) fresh(); });
    seen(pz, function (on) { why.off = !on; go(); }, { threshold: 0.25 });
    document.addEventListener('visibilitychange', function () { why.tab = document.hidden; go(); });
    busyWith.push(function (on) { why.busy = on; go(); });
    pause.addEventListener('click', function () { why.hand = !why.hand; pause.classList.toggle('on', why.hand); name(); go(); });
    function name() { pause.setAttribute('aria-pressed', String(why.hand)); pause.setAttribute('aria-label', tr(why.hand ? 'Play' : 'Pause')); }
    relang.push(name);
    btns.forEach(function (b, i) { b.addEventListener('click', function () {
      var t = AT[i] + (i ? 0.05 : 0); if (mode === 'scroll' && trig) goTo(Math.round(trig.start + (trig.end - trig.start) * (t + 1.2) / tl.duration())); else if (mode === 'loop') { why.hand = false; pause.classList.remove('on'); name(); tl.time(t); go(); }
    }); });
    if (!REDUCE) (function () {                  // a finger or the mouse takes hold of the phone and turns it, with everything that stands out of it; let go, it swings back
      var hold = q('.pz-hold'), v = { d: 0 }, id = null, x0 = 0, from = 0, far = false, back = null;
      function put() { hold.style.transform = v.d ? 'rotateY(' + v.d.toFixed(2) + 'deg)' : ''; }
      pz.addEventListener('pointerdown', function (e) { if (e.target.closest('button') || e.button || id !== null) return; id = e.pointerId; x0 = e.clientX; far = false; if (back) back.kill(); from = 52 * Math.atanh(clamp(v.d / 52, -0.97, 0.97)); });
      window.addEventListener('pointermove', function (e) {
        if (e.pointerId !== id) return; var dx = e.clientX - x0; if (!far && Math.abs(dx) < 5) return;
        if (!far) { far = true; x0 = e.clientX; dx = 0; pz.classList.add('is-held'); try { pz.setPointerCapture(id); } catch (x) {} }
        v.d = 52 * Math.tanh((from + dx * 0.34) / 52); put();
      }, { passive: true });
      ['pointerup', 'pointercancel'].forEach(function (ev) { window.addEventListener(ev, function (e) { if (e.pointerId !== id) return; id = null; pz.classList.remove('is-held'); back = gsap.to(v, { d: 0, duration: 1.6, ease: 'elastic.out(1, 0.5)', onUpdate: put }); }); });
    })();
    if (window.matchMedia('(hover:hover) and (pointer:fine)').matches && !REDUCE) {      // it follows the mouse a little
      var ry = gsap.quickTo(tilt, 'rotationY', { duration: 0.9, ease: 'power2.out' }), rx = gsap.quickTo(tilt, 'rotationX', { duration: 0.9, ease: 'power2.out' });
      root.addEventListener('pointermove', function (e) { ry((e.clientX / window.innerWidth - 0.5) * 9); rx(-(e.clientY / window.innerHeight - 0.5) * 6); });
      root.addEventListener('pointerleave', function () { ry(0); rx(0); });
    }
    nearing(root, '130% 0px', function () { H.load(); DAY.load(); });
    new IntersectionObserver(function (es) { var on = es[es.length - 1].isIntersecting; REELS.forEach(function (r) { if (r.home === 'design') r.sleep(!on, 'far'); }); }, { rootMargin: '100% 0px' }).observe(root);
    return { set: set, mode: function () { return mode; }, tl: function () { return tl; } };
  })();
