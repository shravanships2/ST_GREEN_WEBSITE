// The switch between the two languages, on every page: nothing stays behind in English, the place on the page is kept, and English comes back word for word.
const { open, BASE } = require('./pw.cjs');
const KEEP = /^(B-|ST|GREEN|Green|SOLAR|ENERGY|Energy|Solar|TOPCon|HJT|JSW|Magsure|ZAM|Pre-GI|Pre|GI|Adani|Waaree|Havells|Polycab|Sungrow|SUNGROW|Fischer|WhatsApp|RCC|RCS|KM|SB|HIG|kW|kWp|mm|sq|S&P|SP|Global|English|AM|PM|am|pm|W|N|D|UP|e|g|UPNEDA|AC)$/;
const PAGES = (process.env.PAGES || '/,/system,/3d-design,/surya-kavach,/how-solar-works,/blog,/blog/solar-subsidy-up,/blog/on-grid-or-hybrid,/blog/why-structures-rust,/book').split(',');
(async () => { let bad = 0;
  for (const page of PAGES) for (const [W, H] of [[1440, 900], [390, 844]]) {
    const s = await open(BASE + page, W, H, { wait: 1800 }), pg = s.pg;
    const texts = () => pg.evaluate(() => { const o = [], w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode())) { const p = n.parentNode; if (n.nodeValue.trim() && !p.closest('script,style,noscript,.ld,.pz-page,#glNow,output,.inv,[data-count],#pzDate,#pzTime,#pzWhen,#pzClock,#pzUnits') && !(p.closest('.is-en,.is-hi') && getComputedStyle(p.closest('.is-en,.is-hi')).display === 'none')) o.push(n.nodeValue.replace(/\s+/g, ' ').trim()); } return o; });
    const mark = await pg.evaluate(() => { const a = [...document.querySelectorAll('main > section, main > article')]; const t = a[Math.floor(a.length / 2)]; t.setAttribute('data-mark', ''); return t.getBoundingClientRect().top + scrollY; });
    await s.scrollTo(Math.max(0, mark - 40), 2400); const before = await texts(), at = () => pg.evaluate(() => Math.round(document.querySelector('[data-mark]').getBoundingClientRect().top)), a0 = await at();
    await pg.evaluate(() => document.querySelector('.js-lang').click()); await pg.waitForTimeout(700); const hi = await texts(), a1 = await at();
    const left = [...new Set(hi.filter((t) => (t.match(/[A-Za-z][A-Za-z-]*/g) || []).some((x) => x.length > 1 && !KEEP.test(x))))];
    await pg.evaluate(() => document.querySelector('.js-lang').click()); await pg.waitForTimeout(700); const back = await texts(), a2 = await at();
    const same = before.length === back.length && before.every((t, i) => t === back[i]), kept = a0 < -200 || (Math.abs(a1 - a0) <= 3 && Math.abs(a2 - a0) <= 3); if (!same || left.length || !kept || s.errs.length) bad++;
    console.log(page, W + 'x' + H, 'left in English:', JSON.stringify(left).slice(0, 500), '| English comes back:', same, same ? '' : JSON.stringify(before.filter((t, i) => t !== back[i]).slice(0, 5)), '| place:', a0, a1, a2, '| errors', s.errs.length);
    await s.b.close();
  }
  console.log(bad ? bad + ' to look at' : 'both languages complete'); })();
