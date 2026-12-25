
  /* ---------------- Surya Kavach: 45 washes on one calendar, and the figures the owner has set ---------------- */
  (function () {
    var cal = el('washCal'); if (cal) {
      var h = ''; for (var y = 1; y <= 5; y++) { h += '<p><span>' + y + '</span>'; for (var i = 0; i < 9; i++) h += '<i style="--n:' + ((y - 1) * 9 + i) + '"></i>'; h += '</p>'; } cal.innerHTML = h;
      seen(cal, function (on) { if (on) cal.classList.add('is-on'); }, { threshold: 0.35 }); if (REDUCE) cal.classList.add('is-on');
    }
    function say() {
      var r = el('kvRate');
      if (r && KV.perUnit) r.textContent = LANG === 'hi' ? 'हर कम यूनिट के ₹' + KV.perUnit + '।' : '₹' + KV.perUnit + ' for every missing unit.';
      if (KV.price) all('[data-kvprice]').forEach(function (p) { p.textContent = LANG === 'hi' ? 'सूर्य कवच आपकी मर्ज़ी से है। कीमत: ' + KV.price : 'Surya Kavach is optional. Its price: ' + KV.price + '.'; });
    }
    say(); relang.push(say);
  })();
