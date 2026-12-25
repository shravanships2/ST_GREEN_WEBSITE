// the finished roof: turns by itself, by the mouse, and goes home when the story goes on
const { open, SHOTS } = require('./pw.cjs');
(async () => { const [,, W, H, tag] = process.argv; const s = await open('http://127.0.0.1:8791/index.html', +W, +H, { wait: 2600, dpr: +(process.env.DPR || 1) }), pg = s.pg; let n = 0;
  const st = await pg.evaluate(() => { const e = document.getElementById('plan'); return [e.getBoundingClientRect().top + scrollY, e.offsetHeight]; }), H1 = +H;
  await s.scrollTo(Math.round(st[0] + (st[1] - H1) * 0.2), 2500); await s.scrollTo(Math.round(st[0] + (st[1] - H1) * 0.32), 1500);
  const snap = async () => { await pg.screenshot({ path: `${SHOTS}/tn_${tag}_${String(n++).padStart(2, '0')}.jpg`, type: 'jpeg', quality: 88 }); };
  console.log('free', await pg.evaluate(() => document.querySelector('#ds-build .shot-box').className)); await snap(); await pg.waitForTimeout(3500); await snap();
  const b = await (await pg.$('#ds-build .shot-box')).boundingBox(), cx = Math.max(10, b.x) + Math.min(b.width, +W) / 2, cy = b.y + b.height * 0.5;
  if (+W > 760) { await pg.mouse.move(cx, cy); await pg.mouse.down(); for (let i = 1; i <= 20; i++) { await pg.mouse.move(cx + i * 14, cy); await pg.waitForTimeout(16); if (i === 10) await snap(); } await pg.mouse.up(); }
  else { const c = await s.ctx.newCDPSession(pg), T = (t, x) => c.send('Input.dispatchTouchEvent', { type: t, touchPoints: t === 'touchEnd' ? [] : [{ x, y: cy }] }); await T('touchStart', cx + 90); for (let i = 1; i <= 20; i++) { await T('touchMove', cx + 90 - i * 9); await pg.waitForTimeout(16); if (i === 10) await snap(); } await T('touchEnd'); }
  await pg.waitForTimeout(60); await snap(); await pg.waitForTimeout(700); await snap(); await pg.waitForTimeout(2500); await snap();
  for (const p of [0.41, 0.43, 0.45, 0.48]) { await s.scrollTo(Math.round(st[0] + (st[1] - H1) * p), 500); await snap(); }
  console.log('errors', JSON.stringify(s.errs.filter((e) => !/404/.test(e)))); await s.b.close(); })();
