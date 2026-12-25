const { open } = require('./pw.cjs');
(async () => { const s = await open('http://127.0.0.1:8791/index.html', 390, 844, { wait: 2600, dpr: 3 }), pg = s.pg;
  await pg.evaluate(() => { window.__open = 0; const c = window.createImageBitmap; window.createImageBitmap = function () { return c.apply(window, arguments).then((b) => { window.__open += b.width * b.height * 4; const w = b.width * b.height * 4, z = b.close.bind(b); b.close = () => { window.__open -= w; z(); }; return b; }); }; });
  const st = await pg.evaluate(() => ['story', 'plan'].map((i) => { const e = document.getElementById(i); return [e.getBoundingClientRect().top + scrollY, e.offsetHeight]; })), mb = () => pg.evaluate(() => Math.round(window.__open / 1048576)), o = [];
  for (const [k, p] of [[0, 0.1], [0, 0.35], [0, 0.55], [0, 0.7], [0, 0.95]]) { const a = st[k][0] + (st[k][1] - 844) * p; await s.scrollTo(Math.round(a), 1800); o.push('story ' + p + ': ' + await mb()); }
  await s.scrollTo(Math.round(st[1][0] - 844 * 1.6), 1200); o.push('between: ' + await mb());
  for (const p of [0.05, 0.3, 0.6, 0.95]) { await s.scrollTo(Math.round(st[1][0] + (st[1][1] - 844) * p), 1800); o.push('plan ' + p + ': ' + await mb()); }
  await s.scrollTo(await s.topOf('#book'), 1500); o.push('at the form: ' + await mb());
  await s.scrollTo(Math.round(st[0][0] + (st[0][1] - 844) * 0.5), 1500); o.push('back in the film: ' + await mb()); 
  console.log('MB of unpacked pictures\n ' + o.join('\n '), '\nerrors', JSON.stringify(s.errs.filter((e) => !/404/.test(e)))); await s.b.close(); })();
