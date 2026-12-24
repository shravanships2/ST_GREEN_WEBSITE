  /* ---------------- calculator: DVVNL / UPPCL rate schedule, slab by slab ---------------- */
  var calc = (function () {
    var T = {
      home:   { duty: 0.05, fixed: 110, slabs: [[150, 5.5], [300, 6.0], [Infinity, 6.5]] },
      shop:   { duty: 0.075, minC: 537.5, small: { upto: 4, fixed: 330, slabs: [[300, 7.5], [Infinity, 8.4]] }, large: { fixed: 450, slabs: [[1000, 7.5], [Infinity, 8.75]] } },
      school: { duty: 0.075, fixed: 350, slabs: [[Infinity, 9.0]] },
      hosp:   { duty: 0.075, fixed: 350, slabs: [[Infinity, 9.0]] },
      mill:   { duty: 0.075, fixed: 290, slabs: [[Infinity, 7.3]] }
    };
    var UNITS_KW_MONTH = 1310 / 12;               // a kW of panels makes 1,310 units a year here
    var PANEL_W = 625, SQFT_KW = 100;
    var SIZES = { home: [2, 3, 4, 5, 6, 8, 10], biz: [5, 10, 15, 20, 25, 30, 40, 50, 60, 75, 100, 125, 150] };
    var RANGE = { home: { min: 500, max: 15000, step: 100, start: 3000, picks: [1500, 3000, 5000, 8000] },
                  biz:  { min: 5000, max: 300000, step: 1000, start: 30000, picks: [15000, 30000, 60000, 120000] } };
    function floor05(x) { return Math.floor(x * 2 + 1e-9) / 2; }
    function loadFor(u, k) { var l = Math.round(u / 150); return k === 'home' ? Math.max(1, Math.min(10, l)) : Math.max(2, Math.min(200, l)); }
    function sched(k, L) { var t = T[k]; return k === 'shop' ? (L <= t.small.upto ? t.small : t.large) : t; }
    function energyCharge(u, slabs) { var e = 0, lo = 0; for (var i = 0; i < slabs.length; i++) { var n = Math.max(0, Math.min(u, slabs[i][0]) - lo); e += n * slabs[i][1]; lo = slabs[i][0]; if (u <= lo) break; } return e; }
    function billOf(u, k) { var L = loadFor(u, k), s = sched(k, L); return (energyCharge(u, s.slabs) + s.fixed * L) * (1 + T[k].duty); }
    function unitsFromBill(B, k) { var lo = 0, hi = 500000; for (var n = 0; n < 64; n++) { var m = (lo + hi) / 2; if (billOf(m, k) < B) lo = m; else hi = m; } return (lo + hi) / 2; }
    function savedValue(u, n, slabs, duty) {      // the units solar replaces come off the top slab first
      var v = 0, rem = n;
      for (var i = slabs.length - 1; i >= 0 && rem > 0; i--) {
        var lo = i === 0 ? 0 : slabs[i - 1][0];
        var take = Math.min(rem, Math.max(0, Math.min(u, slabs[i][0]) - lo));
        if (take > 0) { v += take * floor05(slabs[i][1] * (1 + duty)); rem -= take; }
      }
      return v;
    }
    function plantFor(B, kind, type) {
      var k = kind === 'home' ? 'home' : type, t = T[k];
      var u = unitsFromBill(B, k), L = loadFor(u, k), s = sched(k, L), best = null;
      SIZES[kind].forEach(function (kw) {
        var panels = Math.ceil(kw * 1000 / PANEL_W), gen = panels * PANEL_W / 1000 * UNITS_KW_MONTH;
        var cost = Math.max(0, u - gen) + 2 * Math.max(0, gen - u);      // spare units are worth less than the units you use
        if (!best || cost < best.cost) best = { kw: kw, panels: panels, gen: gen, cost: cost };
      });
      var floorBill = Math.max(s.fixed, t.minC || 0) * L * (1 + t.duty);   // the bill never goes below the fixed charge
      var save = Math.max(0, Math.min(savedValue(u, Math.min(best.gen, u), s.slabs, t.duty), B - floorBill));
      var monthly = Math.round(save / 10) * 10, yearly = monthly * 12, g = 1.03 * 0.99;   // rates rise 3% a year, panels lose 1%
      return { units: u, kw: best.kw, panels: best.panels, monthly: monthly, yearly: yearly, life: yearly * (Math.pow(g, 25) - 1) / (g - 1),
        subsidy: kind !== 'home' ? 0 : (best.kw >= 3 ? 108000 : 90000) };
    }

    var S = { kind: 'home', type: 'shop', bill: 3000 };
    var range = el('calcRange'), bill = el('calcBill'), type = el('calcType'), picks = el('calcPicks'), grid = el('cxGrid'), shown = {};
    function num(n) { return Math.round(n).toLocaleString('en-IN'); }
    function rs(n) { return '₹' + num(n); }
    function lakh(x) { return x >= 1e7 ? '₹' + (x / 1e7).toFixed(2).replace(/\.?0+$/, '') + ' crore' : (x >= 1e5 ? '₹' + (x / 1e5).toFixed(1).replace(/\.0$/, '') + ' lakh' : rs(x)); }
    function roll(id, to, fmt) {                  // numbers run to their new value instead of jumping
      var node = el(id), from = shown[id] == null ? to : shown[id], t0 = performance.now();
      shown[id] = to; cancelAnimationFrame(node._raf);
      if (REDUCE || from === to) { node.textContent = fmt(to); return; }
      (function step(now) { var p = Math.min(1, (now - t0) / 320), e = 1 - Math.pow(1 - p, 3); node.textContent = fmt(from + (to - from) * e); if (p < 1) node._raf = requestAnimationFrame(step); })(t0);
    }
    function show() {
      var R = RANGE[S.kind], B = Math.max(R.min, Math.min(R.max, S.bill)), r = plantFor(B, S.kind, S.type), home = S.kind === 'home';
      el('calcUnits').textContent = num(r.units) + ' units a month';
      roll('cxSize', r.kw, function (x) { return String(Math.round(x)); });
      el('cxMeta').textContent = r.panels + ' panels of ' + PANEL_W + ' W. ' + num(r.kw * SQFT_KW) + ' sq ft of roof.';
      roll('cxMonth', r.monthly, function (x) { return rs(Math.round(x / 10) * 10); });
      roll('cxYear', r.yearly, function (x) { return rs(Math.round(x / 10) * 10); });
      el('cxLife').textContent = lakh(r.life);
      el('cxSubRow').hidden = !home;
      if (home) { el('cxSub').textContent = rs(r.subsidy); el('cxSubNote').textContent = 'Central ' + rs(r.kw >= 3 ? 78000 : 60000) + ' and Uttar Pradesh ₹30,000'; }
      var n = r.panels <= 24 ? r.panels : 0;      // a small drawing of the panels, two or three rows
      if (grid.childElementCount !== n) { grid.innerHTML = new Array(n + 1).join('<i></i>'); grid.style.setProperty('--cols', Math.ceil(n / (n > 16 ? 3 : 2)) || 1); }
      range.style.setProperty('--p', ((B - R.min) / (R.max - R.min) * 100).toFixed(1) + '%');
      Array.prototype.forEach.call(picks.children, function (b) { b.setAttribute('aria-pressed', String(+b.getAttribute('data-v') === B)); });
    }
    function setKind(kind, keepBill) {
      var R = RANGE[kind]; S.kind = kind;
      el(kind === 'home' ? 'calcHome' : 'calcBiz').checked = true;
      el('calcTypeRow').hidden = kind === 'home';
      range.min = R.min; range.max = R.max; range.step = R.step;
      el('calcMin').textContent = rs(R.min); el('calcMax').textContent = rs(R.max);
      picks.innerHTML = R.picks.map(function (v) { return '<button type="button" data-v="' + v + '" aria-pressed="false">' + rs(v) + '</button>'; }).join('');
      setBill(keepBill ? S.bill : R.start);
    }
    function setBill(v, typing) {
      var R = RANGE[S.kind]; S.bill = Math.max(0, Math.round(v) || 0);
      var B = Math.max(R.min, Math.min(R.max, S.bill));
      range.value = B;
      if (!typing) { S.bill = B; bill.value = num(B); }
      show();
    }
    el('calcHome').addEventListener('change', function () { setKind('home'); });
    el('calcBiz').addEventListener('change', function () { setKind('biz'); });
    type.addEventListener('change', function () { S.type = type.value; show(); });
    range.addEventListener('input', function () { setBill(+range.value); });
    bill.addEventListener('input', function () { var d = bill.value.replace(/\D/g, '').slice(0, 7); bill.value = d ? num(+d) : ''; setBill(+d, true); });
    bill.addEventListener('blur', function () { setBill(S.bill); });
    bill.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); bill.blur(); } });
    picks.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) setBill(+b.getAttribute('data-v')); });
    el('calcForm').addEventListener('submit', function (e) { e.preventDefault(); });
    el('calcBook').addEventListener('click', function () {
      var B = S.bill, band = B < 1500 ? 0 : (B <= 3000 ? 1 : (B <= 6000 ? 2 : 3));
      openModal({ step: 1, bill: band, pin: '' });
    });
    setKind('home');
    return {
      get: function () { return { kind: S.kind, type: S.type, bill: S.bill }; },
      set: function (o) { if (!o) return; if (T[o.type] && o.type !== 'home') { S.type = o.type; type.value = o.type; } S.bill = +o.bill || S.bill; setKind(o.kind === 'biz' ? 'biz' : 'home', true); },
      plantFor: plantFor
    };
  })();
