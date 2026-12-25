// node try.cjs W H tag [hand]
const { open, SHOTS } = require('./pw.cjs');
(async () => { const [,, W, H, tag, hand] = process.argv; const s = await open('http://127.0.0.1:8791/index.html', +W, +H, { wait: 2500, dpr: +(process.env.DPR || 1) }), pg = s.pg;
  const y = await pg.evaluate((H) => { const e = document.getElementById('try'), r = e.getBoundingClientRect(); return [e.hidden, Math.round(r.top + scrollY + Math.max(0, (r.height - H) / 2)), r.height]; }, +H);
  console.log('hidden, y, height', y); await s.scrollTo(y[1], 400);
  if (!hand) { for (let i = 0; i < 12; i++) { await pg.screenshot({ path: `${SHOTS}/try_${tag}_${String(i).padStart(2, '0')}.jpg`, type: 'jpeg', quality: 88 }); await pg.waitForTimeout(500); } }
  else { await pg.waitForTimeout(1500); const b = await pg.evaluate(() => { const r = document.getElementById('tryPlates').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; });
    const P = (u, v) => [b[0] + b[2] * u, b[1] + b[3] * v]; await pg.mouse.move(...P(0.56, 0.3)); await pg.mouse.down();
    for (let i = 0; i <= 24; i++) { const u = i / 24; await pg.mouse.move(...P(0.56 + 0.36 * u, 0.3 + 0.12 * Math.sin(u * 9) + 0.3 * u)); await pg.waitForTimeout(16); }
    await pg.screenshot({ path: `${SHOTS}/try_${tag}_h0.jpg`, type: 'jpeg', quality: 88 }); await pg.mouse.up();
    for (let i = 1; i < 10; i++) { await pg.waitForTimeout(650); await pg.screenshot({ path: `${SHOTS}/try_${tag}_h${i}.jpg`, type: 'jpeg', quality: 88 }); } }
  console.log('errors', JSON.stringify(s.errs.filter((e) => !/404/.test(e)))); await s.b.close(); })();
