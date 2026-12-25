  window.addEventListener('load', function () {
    ScrollTrigger.refresh();
    // a link to a part of the page (…/#calc): the stories have made the page longer since the browser looked for it
    var t = /^#[a-z]+$/.test(location.hash) && el(location.hash.slice(1)), moved = false; if (!t || !t.closest('main')) return;
    ['wheel', 'touchstart', 'keydown'].forEach(function (ev) { window.addEventListener(ev, function () { moved = true; }, { passive: true, once: true }); });
    [80, 500, 1100].forEach(function (ms) { setTimeout(function () { if (moved) return; if (lenis) lenis.resize(); jump(Math.round(t.getBoundingClientRect().top + window.scrollY)); }, ms); });
  });
