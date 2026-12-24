  /* ---------------- popup: the same form, as a sheet from the bottom on phones and a dialog on wide screens ---------------- */
  var modal = el('modal'), lastFocus = null, lenis = null;
  function openModal(pre) {
    lastFocus = document.activeElement;
    if (pre) formModal.prefill(pre); else formModal.reset();
    modal.hidden = false;
    requestAnimationFrame(function () { requestAnimationFrame(function () { modal.classList.add('open'); }); });
    if (lenis) lenis.stop();
    document.documentElement.style.overflow = 'hidden';
    if (gallery) gallery.hold('popup', true);
    setTimeout(function () { var f = modal.querySelector('.fm'); if (f) f.focus({ preventScroll: true }); }, 60);
  }
  function closeModal() {
    modal.classList.remove('open');
    document.documentElement.style.overflow = '';
    if (lenis) lenis.start();
    if (gallery) gallery.hold('popup', false);
    setTimeout(function () { modal.hidden = true; if (lastFocus && lastFocus.focus) lastFocus.focus({ preventScroll: true }); }, 380);
  }
  document.querySelectorAll('[data-book]').forEach(function (b) { b.addEventListener('click', function () { openModal(null); }); });
  modal.addEventListener('click', function (e) { if (e.target.closest('[data-close]')) closeModal(); });
  document.addEventListener('keydown', function (e) {
    if (modal.hidden) return;
    if (e.key === 'Escape') closeModal();
    if (e.key === 'Tab') {                      // the keyboard stays inside the popup while it is open
      var f = modal.querySelectorAll('button, input'); if (!f.length) return;
      var first = f[0], last = f[f.length - 1];
      if (e.shiftKey && (document.activeElement === first || !modal.contains(document.activeElement) || document.activeElement.classList.contains('fm'))) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });

