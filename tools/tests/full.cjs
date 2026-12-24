// The whole page as one long picture: node full.cjs W H out.jpg   (REDUCE=1: without motion)
const { open, SHOTS } = require('./pw.cjs');
(async () => { const [,, W, H, out] = process.argv; const s = await open('http://127.0.0.1:8791/index.html', +W, +H, { wait: 2500, reduce: !!process.env.REDUCE });
  const h = await s.pg.evaluate(() => document.documentElement.scrollHeight); for (let y = 0; y < h; y += +H * 0.8) await s.scrollTo(y, 160); await s.scrollTo(0, 500);
  await s.pg.screenshot({ path: out, type: 'jpeg', quality: 80, fullPage: true }); console.log(h, JSON.stringify(s.errs.filter((e) => !/404/.test(e)))); await s.b.close(); })();
