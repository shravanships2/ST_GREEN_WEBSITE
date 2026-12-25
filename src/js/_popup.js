
  /* ---------------- popup: the same form, as a sheet from the bottom on phones and a dialog on wide screens ----------------
     It never scrolls: room() gives it the part of the screen that can be seen (less while the keyboard is open) and packs the form
     tighter, one step at a time, until all of it fits. */
  var modal = el('modal'), lastFocus = null, lenis = null, closing = 0, held = false, vv = window.visualViewport;
  function room() {
    if (!modal || modal.hidden) return;
    var flat = vv && vv.scale < 1.01, h = flat ? vv.height : window.innerHeight, on = document.activeElement, n = 0, b = modal.querySelector('.fm-body');
    modal.style.setProperty('--vh', Math.round(h) + 'px');
    modal.style.setProperty('--vt', (flat ? Math.round(vv.offsetTop) : 0) + 'px');
    modal.classList.toggle('typing', h < 480 && TOUCH.matches && on.tagName === 'INPUT' && modal.contains(on));      // the keyboard is open: only what is being typed, and the buttons
    do modal.setAttribute('data-fit', n); while (b.scrollHeight > b.clientHeight + 1 && ++n < 5);
  }
  function soon() { setTimeout(room, 120); }
  ['focusin', 'focusout'].forEach(function (ev) { modal.addEventListener(ev, soon); });
  window.addEventListener('resize', room);
  if (vv) { vv.addEventListener('resize', room); vv.addEventListener('scroll', room); }
  // the phone's own Back button: one step back in the form, and out of the popup from its first step
  function hold() { try { history.pushState({ form: 1 }, ''); held = true; } catch (e) { held = false; } }
  window.addEventListener('popstate', function () { if (!held) return; held = false; if (formModal.back()) hold(); else closeModal(); });

  function openModal(pre) {
    window.dispatchEvent(new Event('stg:stop'));
    clearTimeout(closing);
    lastFocus = document.activeElement;
    modal.hidden = false;
    if (pre) formModal.prefill(pre); else formModal.reset();
    room();
    requestAnimationFrame(function () { requestAnimationFrame(function () { modal.classList.add('open'); }); });
    if (lenis) lenis.stop();
    document.documentElement.style.overflow = 'hidden';
    if (gallery) gallery.hold('popup', true);
    if (!held) hold();
    setTimeout(function () { var f = modal.querySelector('.fm'); if (f) f.focus({ preventScroll: true }); }, 60);
  }
  function closeModal() {
    modal.classList.remove('open');
    if (held) { held = false; history.back(); }      // takes our own step out of the browser's history again
    document.documentElement.style.overflow = '';
    if (lenis) lenis.start();
    if (gallery) gallery.hold('popup', false);
    closing = setTimeout(function () { modal.hidden = true; if (lastFocus && lastFocus.focus) lastFocus.focus({ preventScroll: true }); }, 380);
  }
  document.querySelectorAll('[data-book]').forEach(function (b) { b.addEventListener('click', function () { openModal(null); }); });
  modal.addEventListener('click', function (e) { if (e.target.closest('[data-close]')) closeModal(); });
  document.addEventListener('keydown', function (e) {
    if (modal.hidden) return;
    if (e.key === 'Escape') closeModal();
    if (e.key === 'Tab') {                      // the keyboard stays inside the popup while it is open
      var f = Array.prototype.filter.call(modal.querySelectorAll('button, input, a'), function (x) { return x.getClientRects().length && getComputedStyle(x).visibility !== 'hidden'; }); if (!f.length) return;
      var first = f[0], last = f[f.length - 1];
      if (e.shiftKey && (document.activeElement === first || !modal.contains(document.activeElement) || document.activeElement.classList.contains('fm'))) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });
