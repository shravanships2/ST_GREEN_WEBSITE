// The popup never scrolls: every step at many screen sizes, with the keyboard open, and the phone's own Back button.
// node popup.cjs [pictures]     pictures: also saves a picture of every step at three sizes
const { open, SHOTS } = require('./pw.cjs');
const SIZES = process.env.SIZES ? process.env.SIZES.split(',').map((x) => x.split('x').map(Number)) : [[320, 568], [360, 480], [360, 520], [360, 560], [360, 640], [375, 553], [375, 667], [390, 664], [390, 844], [412, 780], [412, 915], [640, 360], [667, 375], [844, 390], [768, 1024], [1024, 500], [1280, 560], [1366, 625], [1440, 900]];
const PICS = { '360x560': 1, '360x480': 1, '390x844': 1, '844x390': 1, '1366x625': 1 };
(async () => {
  let bad = 0; const all = process.argv[2] === 'pictures';
  for (const [W, H] of SIZES) {
    const s = await open('http://127.0.0.1:8791/index.html', W, H, { wait: 2400, touch: H < 500 || W < 900 }); const pg = s.pg, out = [];
    await s.ctx.route('https://wa.me/**', (r) => r.fulfill({ body: 'ok' })); await s.ctx.route('https://api.whatsapp.com/**', (r) => r.fulfill({ body: 'ok' }));
    const look = async (n) => {
      await pg.waitForTimeout(560);
      const r = await pg.evaluate(() => { const q = (x) => document.querySelector('#modal ' + x), sh = q('.pop-sheet'), a = sh.getBoundingClientRect(), g = q('.fm-go').getBoundingClientRect(), b = q('.fm-back'), bd = q('.fm-body'), X = q('.pop-x').getBoundingClientRect();
        const cut = [...document.querySelectorAll('#modal .fm-step.on *')].filter((e) => { const c = e.getBoundingClientRect(), p = bd.getBoundingClientRect(); return c.width && (c.bottom > p.bottom + 1.5 || c.right > p.right + 1.5); }).length;
        const over = [...document.querySelectorAll('#modal .fm-step.on .fm-opt')].filter((e) => e.scrollHeight > e.clientHeight + 1 || e.scrollWidth > e.clientWidth + 1).length;
        return { fit: +document.getElementById('modal').getAttribute('data-fit'), typing: document.getElementById('modal').classList.contains('typing'), sheet: [Math.round(a.top), Math.round(a.bottom)], h: Math.round(a.height), go: Math.round(g.bottom), goH: Math.round(g.height), back: b ? Math.round(b.getBoundingClientRect().width) : 0, scroll: sh.scrollHeight - sh.clientHeight, cut, over, vh: innerHeight, x: X.width ? Math.round(X.top) : null }; });
      const ok = r.sheet[0] >= 0 && r.sheet[1] <= r.vh + 1 && r.go <= r.vh && r.scroll <= 0 && !r.cut && !r.over && r.fit < 4; if (!ok) bad++;
      out.push(`${n}:${ok ? 'ok' : 'BAD ' + JSON.stringify(r)} fit${r.fit} ${r.h}px`);
      if (all && PICS[W + 'x' + H]) await pg.screenshot({ path: `${SHOTS}/pop_${W}x${H}_${n}.jpg`, type: 'jpeg', quality: 84 });
      return r;
    };
    const go = () => pg.evaluate(() => document.querySelector('#modal [data-next]').click()), pick = (k, v) => pg.click(`#modal [data-k=${k}][data-v="${v}"]`);
    await pg.evaluate(() => document.querySelector('.hr-cta [data-book]').click()); await look('1');
    await go(); await look('1empty');
    await pick('bill', 1); await pg.click('#fmPin');
    if (W < 700 && H > 500) { await pg.setViewportSize({ width: W, height: H - 262 }); await pg.waitForTimeout(300); const k = await look('1keys'); if (!k.typing && k.h > k.vh - 8) { bad++; out.push('1keys: NOT IN TYPING MODE'); } await pg.setViewportSize({ width: W, height: H }); }
    await pg.fill('#fmPin', '282005'); await pg.waitForTimeout(200); await go(); await look('2'); await go(); await look('2empty');
    await pick('house', 0); await pick('roof', 1); await go(); await look('3'); await pick('day', 2); await go(); await look('4');
    if (W < 700 && H > 500) { await pg.click('#fmWa'); await pg.setViewportSize({ width: W, height: H - 262 }); await pg.waitForTimeout(300); await look('4keys'); await pg.setViewportSize({ width: W, height: H }); }
    // back with the button, then with the browser's own Back
    const step = () => pg.evaluate(() => document.querySelector('#modal .fm-count').textContent);
    await pg.click('#modal [data-back]'); await pg.waitForTimeout(200); const a = await step(); await pg.evaluate(() => history.back()); await pg.waitForTimeout(400); const b = await step();
    if (a !== 'Step 3 of 4' || b !== 'Step 2 of 4') { bad++; out.push('BACK BROKEN ' + a + ' / ' + b); }
    await go(); await go(); await pg.fill('#fmName', 'Ravi Kumar'); await pg.fill('#fmWa', '9876543210'); await go(); await pg.waitForTimeout(500); await look('5done');
    await pg.evaluate(() => history.back()); await pg.waitForTimeout(700); const shut = await pg.evaluate(() => document.getElementById('modal').hidden); if (!shut) { bad++; out.push('BACK DID NOT CLOSE'); }
    // open, close with the cross: the history is as it was, and the page can be scrolled again
    const len = await pg.evaluate(() => history.length); await pg.evaluate(() => document.querySelector('.hr-cta [data-book]').click()); await pg.waitForTimeout(500); await pg.click('#modal .pop-x'); await pg.waitForTimeout(700);
    const end = await pg.evaluate(() => [document.getElementById('modal').hidden, document.documentElement.style.overflow, history.state]); if (!end[0] || end[1] || end[2]) { bad++; out.push('AFTER CLOSE ' + JSON.stringify(end)); }
    const errs = s.errs.filter((e) => !/404/.test(e)); if (errs.length) { bad++; out.push('ERRORS ' + JSON.stringify(errs)); }
    console.log(`${W}x${H}`, out.join(' | ')); await s.b.close();
  }
  console.log(bad ? bad + ' PROBLEMS' : 'all fit, nothing scrolls');
})();
