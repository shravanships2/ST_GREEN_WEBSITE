// Frames across a stretch of the story: node strip.cjs W H tag from to n
const { open, SHOTS } = require('./pw.cjs');
(async () => { const [,, W, H, tag, a, b, n] = process.argv; const s = await open('http://127.0.0.1:8791/index.html', +W, +H, { wait: 2600 });
  const st = await s.pg.evaluate(() => { const e = document.getElementById('story'); return [e.offsetTop, e.offsetHeight]; });
  await s.scrollTo(st[0] + (st[1] - +H) * 0.3, 3500);
  for (let i = 0; i < +n; i++) { const p = +a + (+b - +a) * i / (+n - 1); await s.scrollTo(Math.round(st[0] + (st[1] - +H) * p), i ? 1000 : 1800); await s.pg.screenshot({ path: `${SHOTS}/st_${tag}_${i}.jpg`, type: 'jpeg', quality: 70 }); }
  await s.b.close(); })();
