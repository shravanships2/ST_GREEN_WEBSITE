
  /* ---------------- links to a part of the page on show go there smoothly; all others open their page ---------------- */
  function goTo(y) { if (lenis) lenis.scrollTo(y, { duration: 1.6 }); else window.scrollTo({ top: y, behavior: REDUCE ? 'auto' : 'smooth' }); }
  function jump(y) { if (lenis) lenis.scrollTo(y, { immediate: true, force: true }); else window.scrollTo(0, y); }
  all('a[href*="#"]').forEach(function (a) {
    if (a.hasAttribute('data-ch')) return;
    a.addEventListener('click', function (e) {
      if (!a.hash || a.pathname !== location.pathname || a.host !== location.host) return; var t = el(a.hash.slice(1)); if (!t) return; e.preventDefault();
      if (lenis) lenis.scrollTo(t, { offset: 0, duration: 1.6 }); else t.scrollIntoView({ behavior: REDUCE ? 'auto' : 'smooth' });
      if (a.classList.contains('skip')) { t.setAttribute('tabindex', '-1'); t.focus({ preventScroll: true }); }
    });
  });
