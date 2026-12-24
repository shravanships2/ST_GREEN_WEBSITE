// Screenshots along the page. node places.cjs W H tag name:sel|name:sel@p ...   (sel@p: share p of the way through a story)
const { open, SHOTS } = require('./pw.cjs');
(async () => {
  const [,, W, H, tag, ...items] = process.argv;
  const s = await open('http://127.0.0.1:8791/index.html', +W, +H, { wait: 3200, dpr: +(process.env.DPR || 1), reduce: !!process.env.REDUCE });
  console.log(await s.pg.evaluate(() => [document.documentElement.scrollWidth, innerWidth, document.documentElement.scrollHeight].join('/')));
  for (const it of items) {
    const [name, where] = it.split(':'); let y; const [sel, p] = where.split('@');
    if (p !== undefined) { const st = await s.pg.evaluate((q) => { const e = document.querySelector(q), r = e.getBoundingClientRect(); return [r.top + scrollY, e.offsetHeight]; }, sel); y = Math.round(st[0] + (st[1] - +H) * +p); }
    else y = /^\d+$/.test(sel) ? +sel : Math.round(await s.topOf(sel));
    await s.scrollTo(y, +(process.env.WAIT || 1700));
    await s.pg.screenshot({ path: `${SHOTS}/e_${tag}_${name}.jpg`, type: 'jpeg', quality: 82 });
  }
  console.log('errors', JSON.stringify(s.errs.filter((e) => !/404/.test(e)))); await s.b.close();
})();
