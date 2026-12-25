// the savings go along: calculator -> popup -> WhatsApp text; the shared link; the finished step
const { open, SHOTS } = require('./pw.cjs');
(async () => { const [,, W, H, tag, q] = process.argv; const s = await open('http://127.0.0.1:8791/index.html' + (q || ''), +W, +H, { wait: 2600 }), pg = s.pg; const wa = [];
  await s.ctx.route(/wa\.me|whatsapp\.com|calendar\.google/, (r) => { wa.push(r.request().url()); r.fulfill({ body: 'ok' }); });
  if (q) { await pg.waitForTimeout(1200); console.log('landed at', await pg.evaluate(() => [Math.round(document.getElementById('calc').getBoundingClientRect().top), document.getElementById('calcBill').value, document.getElementById('cxSize').textContent])); await pg.screenshot({ path: `${SHOTS}/ca_${tag}_land.jpg`, type: 'jpeg', quality: 86 }); }
  const y = await s.topOf('#calc'); await s.scrollTo(y - 60, 1200);
  await pg.fill('#calcBill', '4200'); await pg.evaluate(() => document.getElementById('calcBill').blur()); await pg.waitForTimeout(600);
  await pg.screenshot({ path: `${SHOTS}/ca_${tag}_calc.jpg`, type: 'jpeg', quality: 86 });
  await pg.evaluate(() => { document.getElementById('calcSend').addEventListener('click', (e) => { e.preventDefault(); window.__send = document.getElementById('calcSend').href; }); document.getElementById('calcSend').click(); });
  console.log('TO FAMILY\n' + decodeURIComponent((await pg.evaluate(() => window.__send)).split('text=')[1]));
  console.log('inline form band', await pg.evaluate(() => [...document.querySelectorAll('#bookInline [data-k=bill]')].map((b) => b.getAttribute('aria-pressed'))));
  await pg.evaluate(() => document.getElementById('calcBook').click()); await pg.waitForTimeout(700); await pg.screenshot({ path: `${SHOTS}/ca_${tag}_1.jpg`, type: 'jpeg', quality: 86 });
  const go = () => pg.evaluate(() => document.querySelector('#modal [data-next]').click()), pick = (k, v) => pg.click(`#modal [data-k=${k}][data-v="${v}"]`);
  await pg.fill('#fmPin', '282005'); await go(); await pg.waitForTimeout(500); await pick('house', 0); await pick('roof', 1); await go(); await pg.waitForTimeout(500); await pick('day', 2); await pick('time', 1); await go(); await pg.waitForTimeout(500);
  await pg.fill('#fmName', 'Ravi Sharma'); await pg.fill('#fmWa', '9876543210'); await pg.waitForTimeout(300); await pg.screenshot({ path: `${SHOTS}/ca_${tag}_4.jpg`, type: 'jpeg', quality: 86 });
  const [pop] = await Promise.all([pg.waitForEvent('popup').catch(() => null), pg.evaluate(() => document.querySelector('#modal [data-next]').click())]); await pg.waitForTimeout(900);
  console.log('BOOKING\n' + decodeURIComponent((pop ? pop.url() : wa[0] || '?text=none').split('text=')[1] || '')); await pg.bringToFront(); await pg.waitForTimeout(700);
  await pg.screenshot({ path: `${SHOTS}/ca_${tag}_5.jpg`, type: 'jpeg', quality: 86 });
  console.log('CALENDAR', decodeURIComponent(await pg.evaluate(() => document.querySelector('#modal .fm-more a').href))); console.log('errors', JSON.stringify(s.errs.filter((e) => !/404/.test(e)))); await s.b.close(); })();
