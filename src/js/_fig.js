  /* ---------------- figures: measurement lines and labels over the renders ---------------- */
  // Every point is a share of its picture's width and height, taken from the 3D scene by the camera that made the picture.
  var FIG = {{FIG}};
  function pc(v) { return (v * 100).toFixed(2) + '%'; }
  function drawFig(box) {
    var f = FIG[box.getAttribute('data-fig')]; if (!f) return 0;
    var svg = '', lab = '';
    f.items.forEach(function (it, i) {
      var v = 'var(--a' + i + ',1)';                // 0 to 1: how far this line is drawn (the story animates it; at rest it is 1)
      if (it.a) {                                   // a dimension line with end ticks; it opens out from its middle
        var mx = (it.a[0] + it.b[0]) / 2, my = (it.a[1] + it.b[1]) / 2;
        var dx = it.b[0] - it.a[0], dy = (it.b[1] - it.a[1]) * f.k, L = Math.sqrt(dx * dx + dy * dy) || 1;
        var nx = +(-dy / L * 5).toFixed(2), ny = +(dx / L * 5).toFixed(2);
        var tick = function (q) { return '<svg x="' + pc(q[0] - mx) + '" y="' + pc(q[1] - my) + '"><line x1="' + (-nx) + '" y1="' + (-ny) + '" x2="' + nx + '" y2="' + ny + '"/></svg>'; };
        if (it.pa) svg += '<g class="fd" style="--v:' + v + '"><line class="ext" x1="' + pc(it.pa[0]) + '" y1="' + pc(it.pa[1]) + '" x2="' + pc(it.a[0]) + '" y2="' + pc(it.a[1]) + '"/>' +
          '<line class="ext" x1="' + pc(it.pb[0]) + '" y1="' + pc(it.pb[1]) + '" x2="' + pc(it.b[0]) + '" y2="' + pc(it.b[1]) + '"/></g>';
        svg += '<svg x="' + pc(mx) + '" y="' + pc(my) + '" width="100%" height="100%"><g class="gr" style="--v:' + v + '"><line x1="' + pc(it.a[0] - mx) + '" y1="' + pc(it.a[1] - my) + '" x2="' + pc(it.b[0] - mx) + '" y2="' + pc(it.b[1] - my) + '"/>' + tick(it.a) + tick(it.b) + '</g></svg>';
        var lp = it.lp || [mx, my];
        lab += '<span class="lb ' + (it.ls || '') + '" style="left:' + pc(lp[0]) + ';top:' + pc(lp[1]) + ';--v:' + v + '">' + it.t + '</span>';
      } else {                                      // a point with a leader line out to its label (and, for a place on the roof, its outline)
        if (it.poly) svg += '<svg class="pl" viewBox="0 0 1000 1000" preserveAspectRatio="none" width="100%" height="100%"><polygon style="--v:' + v + '" points="' +
          it.poly.map(function (q) { return (q[0] * 1000).toFixed(1) + ',' + (q[1] * 1000).toFixed(1); }).join(' ') + '"/></svg>';
        svg += '<svg x="' + pc(it.p[0]) + '" y="' + pc(it.p[1]) + '" width="100%" height="100%"><g class="gr" style="--v:' + v + '"><line class="ld2" x1="0" y1="0" x2="' + pc(it.to[0] - it.p[0]) + '" y2="' + pc(it.to[1] - it.p[1]) + '"/><circle r="4"/></g></svg>';
        lab += '<span class="lb s ' + it.s + '" style="left:' + pc(it.to[0]) + ';top:' + pc(it.to[1]) + ';--v:' + v + '">' + it.t + (it.u ? '<small>' + it.u + '</small>' : '') + '</span>';
      }
    });
    box.insertAdjacentHTML('beforeend', '<svg class="dm" aria-hidden="true">' + svg + '</svg>' + lab);
    return f.items.length;
  }
  var figN = {};
  Array.prototype.forEach.call(document.querySelectorAll('[data-fig]'), function (b) { figN[b.getAttribute('data-fig')] = drawFig(b); });
  function vars(n, to) { var o = {}; for (var i = 0; i < n; i++) o['--a' + i] = to; return o; }
  function whenIn(f) { if (document.documentElement.classList.contains('is-in')) f(); else document.addEventListener('stg:in', f, { once: true }); }
