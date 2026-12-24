// The five links of the system list, the questions, the photo strip
const { open, SHOTS } = require('./pw.cjs');
(async () => { const [,, W, H, tag] = process.argv; const s = await open('http://127.0.0.1:8791/index.html', +W, +H, { wait: 3000 }); const pg = s.pg;
  for (let i = 0; i < 5; i++) { await s.scrollTo(await s.topOf('#system'), 900); await pg.evaluate((i) => document.querySelectorAll('#syList a')[i].click(), i); await pg.waitForTimeout(3200); await pg.screenshot({ path: `${SHOTS}/li_${tag}_${i}.jpg`, type: 'jpeg', quality: 80 }); }
  await s.scrollTo(await s.topOf('#questions') - 60, 1400); await pg.click('.qa:nth-child(3) summary'); await pg.waitForTimeout(700); await pg.screenshot({ path: `${SHOTS}/li_${tag}_5.jpg`, type: 'jpeg', quality: 80 });
  await pg.click('.qa:nth-child(1) summary'); await pg.waitForTimeout(700); console.log('open answers:', await pg.evaluate(() => [...document.querySelectorAll('.qa')].map((q) => +q.open).join('')));
  await s.scrollTo(await s.topOf('#gallery') - 90, 1600); await pg.screenshot({ path: `${SHOTS}/li_${tag}_6.jpg`, type: 'jpeg', quality: 80 }); console.log('errors', JSON.stringify(s.errs.filter((e) => !/404/.test(e)))); await s.b.close(); })();
