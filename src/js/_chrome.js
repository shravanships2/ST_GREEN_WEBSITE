
  /* ---------------- header, the menu of small windows, and on phones the dock ----------------
     The dock (Call, Book) stands at the thumb wherever no booking is on screen already. On phones the header leaves while the page is read
     downwards and comes back as soon as the visitor turns round, except over a story, which uses the whole screen. */
  var hdr = el('hdr'), dock = el('dock'), PHONE = window.matchMedia('(max-width:760px)');
  (function () {
    var spots = ['heroBook', 'book', 'visit'].map(el).concat(all('main .bt[data-book]')).filter(Boolean), lastY = window.scrollY, turnY = lastY, down = true, queued = 0;
    function inStory() { return all('.stry.is-live, .ph3.is-scroll').some(function (s) { var r = s.getBoundingClientRect(); return r.top <= 1 && r.bottom >= window.innerHeight - 1; }); }
    function look() {
      queued = 0; var y = window.scrollY, vh = window.innerHeight; if ((y > lastY) !== down) { down = y > lastY; turnY = lastY; } lastY = y;
      hdr.classList.toggle('solid', y > 8);
      var booking = spots.some(function (s) { var r = s.getBoundingClientRect(); return r.bottom > 40 && r.top < vh - 90; }), foot = document.querySelector('.ft').getBoundingClientRect().top < vh * 0.7;
      dock.classList.toggle('show', !booking && !foot);
      var away = hdr.classList.contains('away');
      if (!PHONE.matches || y < 60) away = false; else if (down && y - turnY > 8) away = true; else if (!down && turnY - y > 46) away = false;
      hdr.classList.toggle('away', away || (PHONE.matches && y > 60 && inStory()));
    }
    function soon2() { if (!queued) queued = requestAnimationFrame(look); }
    window.addEventListener('resize', soon2); window.addEventListener('scroll', soon2, { passive: true }); look();
  })();

  (function () {                                // the menu
    var box = el('menu'), b = el('menuBtn'), before = null, t = 0, open = false; if (!box || !b) return;
    menu = function (on) {
      if (on === open) return; open = on; clearTimeout(t); b.setAttribute('aria-expanded', String(on)); b.setAttribute('aria-label', tr(on ? 'Close the menu' : 'Menu')); hdr.classList.toggle('is-open', on);
      document.documentElement.style.overflow = on ? 'hidden' : ''; if (lenis) lenis[on ? 'stop' : 'start'](); held2(on); window.dispatchEvent(new Event('stg:stop'));
      if (on) { before = document.activeElement; box.hidden = false; requestAnimationFrame(function () { requestAnimationFrame(function () { box.classList.add('open'); }); }); }
      else { box.classList.remove('open'); t = setTimeout(function () { box.hidden = true; }, 420); if (before && before.focus) before.focus({ preventScroll: true }); }
    };
    b.addEventListener('click', function () { menu(!open); });
    all('a', box).forEach(function (a) { a.addEventListener('click', function () { if (a.hash && a.pathname === location.pathname) menu(false); }); });
    document.addEventListener('keydown', function (e) {
      if (!open) return; if (e.key === 'Escape') { e.preventDefault(); return menu(false); }
      if (e.key !== 'Tab') return;
      var f = [b].concat(all('a, button', box)), i = f.indexOf(document.activeElement); e.preventDefault(); f[(i + (e.shiftKey ? -1 : 1) + f.length) % f.length].focus();
    });
    window.matchMedia('(min-width:1061px)').addEventListener('change', function (m) { if (m.matches) menu(false); });
    relang.push(function () { b.setAttribute('aria-label', tr(open ? 'Close the menu' : 'Menu')); });
  })();
