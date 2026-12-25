// Every page at many sizes and in both languages: nothing runs off the side, no words are cut, no story picture gets too small.
// node fit.cjs            all pages       PAGES=/,/system SIZES=390x844 node fit.cjs      only these
const { open, BASE } = require('./pw.cjs');
const PAGES = (process.env.PAGES || '/,/system,/3d-design,/surya-kavach,/how-solar-works,/blog,/blog/solar-subsidy-up,/book').split(',');
const SIZES = (process.env.SIZES || '320x568,390x844,600x960,820x1180,844x390,1024x768,1366x625,1920x1080').split(',').map((x) => x.split('x').map(Number));
(async () => { let bad = 0;
  for (const page of PAGES) for (const q of ['', '?lang=hi']) { const line = [];
    for (const [W, H] of SIZES) { const s = await open(BASE + page + q, W, H, { wait: 1500, touch: W < 1100 }), pg = s.pg;
      const r = await pg.evaluate(() => { const o = new Set(), vw = innerWidth;
        document.querySelectorAll('main *, footer *, header *').forEach((e) => { if (e.closest('svg, .gl-track, .shot-box, .stry-stage, .pz, .sh, .wy-pic, [hidden], .sr, .skip, .is-hi, .is-en, .kh, .hr-glint') || getComputedStyle(e).visibility === 'hidden') return; const b = e.getBoundingClientRect(); if (b.width > 1 && b.height > 1 && (b.right > vw + 1.5 || b.left < -1.5)) o.add((e.id || e.className || e.tagName) + ''); });
        const clip = [...document.querySelectorAll('button, .fm-opt, .bt, dt, dd, h1, h2, h3, .ch-p, .tr-names p, .ar-text table')].filter((e) => e.offsetWidth && e.scrollWidth > e.clientWidth + 2 && !e.closest('[hidden], .gl-track, .shot-box, .pz')).map((e) => e.className || e.tagName + ':' + e.textContent.slice(0, 20));
        const st = [...document.querySelectorAll('.stry.is-live')].map((x) => [...x.querySelectorAll('.shot-box')].map((b) => Math.round(b.offsetHeight))).map((a) => Math.min(...a)); return { sw: document.documentElement.scrollWidth, over: [...o].slice(0, 6), clip: [...new Set(clip)].slice(0, 6), smallest: st }; });
      const no = r.sw > W || r.over.length || r.clip.length || Math.min(...r.smallest) < 120 || s.errs.length; if (no) { bad++; line.push(`\n  LOOK ${W}x${H} ${JSON.stringify(r)} ${JSON.stringify(s.errs).slice(0, 300)}`); } else line.push(`${W}x${H}`); await s.b.close(); }
    console.log((page + q).padEnd(34), line.join(' ')); }
  console.log(bad ? bad + ' to look at' : 'all fit'); })();
