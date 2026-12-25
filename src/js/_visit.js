
  /* ---------------- inner pages: the next working days; a tap opens the form with that day chosen ---------------- */
  (function () {
    var box = el('visitDays'); if (!box) return;
    function draw() {
      box.innerHTML = nextDays().map(function (d, i) { return '<button type="button" data-v="' + i + '"><small>' + tr(DOW[d.getDay()]) + '</small><b>' + d.getDate() + '</b><small>' + tr(MON[d.getMonth()]) + '</small></button>'; }).join('');
    }
    box.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) openModal({ step: 1, day: +b.getAttribute('data-v') }); });
    draw(); relang.push(draw);
  })();
