
  /* ---------------- reels: rows of still pictures that the scroll, a finger or a clock plays ----------------
     A few pictures over the whole length are fetched first, then the ones between them, so a reel can be shown long before all of it is
     there. Only the pictures near the one on show are kept unpacked. */
  var VIA_IMG = !(window.fetch && window.createImageBitmap);
  var SLOW = !!(navigator.connection && (navigator.connection.saveData || /2g/.test(navigator.connection.effectiveType || '')));
  var LANES = 8; try { if (/h2|h3|quic/.test(performance.getEntriesByType('navigation')[0].nextHopProtocol)) LANES = 20; } catch (e) {}      // how many pictures are asked for at once: more where the server sends them side by side
  function lerp(a, b, f) { return a + (b - a) * f; }
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function soft(a, b, v) { v = clamp((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v); }
  function pad(i, n) { return ('000' + i).slice(-n); }

  // url(i): where picture i is.  o.order: which come first.  o.near: how many stay unpacked on each side.  o.keep: every so many stay for good.
  // o.home: the part of the page it belongs to; far from it only the ones that stay for good are kept unpacked (a phone has little memory)
  // o.round: the last picture is followed by the first.  o.got(i): picture i can be drawn now.  o.fail: nothing could be fetched
  var REELS = [];
  function Reel(url, n, o) {
    var file = new Array(n), pic = new Array(n), busy = {}, asked = {}, lost = 0, pos = 0, way = 1, started = false, near = o.near || 10, keep = o.keep || 16, asleep = false, why = {};
    function far(i) { var d = Math.abs(i - pos); return o.round ? Math.min(d, n - d) : d; }
    function order() {
      if (o.order) return o.order(SLOW);
      var out = [], had = {}, s = 16;
      function add(k) { for (var i = 0; i < n; i += k) if (!had[i]) { had[i] = 1; out.push(i); } }
      add(n); if (!o.round && !had[n - 1]) { had[n - 1] = 1; out.push(n - 1); }
      while (s > (SLOW ? 2 : 0) && s >= 1) { add(s); s = s / 2; }
      return out;
    }
    function one(i, done) {
      if (asked[i]) return done && done(); asked[i] = 1;
      if (VIA_IMG) return byImg(i, done);
      fetch(url(i)).then(function (r) { if (!r.ok) throw 0; return r.blob(); }).then(function (b) { file[i] = b; if (far(i) < near || i % keep === 0) unpack(i); if (done) done(); }, function () { VIA_IMG = true; byImg(i, done); });
    }
    function byImg(i, done) {                     // where fetch is not allowed: ordinary images
      var im = new Image(); im.decoding = 'async';
      im.onload = function () { pic[i] = im; if (o.got) o.got(i); if (done) done(); }; im.src = url(i);
      im.onerror = function () { if (++lost > Math.min(20, n / 2) && !pic.some(Boolean) && o.fail) o.fail(); if (done) done(); };
    }
    function unpack(i) {
      if (pic[i] || busy[i] || !file[i] || (asleep && !stays(i))) return; busy[i] = 1;
      createImageBitmap(file[i]).then(function (b) { busy[i] = 0; if (!stays(i) && keep > 1 && (asleep || far(i) > near + 3)) { if (b.close) b.close(); return; } pic[i] = b; if (o.got) o.got(i); }, function () { busy[i] = 0; });
    }
    function stays(i) { return keep > 1 ? i % keep === 0 : i === Math.round(pos); }
    function sleep(on, reason) {                  // reason: 'far' from its part of the page, or 'off': another picture of that part is on show
      why[reason] = on; on = !!(why.far || why.off); if (on === asleep) return; asleep = on; if (!on) return at(pos); if (VIA_IMG) return;
      for (var i = 0; i < n; i++) if (pic[i] && file[i] && !stays(i)) { if (pic[i].close) pic[i].close(); pic[i] = null; }
    }
    function load() {
      if (started) return; started = true; var todo = order(), live = 0;
      (function more() { while (live < LANES && todo.length) { live++; one(todo.shift(), function () { live--; more(); }); } })();
    }
    function at(p) {                              // the place on show: unpack what comes next, let go of what is far away
      if (p !== pos) way = p > pos ? 1 : -1; pos = p;
      var c = Math.round(p), a = way > 0 ? Math.round(near * 0.45) : near, b = way > 0 ? near : Math.round(near * 0.45), i;
      for (i = 0; i <= near; i++) {
        if (i <= b) { if (o.round) unpack((c + i) % n); else if (c + i < n) unpack(c + i); }
        if (i <= a) { if (o.round) unpack(((c - i) % n + n) % n); else if (c - i >= 0) unpack(c - i); }
      }
      if (!VIA_IMG) for (i = 0; i < n; i++) if (pic[i] && file[i] && i % keep && far(i) > near + 3) { if (pic[i].close) pic[i].close(); pic[i] = null; }
    }
    function pair(p) {                            // the two pictures around p that are there, and how much of the second shows
      var i = Math.min(Math.floor(p), n - 1), a = i, b = o.round ? (i + 1) % n : Math.min(i + 1, n - 1), s = 0;
      if (o.round) {
        while (!pic[a] && s++ < n) a = (a - 1 + n) % n; s = 0; while (!pic[b] && s++ < n) b = (b + 1) % n;
        if (!pic[a]) return null;
        return [a, b, p - i, a === i && b === (i + 1) % n];
      }
      while (a >= 0 && !pic[a]) a--; while (b < n && !pic[b]) b++;
      if (a < 0 && b >= n) return null;
      if (a < 0) a = b; if (b >= n) b = a;
      return [a, b, b === a ? 0 : (p - a) / (b - a), b - a <= 1];
    }
    var me = { n: n, home: o.home, part: o.part, pic: pic, one: one, load: load, at: at, pair: pair, sleep: sleep, asleep: function () { return asleep; }, started: function () { return started; } };
    REELS.push(me); return me;
  }

