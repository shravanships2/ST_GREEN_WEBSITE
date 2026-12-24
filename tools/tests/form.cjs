// The booking form, step by step, in the page or in the popup: node form.cjs W H tag inline|popup
const { open, SHOTS } = require('./pw.cjs');
(async () => {
  const [,, W, H, tag, mode] = process.argv;
  const s = await open('http://127.0.0.1:8791/index.html', +W, +H, { wait: 3000 }); const pg = s.pg, id = mode === 'popup' ? 'fm' : 'fi', host = mode === 'popup' ? '#bookModal' : '#bookInline';
  await s.ctx.route('https://wa.me/**', (r) => r.fulfill({ body: 'ok' })); await s.ctx.route('https://api.whatsapp.com/**', (r) => r.fulfill({ body: 'ok' }));
  const pic = async (n) => { await pg.waitForTimeout(700); if (mode === 'popup') await pg.screenshot({ path: `${SHOTS}/fo_${tag}_${n}.jpg`, type: 'jpeg', quality: 84 }); else { const e = await pg.$('.bk-form'); await e.screenshot({ path: `${SHOTS}/fo_${tag}_${n}.jpg`, type: 'jpeg', quality: 84 }); } };
  if (mode === 'popup') { await pg.evaluate(() => document.querySelector('.hr-cta [data-book]').click()); await pg.waitForTimeout(700); }
  else { const y = await s.topOf('#bookInline'); await s.scrollTo(y - 120, 1200); }
  const next = () => pg.click(host + ' [data-next]');
  await next(); await pic('0err');
  await pg.click(`${host} [data-k=bill][data-v="1"]`); await pg.fill('#' + id + 'Pin', '282005'); await pic(1); await next();
  await pg.waitForTimeout(400); await pg.click(`${host} [data-k=house][data-v="0"]`); await pg.click(`${host} [data-k=roof][data-v="1"]`); await pic(2); await next();
  await pg.waitForTimeout(400); await pg.click(`${host} [data-k=day][data-v="1"]`); await pg.click(`${host} [data-k=time][data-v="1"]`); await pic(3); await next();
  await pg.waitForTimeout(400); await next(); await pg.waitForTimeout(200); console.log('pages open after an empty last step:', s.ctx.pages().length);
  await pg.fill('#' + id + 'Name', 'Ravi Kumar'); await pg.fill('#' + id + 'Wa', '9876543210'); await pic(4);
  const [np] = await Promise.all([s.ctx.waitForEvent('page', { timeout: 5000 }).catch(() => null), next()]);
  if (np) { await np.waitForTimeout(400); console.log('opened:', decodeURIComponent(np.url())); await np.close(); } else console.log('NO PAGE OPENED');
  await pic(5); console.log('done text:', (await pg.textContent(host)).replace(/\s+/g, ' ').trim());
  console.log('errors', JSON.stringify(s.errs.filter((e) => !/404/.test(e)))); await s.b.close();
})();
