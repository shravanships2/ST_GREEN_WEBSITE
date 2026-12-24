  /* ---------------- labels on the pictures ---------------- */
  // Every point is a share of its picture's width and height, taken from the 3D scene by the camera that made the picture.
  var FIG = {{FIG}};
  function pc(v) { return (v * 100).toFixed(2) + '%'; }
  function drawFig(box) {
    var items = FIG[box.getAttribute('data-fig')]; if (!items) return 0;
    var svg = '', lab = '';
    items.forEach(function (it, i) {
      var v = 'var(--a' + i + ',1)';              // 0 to 1: how far this label is drawn (the story animates it; at rest it is 1)
      if (it.poly) svg += '<svg viewBox="0 0 1000 1000" preserveAspectRatio="none" width="100%" height="100%"><polygon style="--v:' + v + '" points="' +
        it.poly.map(function (q) { return (q[0] * 1000).toFixed(1) + ',' + (q[1] * 1000).toFixed(1); }).join(' ') + '"/></svg>';
      it.lines.forEach(function (l) {             // each line starts at a gold dot on the part and ends at the label
        svg += '<svg x="' + pc(l[0]) + '" y="' + pc(l[1]) + '" width="100%" height="100%"><g class="gr" style="--v:' + v + '"><line x1="0" y1="0" x2="' + pc(l[2] - l[0]) + '" y2="' + pc(l[3] - l[1]) + '"/><circle r="4.5"/></g></svg>';
      });
      lab += '<span class="lb ' + it.s + '" style="left:' + pc(it.at[0]) + ';top:' + pc(it.at[1]) + ';--v:' + v + '">' + it.t + (it.u ? '<small>' + it.u + '</small>' : '') + '</span>';
    });
    box.insertAdjacentHTML('beforeend', '<svg class="dm" aria-hidden="true">' + svg + '</svg>' + lab);
    return items.length;
  }
  var figN = {};
  Array.prototype.forEach.call(document.querySelectorAll('[data-fig]'), function (b) { figN[b.getAttribute('data-fig')] = drawFig(b); });
  function vars(n, to) { var o = {}; for (var i = 0; i < n; i++) o['--a' + i] = to; return o; }
