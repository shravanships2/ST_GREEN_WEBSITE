  /* ---------------- reels: rows of still pictures that the scroll, a finger or a clock plays ----------------
     A reel comes as one file (tools/build.py packs it from src/reels/). A few pictures over its whole length stand first in it, then the
     ones between them, so it can be shown long before all of it has arrived. Only the pictures near the one on show are kept unpacked. */
  var PACKS = {{REELS}};                          // name: [file, how many pictures]
  var SLOW = !!(navigator.connection && (navigator.connection.saveData || /2g/.test(navigator.connection.effectiveType || '')));
  var THIN = SLOW || !!(navigator.connection && /3g/.test(navigator.connection.effectiveType || ''));      // here what only decorates stays a still picture
  function lerp(a, b, f) { return a + (b - a) * f; }
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function soft(a, b, v) { v = clamp((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v); }

  function openPic(blob) {                      // a picture ready to draw
    if (window.createImageBitmap) return createImageBitmap(blob);
    return new Promise(function (ok, no) { var im = new Image(), u = URL.createObjectURL(blob); im.onload = function () { URL.revokeObjectURL(u); ok(im); }; im.onerror = no; im.src = u; });
  }
  // the file: 'REEL', how many pictures, how many of them are enough on a slow line, the size of all pictures; then the number and the size
  // of each; then the pictures themselves. It is read as it comes in: got(i, blob) for every picture that is complete. False: that is enough
  function unwrap(got) {
    var all = new Uint8Array(65536), have = 0, list = null, at = 0, k = 0, stop = 0;
    function room(size) { if (all.length < size) { var big = new Uint8Array(size); big.set(all.subarray(0, have)); all = big; } }
    return function (chunk) {
      room(have + chunk.length > all.length ? Math.max(all.length * 2, have + chunk.length) : 0); all.set(chunk, have); have += chunk.length;
      if (!list && have >= 12) {
        var v = new DataView(all.buffer), n = v.getUint16(4, true), i;
        if (have >= 12 + n * 6) { for (list = [], i = 0; i < n; i++) list.push([v.getUint16(12 + i * 6, true), v.getUint32(14 + i * 6, true)]); at = 12 + n * 6; stop = SLOW ? v.getUint16(6, true) : n; room(at + v.getUint32(8, true)); }
      }
      while (list && k < stop && have >= at + list[k][1]) { got(list[k][0], new Blob([all.subarray(at, at + list[k][1])], { type: 'image/webp' })); at += list[k][1]; k++; }
      return !list || k < stop;
    };
  }

  // o.near: how many stay unpacked on each side.  o.keep: every so many stay for good.  o.round: the last picture is followed by the first.
  // o.home, o.part: the story and the part of it that the reel belongs to; far from them only the ones that stay for good are kept unpacked
  // (a phone has little memory).  o.got(i): picture i can be drawn now.  o.fail: nothing could be fetched
  var REELS = [];
  function Reel(name, o) {
    var n = PACKS[name][1], file = new Array(n), pic = new Array(n), busy = {}, pos = 0, way = 1, started = false, near = o.near || 10, keep = o.keep || 16, asleep = false, why = {};
    function far(i) { var d = Math.abs(i - pos); return o.round ? Math.min(d, n - d) : d; }
    function stays(i) { return keep > 1 ? i % keep === 0 : i === Math.round(pos); }
    function take(i, blob) { if (file[i]) return; file[i] = blob; if (far(i) < near || stays(i)) unpack(i); }
    function one(i, url) { if (window.fetch) fetch(url).then(function (r) { if (!r.ok) throw 0; return r.blob(); }).then(function (b) { take(i, b); }, function () {}); }      // a picture ahead of all others, from a file of its own
    function unpack(i) {
      if (pic[i] || busy[i] || !file[i] || (asleep && !stays(i))) return; busy[i] = 1;
      openPic(file[i]).then(function (b) { busy[i] = 0; if (!stays(i) && keep > 1 && (asleep || far(i) > near + 3)) { if (b.close) b.close(); return; } pic[i] = b; if (o.got) o.got(i); }, function () { busy[i] = 0; });
    }
    function sleep(on, reason) {                  // reason: 'far' from its part of the page, or 'off': another picture of that part is on show
      why[reason] = on; on = !!(why.far || why.off); if (on === asleep) return; asleep = on; if (!on) return at(pos);
      for (var i = 0; i < n; i++) if (pic[i] && !stays(i)) { if (pic[i].close) pic[i].close(); pic[i] = null; }
    }
    function load() {
      if (started) return; started = true; function lost() { if (o.fail && !file.some(Boolean)) o.fail(); }
      if (!window.fetch) return lost();
      fetch(PACKS[name][0]).then(function (r) {
        if (!r.ok) throw 0; var eat = unwrap(take);
        /* preview */
        if (!r.body || !r.body.getReader) return r.arrayBuffer().then(function (b) { eat(new Uint8Array(b)); });
        var rd = r.body.getReader();
        return (function more() { return rd.read().then(function (x) { if (x.done) return; if (!eat(x.value)) { rd.cancel(); return; } return more(); }); })();
      }).catch(lost);
    }
    function at(p) {                              // the place on show: unpack what comes next, let go of what is far away
      if (p !== pos) way = p > pos ? 1 : -1; pos = p;
      var c = Math.round(p), a = way > 0 ? Math.round(near * 0.45) : near, b = way > 0 ? near : Math.round(near * 0.45), i;
      for (i = 0; i <= near; i++) {
        if (i <= b) { if (o.round) unpack((c + i) % n); else if (c + i < n) unpack(c + i); }
        if (i <= a) { if (o.round) unpack(((c - i) % n + n) % n); else if (c - i >= 0) unpack(c - i); }
      }
      if (keep > 1) for (i = 0; i < n; i++) if (pic[i] && i % keep && far(i) > near + 3) { if (pic[i].close) pic[i].close(); pic[i] = null; }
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

