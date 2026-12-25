  /* ---------------- safe areas (notch, home bar) ---------------- */
  function safe(side) { var p = el('safeProbe'); return p ? parseFloat(getComputedStyle(p)['padding' + side]) || 0 : 0; }

  /* ---------------- pictures below the first screen: held back at first, then fetched and decoded one by one, in page order ---------------- */
  var warmed = false;
  function warm() {
    if (warmed) return; warmed = true;
    if (film) film.first();
    var ims = Array.prototype.slice.call(document.querySelectorAll('img[data-src]'));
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
  if ('IntersectionObserver' in window) {
    var near = new IntersectionObserver(function (es) { if (es.some(function (e) { return e.isIntersecting; })) { near.disconnect(); warm(); } }, { rootMargin: '60% 0px' });
    near.observe(el('story'));
    var film1 = new IntersectionObserver(function (es) {      // the film is fetched only when somebody is about to reach it
      if (es.some(function (e) { return e.isIntersecting; }) && film && document.querySelector('.st5.is-live')) { film1.disconnect(); film.load(); }
    }, { rootMargin: '10% 0px' });
    film1.observe(el('system'));
    film1.observe(el('story'));
    ['story', 'plan'].forEach(function (id) {      // a story far away lets go of the pictures it keeps ready, and has them ready again before the visitor is back
      new IntersectionObserver(function (es) { var on = es[es.length - 1].isIntersecting; REELS.forEach(function (r) { if (r.home === id) r.sleep(!on, 'far'); }); }, { rootMargin: '130% 0px' }).observe(el(id));
    });
    if (STRIPS.build) {                           // the roof's pictures: well before the visitor gets there, and after the film's
      var roof1 = new IntersectionObserver(function (es) { if (es.some(function (e) { return e.isIntersecting; })) { roof1.disconnect(); if (!REDUCE) STRIPS.build.load(); STRIPS.day.load(); } }, { rootMargin: '120% 0px' });
      roof1.observe(el('design'));
    }
  } else { warm(); if (film) film.load(); for (var sn in STRIPS) STRIPS[sn].load(); }
