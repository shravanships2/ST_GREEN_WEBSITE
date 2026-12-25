  /* ---------------- office hours: open now, by the clock in India ---------------- */
  (function () {
    var o = el('openNow'); if (!o) return;
    var now = new Date(), ist = new Date(now.getTime() + (now.getTimezoneOffset() + 330) * 60000);
    var d = ist.getDay(), h = ist.getHours() + ist.getMinutes() / 60, open = d !== 0 && h >= 10 && h < 19, txt;
    if (open) txt = 'Open now, till 7 PM';
    else if (d !== 0 && h < 10) txt = 'Opens 10 AM today';
    else if (d === 6 || d === 0) txt = 'Opens Monday 10 AM';
    else txt = 'Opens 10 AM tomorrow';
    o.classList.toggle('off', !open);
    function say() { o.lastElementChild.textContent = tr(txt); }
    say(); relang.push(say);
  })();

