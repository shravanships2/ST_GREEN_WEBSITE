// How smoothly the story plays while the page scrolls: node smooth.cjs W H throttle from to seconds
const { open, SHOTS } = require('./pw.cjs');
(async () => {
  const [,, W, H, thr, a, b, sec] = process.argv; const s = await open('http://127.0.0.1:8791/index.html', +W, +H, { wait: 3000, dpr: 2 }); const pg = s.pg;
  const st = await pg.evaluate(() => { const e = document.getElementById('story'); return [e.offsetTop, e.offsetHeight]; });
  const y0 = st[0] + (st[1] - +H) * +a, y1 = st[0] + (st[1] - +H) * +b; await s.scrollTo(y0, 4000);
  const c = await s.ctx.newCDPSession(pg); await c.send('Emulation.setCPUThrottlingRate', { rate: +thr });
  const r = await pg.evaluate(async ([y0, y1, ms]) => { const d = []; let last = performance.now(); const t0 = last;
    await new Promise((ok) => { (function f(t) { const n = performance.now(); d.push(n - last); last = n; const u = Math.min(1, (n - t0) / ms); window.scrollTo(0, y0 + (y1 - y0) * u); if (u < 1) requestAnimationFrame(f); else ok(); })(); });
    d.shift(); d.sort((p, q) => p - q); return { frames: d.length, fps: +(d.length / (ms / 1000)).toFixed(1), median: +d[d.length >> 1].toFixed(1), p95: +d[Math.floor(d.length * 0.95)].toFixed(1), worst: +d[d.length - 1].toFixed(1), over34: d.filter((v) => v > 34).length }; }, [y0, y1, +sec * 1000]);
  console.log(thr + 'x slower,', a, 'to', b, JSON.stringify(r)); await s.b.close();
})();
