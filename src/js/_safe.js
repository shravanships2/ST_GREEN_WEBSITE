
  /* ---------------- pictures below the first screen: held back at first, then fetched and decoded one by one, in page order ---------------- */
  var warmed = false;
  function warm() {
    if (warmed) return; warmed = true;
    if (typeof film !== 'undefined' && film) film.first();
    var ims = all('img[data-src]');
    (function next(i) {
      var im = ims[i]; if (!im) return;
      var go = function () { if (im.decode) im.decode().then(function () { next(i + 1); }, function () { next(i + 1); }); else next(i + 1); };
      im.loading = 'eager';
      if (im.hasAttribute('data-srcset')) im.srcset = im.getAttribute('data-srcset');
      im.src = im.getAttribute('data-src'); im.removeAttribute('data-src'); im.removeAttribute('data-srcset');
      if (im.complete && im.naturalWidth) go(); else { im.addEventListener('load', go, { once: true }); im.addEventListener('error', function () { next(i + 1); }, { once: true }); }
    })(0);
  }
  if (document.readyState === 'complete') setTimeout(warm, 1200); else window.addEventListener('load', function () { setTimeout(warm, 1200); });
  // once: f is called when the node comes within a margin of the screen, and never again
  function nearing(node, margin, f) {
    if (!node) return; if (!('IntersectionObserver' in window)) return f();
    var o = new IntersectionObserver(function (es) { if (es.some(function (e) { return e.isIntersecting; })) { o.disconnect(); f(); } }, { rootMargin: margin }); o.observe(node);
  }
  nearing(el('story') || el('plan'), '60% 0px', warm);
  nearing(el('story'), '45% 0px', function () { if (typeof film !== 'undefined' && film && document.querySelector('.st5.is-live')) film.load(); });      // the film is fetched only when somebody is about to reach it
  if ('IntersectionObserver' in window) ['story', 'plan'].forEach(function (id) {      // a story far away lets go of the pictures it keeps ready, and has them ready again before the visitor is back
    if (!el(id)) return; new IntersectionObserver(function (es) { var on = es[es.length - 1].isIntersecting; REELS.forEach(function (r) { if (r.home === id) r.sleep(!on, 'far'); }); }, { rootMargin: '130% 0px' }).observe(el(id));
  });
  if (el('plan') && STRIPS.build) nearing(el('tour'), '120% 0px', function () { if (!REDUCE) STRIPS.build.load(); STRIPS.day.load(); });      // the roof's pictures: well before the visitor gets there
