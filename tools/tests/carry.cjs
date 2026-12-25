// What a visitor answers goes along: quick booking -> popup -> another page -> the message. Also the shared savings link and the finished step.
// node carry.cjs W H tag
const { open, SHOTS, BASE } = require('./pw.cjs');
(async () => { const [,, W = 390, H = 844, tag = 'p'] = process.argv; let bad = 0; const ok = (n, v, w) => { const y = JSON.stringify(v) === JSON.stringify(w); if (!y) bad++; console.log(y ? 'ok  ' : 'BAD ', n, JSON.stringify(v), y ? '' : 'wanted ' + JSON.stringify(w)); };
  const s = await open(BASE + '/', +W, +H, { wait: 2000 }), pg = s.pg, wa = [];
  await s.ctx.route(/wa\.me|whatsapp\.com|calendar\.google/, (r) => { wa.push(r.request().url()); r.fulfill({ body: 'ok' }); });
  const on = (k, host) => pg.evaluate(([k, host]) => { const b = document.querySelector(host + ' [data-k=' + k + '][aria-pressed=true]'); return b ? +b.getAttribute('data-v') : null; }, [k, host || '#modal']);
  const go = async () => { await pg.evaluate(() => document.querySelector('#modal [data-next]').click()); await pg.waitForTimeout(450); }, pick = (k, v) => pg.click(`#modal [data-k=${k}][data-v="${v}"]`), step = () => pg.evaluate(() => (document.querySelector('#modal .fm-count') || {}).textContent);
  // a tap on the bill in the first screen opens the form with that bill
  await pg.click('#heroBook [data-bill="2"]'); await pg.waitForTimeout(600); ok('popup opens with the bill', await on('bill'), 2); await pg.screenshot({ path: `${SHOTS}/ca_${tag}_1.jpg`, type: 'jpeg', quality: 86 });
  await pg.fill('#fmPin', '282005'); await go(); await pick('house', 0); await pick('roof', 1); await pg.click('#modal .pop-x'); await pg.waitForTimeout(600);
  // the savings slider and the form beside it know it
  await s.scrollTo(await s.topOf('#calc') - 60, 1200); ok('slider stands at the middle of that bill', await pg.inputValue('#calcBill'), '4,500'); ok('form in the page has the bill', await on('bill', '#bookInline'), 2); ok('form in the page has the PIN code', await pg.inputValue('#fiPin'), '282005');
  await pg.fill('#calcBill', '7000'); await pg.evaluate(() => document.getElementById('calcBill').blur()); await pg.waitForTimeout(500); ok('an exact bill moves the answer', await on('bill', '#bookInline'), 3);
  await pg.evaluate(() => { const a = document.getElementById('calcSend'); a.addEventListener('click', (e) => { e.preventDefault(); window.__send = a.href; }); a.click(); }); const fam = decodeURIComponent((await pg.evaluate(() => window.__send)).split('text=')[1]); console.log('TO FAMILY\n' + fam);
  // another page: a day chosen there
  await pg.goto(BASE + '/surya-kavach'); await pg.waitForTimeout(1500); await s.scrollTo(await s.topOf('#visit'), 1200); await pg.click('#visitDays button:nth-child(4)'); await pg.waitForTimeout(700);
  ok('the bill came along', await on('bill'), 3); ok('the PIN code came along', await pg.inputValue('#fmPin'), '282005'); await go(); ok('house', await on('house'), 0); ok('roof', await on('roof'), 1); await go(); ok('the day', await on('day'), 3); await pick('time', 1); await go(); ok('last step', await step(), 'Step 4 of 4');
  await pg.fill('#fmName', 'Ravi Sharma'); await pg.fill('#fmWa', '9876543210'); await pg.waitForTimeout(300); await pg.screenshot({ path: `${SHOTS}/ca_${tag}_4.jpg`, type: 'jpeg', quality: 86 });
  const [pop] = await Promise.all([pg.waitForEvent('popup').catch(() => null), pg.evaluate(() => document.querySelector('#modal [data-next]').click())]); await pg.waitForTimeout(900);
  console.log('BOOKING\n' + decodeURIComponent((pop ? pop.url() : wa[0] || '?text=none').split('text=')[1] || '')); await pg.bringToFront(); await pg.waitForTimeout(700); await pg.screenshot({ path: `${SHOTS}/ca_${tag}_5.jpg`, type: 'jpeg', quality: 86 });
  console.log('CALENDAR', decodeURIComponent(await pg.evaluate(() => document.querySelector('#modal .fm-more a').href)));
  // the link a family member opens
  await pg.goto(BASE + '/?bill=4200#calc'); await pg.waitForTimeout(3200); ok('shared link: bill', await pg.inputValue('#calcBill'), '4,200'); const y = await pg.evaluate(() => Math.round(document.getElementById('calc').getBoundingClientRect().top)); ok('shared link: lands on the savings', Math.abs(y) < 90, true);
  for (const h of ['work', 'questions', 'book', 'design', 'care']) { await pg.goto(BASE + '/blog'); await pg.goto(BASE + '/#' + h); await pg.waitForTimeout(3000); ok('lands on #' + h, Math.abs(await pg.evaluate((h) => Math.round(document.getElementById(h).getBoundingClientRect().top), h)) < 90, true); }
  await pg.goto(BASE + '/blog/why-structures-rust'); await pg.evaluate(() => document.querySelector('.is-en a[href*="#try"]').click()); await pg.waitForTimeout(3800); ok('article leads to the steel test', await pg.evaluate(() => location.pathname + ' ' + (Math.abs(document.getElementById('try').getBoundingClientRect().top) < 90)), '/system true');
  ok('errors', s.errs.filter((e) => !/ERR_FAILED|wa\.me/.test(e)), []); console.log(bad ? bad + ' WRONG' : 'all answers go along'); await s.b.close(); })();
