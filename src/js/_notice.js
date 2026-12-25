
  /* ---------------- the line at the top: what the owner has written in settings.js, for as long as its time lasts ---------------- */
  (function () {
    var box = el('notice'); if (!box) return;
    var now = Date.now(), at = function (v, end) { var t = /T/.test(v) ? v : v + (end ? 'T23:59' : 'T00:00'); return new Date(t + ':00+05:30').getTime(); };      // times are Indian time
    var n = (Array.isArray(SET.notice) ? SET.notice : []).filter(function (x) { return x && x.show !== false && x.en && (!x.from || now >= at(x.from)) && (!x.until || now < at(x.until, true)); })[0]; if (!n) return;
    box.innerHTML = '<button type="button"><i></i><span></span><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></button>';
    var say = function () { box.querySelector('span').textContent = LANG === 'hi' && n.hi || n.en; high(); }, high = function () { document.documentElement.style.setProperty('--nth', box.offsetHeight + 'px'); };
    box.hidden = false; say(); relang.push(say); window.addEventListener('resize', high); if (document.fonts && document.fonts.ready) document.fonts.ready.then(high);
    box.firstChild.addEventListener('click', function () { if (el('book') && !el('calc')) { el('book').scrollIntoView({ behavior: 'smooth' }); return; } openModal(null); });
  })();
