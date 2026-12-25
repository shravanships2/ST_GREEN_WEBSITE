  /* ---------------- our work: the site photos move on by themselves; a swipe, a drag, the arrows or a name moves them too ----------------
     Phones: a strip that scrolls sideways and snaps (the browser's own scrolling, so it follows the finger). Wide screens: one large photo
     that wipes to the next, with the names as a list beside it. */
  var gallery = (function () {
    var root = el('gallery'); if (!root) return null;
    var track = el('glTrack'), cards = Array.prototype.slice.call(track.children), n = cards.length, now = el('glNow');
    var segs = Array.prototype.slice.call(root.querySelectorAll('.gl-rail b')), lines = cards.map(function (c) { return c.querySelector('.ln b'); });
    var phs = cards.map(function (c) { return c.querySelector('.gl-ph'); }), ims = phs.map(function (p) { return p.querySelector('img'); });
    var WIDE = window.matchMedia('(min-width:901px)'), DWELL = 4.6;      // seconds a photo stays
    var VIEW = !!(window.CSS && CSS.supports && CSS.supports('animation-timeline: view()'));      // then the cards' depth effect runs in CSS alone
    var i = 0, f = { v: 0 }, fill = null, held = { away: 'IntersectionObserver' in window }, busy = null, prog = false, settle = 0, raf = 0, lastW = window.innerWidth;
    function two(k) { return (k < 9 ? '0' : '') + (k + 1); }
    function paint() {                          // the line of the photo on show fills while it stays
      for (var k = 0; k < n; k++) {
        if (segs[k]) segs[k].style.transform = 'scaleX(' + (k < i ? 1 : k === i ? f.v : 0) + ')';
        if (lines[k]) lines[k].style.transform = 'scaleX(' + (k === i ? f.v : 0) + ')';
      }
    }
    function mark() { cards.forEach(function (c, k) { c.classList.toggle('on', k === i); }); now.textContent = two(i); paint(); }
    function idle() { for (var k in held) if (held[k]) return false; return true; }
    function stop() { if (fill) { fill.kill(); fill = null; } }
    function play() {
      stop();
      if (REDUCE || !window.gsap || !idle()) return;
      fill = gsap.to(f, { v: 1, duration: DWELL * (1 - f.v), ease: 'none', onUpdate: paint, onComplete: function () { fill = null; go(i + 1, 1); } });
    }
    function hold(why, on) { held[why] = !!on; if (idle()) play(); else stop(); }

    // wide screens: the next photo wipes in over the one on show, both drifting a little
    function wipe(from, to, dir) {
      if (busy) busy.progress(1);
      if (REDUCE || !window.gsap) return;
      var a = phs[from], b = phs[to];
      gsap.set(a, { zIndex: 1, visibility: 'visible' });
      gsap.set(b, { zIndex: 2, visibility: 'visible', clipPath: dir > 0 ? 'inset(0% 0% 0% 100% round 14px)' : 'inset(0% 100% 0% 0% round 14px)' });
      busy = gsap.timeline({ defaults: { duration: 1.05, ease: 'power3.inOut' }, onComplete: function () { gsap.set([a, b, ims[from], ims[to]], { clearProps: 'all' }); busy = null; } })
        .to(b, { clipPath: 'inset(0% 0% 0% 0% round 14px)' }, 0)
        .fromTo(ims[to], { xPercent: dir * 12, scale: 1.12 }, { xPercent: 0, scale: 1, duration: 1.25, ease: 'power3.out' }, 0)
        .to(ims[from], { xPercent: -dir * 8 }, 0);
    }
    // phones: where the strip must stand for a card to be in the middle, and which card is nearest the middle now
    function centre(k) { return cards[k].offsetLeft - (track.clientWidth - cards[k].offsetWidth) / 2; }
    function nearest() {
      var x = track.scrollLeft + track.clientWidth / 2, best = 0, bd = 1e9;
      cards.forEach(function (c, k) { var d = Math.abs(c.offsetLeft + c.offsetWidth / 2 - x); if (d < bd) { bd = d; best = k; } });
      return best;
    }
    function fx() {                             // the same depth effect where the browser cannot run it in CSS: side cards a little smaller and dimmer, the photo drifting in its frame
      if (VIEW || WIDE.matches || REDUCE || raf) return;
      raf = requestAnimationFrame(function () {
        raf = 0; var mid = track.scrollLeft + track.clientWidth / 2;
        cards.forEach(function (c, k) {
          var d = Math.max(-1, Math.min(1, (c.offsetLeft + c.offsetWidth / 2 - mid) / (c.offsetWidth + 12)));
          phs[k].style.transform = 'scale(' + (1 - Math.abs(d) * 0.07).toFixed(4) + ')'; phs[k].style.opacity = (1 - Math.abs(d) * 0.45).toFixed(3);
          ims[k].style.transform = 'translateX(' + (d * -7).toFixed(2) + '%) scale(1.15)';
        });
      });
    }
    function go(k, dir) {
      k = (k % n + n) % n;
      if (k === i) { play(); return; }
      var from = i; i = k; f.v = 0; mark();
      if (WIDE.matches) wipe(from, k, dir || (k > from ? 1 : -1));
      else { prog = true; track.scrollTo({ left: centre(k), behavior: REDUCE ? 'auto' : 'smooth' }); }
      play();
    }

    track.addEventListener('scroll', function () {
      if (WIDE.matches) return;
      if (!prog) { var k = nearest(); if (k !== i) { i = k; f.v = 0; mark(); } stop(); }      // the finger chose: the count follows it
      clearTimeout(settle);
      settle = setTimeout(function () { prog = false; if (!held.touch) play(); }, 160);
      fx();
    }, { passive: true });
    track.addEventListener('touchstart', function () { held.touch = true; prog = false; stop(); }, { passive: true });
    ['touchend', 'touchcancel'].forEach(function (ev) {
      track.addEventListener(ev, function () { held.touch = false; clearTimeout(settle); settle = setTimeout(function () { prog = false; play(); }, 260); }, { passive: true });
    });
    Array.prototype.forEach.call(root.querySelectorAll('[data-gl]'), function (b) { b.addEventListener('click', function () { var d = +b.getAttribute('data-gl'); go(i + d, d); }); });
    cards.forEach(function (c, k) { c.querySelector('figcaption').addEventListener('click', function () { if (WIDE.matches) go(k); }); });
    track.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') { e.preventDefault(); go(i + 1, 1); } else if (e.key === 'ArrowLeft') { e.preventDefault(); go(i - 1, -1); }
    });
    var down = null;                            // wide screens: the photo can be dragged or swiped sideways
    track.addEventListener('pointerdown', function (e) { if (WIDE.matches && e.target.closest('.gl-ph')) down = { x: e.clientX, y: e.clientY }; });
    window.addEventListener('pointerup', function (e) {
      if (!down) return; var dx = e.clientX - down.x, dy = e.clientY - down.y; down = null;
      if (Math.abs(dx) > 36 && Math.abs(dx) > Math.abs(dy)) go(i + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1);
    });
    window.addEventListener('pointercancel', function () { down = null; });

    // it waits while the mouse is over it, while a key has the focus in it, while it is off screen or the tab is hidden
    root.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') hold('hover', true); });
    root.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') hold('hover', false); });
    root.addEventListener('focusin', function (e) { var k = false; try { k = e.target.matches(':focus-visible'); } catch (x) {} hold('keys', k); });
    root.addEventListener('focusout', function () { hold('keys', false); });
    document.addEventListener('visibilitychange', function () { hold('hidden', document.hidden); });
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { hold('away', !es[es.length - 1].isIntersecting); }, { threshold: 0.3 }).observe(track);

    function relayout() {
      if (busy) busy.progress(1);
      phs.concat(ims).forEach(function (x) { x.style.transform = ''; x.style.opacity = ''; });
      if (!WIDE.matches) { prog = true; track.scrollLeft = centre(i); prog = false; fx(); }
      mark();
    }
    if (WIDE.addEventListener) WIDE.addEventListener('change', relayout); else if (WIDE.addListener) WIDE.addListener(relayout);
    window.addEventListener('resize', function () { if (window.innerWidth !== lastW) { lastW = window.innerWidth; relayout(); } });
    mark(); fx();
    busyWith.push(function (on) { hold('popup', on); });
    return { hold: hold, go: go };
  })();

