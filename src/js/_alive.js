
  /* ---------------- signs of life on the story's pictures: light runs over the panels, current through the wires, the inverter wakes up.
     Each one runs only while its picture is on show; ALIVE[name](true or false) starts and stops it ---------------- */
  var ALIVE = {};
  (function () {
    var b = document.querySelector('[data-live="panels"]');
    if (b) ALIVE.panels = function (on) { b.classList.toggle('on', on); };
  })();
  (function () {                                // the wires: soft pulses that travel down from the panels and come out as a glow on the bare copper
    var cv = document.querySelector('[data-live="wire"]'); if (!cv) return;
    // on a picture of 1200 x 900: where a wire enters it, where its cover ends, the tip of its copper, and how thick it looks there
    var WIRES = [{ p: [[760, -20], [320, 511], [238, 609]], r: [22, 35, 18], at: 0 }, { p: [[1230, 90], [432, 692], [293, 796]], r: [29, 38, 20], at: 0.21 }];
    var g = cv.getContext('2d'), raf = 0, on = false, k = 0, amp = 0, last = 0, clock = 0, spot = document.createElement('canvas'), q = spot.getContext('2d');
    spot.width = spot.height = 64; var gr = q.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,205,110,1)'); gr.addColorStop(0.35, 'rgba(255,170,52,.55)'); gr.addColorStop(1, 'rgba(255,140,20,0)'); q.fillStyle = gr; q.fillRect(0, 0, 64, 64);
    function at(w, u) { var s = u <= 1 ? 0 : 1, v = s ? Math.min(1, (u - 1) / 0.18) : u, a = w.p[s], b = w.p[s + 1]; return [lerp(a[0], b[0], v), lerp(a[1], b[1], v), lerp(w.r[s], w.r[s + 1], v)]; }
    function size() { var w = Math.round(cv.clientWidth * Math.min(1.5, window.devicePixelRatio || 1)); if (w && cv.width !== w) { cv.width = w; cv.height = Math.round(w * 0.75); k = w / 1200; } }
    function dot(x, y, r, a) { g.globalAlpha = a; g.drawImage(spot, (x - r) * k, (y - r) * k, 2 * r * k, 2 * r * k); }
    function draw(t) {
      raf = 0; var dt = last ? Math.min(0.05, (t - last) / 1000) : 0; last = t; clock += dt; amp = clamp(amp + (on ? dt * 1.8 : -dt * 3), 0, 1); size();
      g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.clearRect(0, 0, cv.width, cv.height); if (!on && amp <= 0) { last = 0; return; }
      g.globalCompositeOperation = 'lighter';
      WIRES.forEach(function (w) {
        var tip = 0;
        for (var n = 0; n < 2; n++) {
          var c = (clock * 0.44 + w.at + n * 0.72) % 1.44;
          for (var i = 0; i < 20; i++) { var u = c - i * 0.0115; if (u < 0 || u > 1.18) continue; var p = at(w, u), f = 1 - i / 20; dot(p[0], p[1], p[2] * (u > 1 ? 1.55 : 1.3), amp * f * f * (u > 1 ? 0.34 : 0.25)); }
          tip += Math.exp(-Math.pow((c - 1.2) / 0.085, 2));
        }
        var e = w.p[2]; dot(e[0], e[1], 46, amp * Math.min(1, tip) * 0.8); dot(e[0], e[1], 100, amp * Math.min(1, tip) * 0.35);
      });
      g.globalAlpha = 1; raf = requestAnimationFrame(draw);
    }
    ALIVE.wire = function (v) { on = v; if (v && !raf) raf = requestAnimationFrame(draw); };
  })();
  (function () {                                // the inverter: its light turns green, its display counts up to what the plant is making and then follows the sun
    var b = document.querySelector('[data-live="inverter"]'); if (!b) return;
    var out = b.querySelector('b'), on = false, raf = 0, t0 = 0, shown = '';
    function draw(t) {
      raf = 0; if (!on) return; if (!t0) t0 = t; var s = (t - t0) / 1000, v = 2.94 * soft(0.5, 2.6, s) + (s > 2.6 ? 0.03 * Math.sin(s * 0.9) + 0.02 * Math.sin(s * 2.3) : 0), say = v.toFixed(2);
      if (say !== shown) out.textContent = shown = say; raf = requestAnimationFrame(draw);
    }
    ALIVE.inverter = function (v) { if (v === on) return; on = v; b.classList.toggle('on', v); t0 = 0; if (v && !raf) raf = requestAnimationFrame(draw); };
  })();
