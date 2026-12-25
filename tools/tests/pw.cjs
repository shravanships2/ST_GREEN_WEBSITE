// Opens the site in a local Chrome. Start the local server first: python3 tools/serve.py
// PAGE=/system node tools/tests/places.cjs ...   chooses the page; without it a test opens the page it was written for.
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const fs = require('fs'), path = require('path'); const SHOTS = process.env.SHOTS || '/tmp/shots'; fs.mkdirSync(SHOTS, { recursive: true });
const BASE = 'http://127.0.0.1:8791', at = (p) => BASE + (process.env.PAGE || p || '/');
async function open(url, W, H, opts) {
  opts = opts || {};
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--force-color-profile=srgb'] }), mobile = W <= 760;
  const ctx = await b.newContext({ viewport: { width: W, height: H }, isMobile: opts.touch !== undefined ? opts.touch : mobile, hasTouch: opts.touch !== undefined ? opts.touch : mobile, deviceScaleFactor: opts.dpr || 1, reducedMotion: opts.reduce ? 'reduce' : 'no-preference' });
  const pg = await ctx.newPage(), errs = [];
  pg.on('pageerror', (e) => errs.push(e.message)); pg.on('console', (m) => { if (m.type() === 'error') errs.push('console: ' + m.text().slice(0, 200)); });
  await pg.goto(url, { waitUntil: 'load' }); await pg.evaluate(() => document.fonts.ready); await pg.waitForTimeout(opts.wait || 900);
  const scrollTo = async (y, wait) => { await pg.evaluate((y) => { if (window.__lenis) window.__lenis.scrollTo(y, { immediate: true, force: true }); else window.scrollTo(0, y); }, y); await pg.waitForTimeout(wait === undefined ? 900 : wait); };
  const topOf = (sel) => pg.evaluate((sel) => { const e = document.querySelector(sel); return e ? e.getBoundingClientRect().top + window.scrollY : null; }, sel);
  return { b, ctx, pg, errs, scrollTo, topOf };
}
// opens the booking window with whichever button is there
const book = (pg) => pg.evaluate(() => document.querySelector('#hdr [data-book], [data-book]').click());
module.exports = { open, SHOTS, BASE, at, book };
