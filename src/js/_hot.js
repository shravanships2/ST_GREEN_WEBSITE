  /* ---------------- what a visitor has typed comes back if the page is updated while it is open ---------------- */
  var hot = window.claude && window.claude.hot;
  if (hot && hot.snapshot) {
    var typed = function () { return { calc: calc.get(), form: formInline.get(), popup: formModal.get() }; };
    hot.snapshot(typed);
    ['input', 'click'].forEach(function (ev) { document.addEventListener(ev, function () { hot.snapshot(typed); }, true); });
    if (hot.ready) hot.ready(function (d) { if (!d) return; calc.set(d.calc); formInline.set(d.form); formModal.set(d.popup); });
  }

