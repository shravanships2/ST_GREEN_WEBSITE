// The one shot of the story: from the structure into its pillar and through the weather. node film.cjs W H tag from to n [reduce]
// Also measures the moment where the page's picture hands over to the film: nothing may jump there.
const { open, SHOTS } = require('./pw.cjs'); const fs = require('fs');
(async () => {
  const [,, W, H, tag, a, b, n, red] = process.argv; const s = await open('http://127.0.0.1:8791/index.html', +W, +H, { wait: 3000, reduce: !!red }), pg = s.pg;
  const st = await pg.evaluate(() => { const e = document.getElementById('story'); return [e.getBoundingClientRect().top + scrollY, e.offsetHeight]; }), at = (p) => Math.round(st[0] + (st[1] - +H) * p);
  await s.scrollTo(at(0.05), 4500);
  for (let i = 0; i < +n; i++) { const p = +a + (+b - +a) * i / (+n - 1); await s.scrollTo(at(p), i ? 1100 : 2200); await pg.screenshot({ path: `${SHOTS}/fi_${tag}_${String(i).padStart(2, '0')}.jpg`, type: 'jpeg', quality: 80 }); }
  // the hand-over: the first place where the film stands on the page, against the picture just before it
  let lo = 0.05, hi = 0.5; const on = async (p) => { await s.scrollTo(at(p), 900); return pg.evaluate(() => getComputedStyle(document.querySelector('.fl')).opacity > 0.99 && getComputedStyle(document.querySelector('.fl')).visibility !== 'hidden'); };
  for (let i = 0; i < 11; i++) { const m = (lo + hi) / 2; if (await on(m)) hi = m; else lo = m; }
  await on(lo); await pg.screenshot({ path: `${SHOTS}/fi_${tag}_before.png` }); await on(hi); await pg.screenshot({ path: `${SHOTS}/fi_${tag}_after.png` });
  console.log('hand-over at', hi.toFixed(4), 'errors', JSON.stringify(s.errs.filter((e) => !/404/.test(e)))); await s.b.close();
})();
