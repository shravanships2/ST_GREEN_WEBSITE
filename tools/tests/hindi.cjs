// The switch between the two languages: nothing stays behind in English, the place on the page is kept, and English comes back word for word.
const { open, SHOTS } = require('./pw.cjs');
const KEEP = /^(B-|ST|GREEN|Green|SOLAR|ENERGY|Energy|Solar|TOPCon|HJT|JSW|Magsure|ZAM|Pre-GI|Pre|GI|Adani|Waaree|Havells|Polycab|Sungrow|SUNGROW|Fischer|WhatsApp|RCC|RCS|KM|SB|HIG|kW|mm|sq|S&P|SP|Global|English|AM|PM|W|N|D|UP|e|g)$/;
(async () => { let bad = 0;
  for (const [W, H] of [[1440, 900], [390, 844]]) {
    const s = await open('http://127.0.0.1:8791/index.html', W, H, { wait: 2600 }), pg = s.pg;
    const texts = () => pg.evaluate(() => { const o = [], w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode())) if (n.nodeValue.trim() && !n.parentNode.closest('script,style,noscript,.ld,#glNow,output,.inv,[data-count]')) o.push(n.nodeValue.replace(/\s+/g, ' ').trim()); return o; });
    const y = await s.topOf('#work'); await s.scrollTo(y - 40, 2600); const before = await texts(), at = () => pg.evaluate(() => Math.round(document.getElementById('work').getBoundingClientRect().top)), a0 = await at();
    await pg.evaluate(() => document.querySelector('.js-lang').click()); await pg.waitForTimeout(700); const hi = await texts(), a1 = await at();
    const left = [...new Set(hi.filter((t) => (t.match(/[A-Za-z][A-Za-z-]*/g) || []).some((x) => x.length > 1 && !KEEP.test(x))))];
    await pg.evaluate(() => document.querySelector('.js-lang').click()); await pg.waitForTimeout(700); const back = await texts(), a2 = await at();
    const same = before.length === back.length && before.every((t, i) => t === back[i]); if (!same || left.length || Math.abs(a1 - a0) > 3 || Math.abs(a2 - a0) > 3) bad++;
    console.log(W + 'x' + H, 'left in English:', JSON.stringify(left), '| English comes back:', same, same ? '' : JSON.stringify(before.filter((t, i) => t !== back[i]).slice(0, 5)), '| place kept:', a0, a1, a2, '| errors', s.errs.filter((e) => !/404/.test(e)).length);
    await s.b.close();
  }
  console.log(bad ? 'SOMETHING IS WRONG' : 'both languages complete'); })();
