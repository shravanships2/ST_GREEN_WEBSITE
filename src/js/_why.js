
  /* ---------------- why families choose us: each picture lives while it is on screen ---------------- */
  all('[data-why]').forEach(function (f) { seen(f, function (on) { f.classList.toggle('is-on', on); }, { threshold: 0.2 }); });
