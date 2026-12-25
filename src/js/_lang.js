
  /* ---------------- two languages ----------------
     The page is written in English. HI holds the Hindi of every line on it (src/data/hi.json). tr() gives a line of the script in the
     language on show; setLang() turns every text of the page over in place, so the visitor stays where he is. */
  var HI = {{HI}}, LANG = 'en', relang = [], turned = null;      // relang: what draws itself again in the other language
  function tr(s) { return LANG === 'hi' && HI[s] || s; }
  function flat(s) { return s.replace(/[\s\u00a0]+/g, ' ').trim(); }
  function store(k, v) { try { if (v === undefined) return JSON.parse(localStorage.getItem('stg.' + k)); localStorage.setItem('stg.' + k, JSON.stringify(v)); } catch (e) {} return null; }
  function gather() {                           // every text and every spoken label on the page, with its English kept beside it
    var o = [], own = '[data-own], script, style, noscript, .ld';
    Array.prototype.forEach.call(document.querySelectorAll('[data-t]'), function (n) { o.push({ n: n, html: n.innerHTML, k: n.getAttribute('data-t') }); });
    var w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null), n;
    while ((n = w.nextNode())) { var k = flat(n.nodeValue); if (HI[k] && !n.parentNode.closest(own + ', [data-t]')) o.push({ n: n, v: n.nodeValue, k: k }); }
    ['aria-label', 'alt', 'placeholder'].forEach(function (a) {
      Array.prototype.forEach.call(document.querySelectorAll('[' + a + ']'), function (n) { var k = flat(n.getAttribute(a)); if (HI[k] && !n.closest(own)) o.push({ n: n, a: a, v: n.getAttribute(a), k: k }); });
    });
    return o;
  }
  function turn(hi) {
    if (!turned) { if (!hi) return; turned = gather(); }
    turned.forEach(function (x) {
      if (x.html != null) x.n.innerHTML = hi ? HI[x.k] : x.html;
      else if (x.a) x.n.setAttribute(x.a, hi ? HI[x.k] : x.v);
      else x.n.nodeValue = hi ? x.v.match(/^\s*/)[0] + HI[x.k] + x.v.match(/\s*$/)[0] : x.v;
    });
  }
  function setLang(l, first) {                  // first: at the start, before anything has been measured
    if (l === LANG) return; LANG = l; var root = document.documentElement, hi = l === 'hi';
    var at = first ? null : document.elementFromPoint(window.innerWidth / 2, window.innerHeight * 0.4), top = 0; at = at && at.closest('section, footer'); if (at) top = at.getBoundingClientRect().top;
    turn(hi); root.lang = hi ? 'hi-IN' : 'en-IN'; document.title = tr(TITLE);
    Array.prototype.forEach.call(document.querySelectorAll('.js-lang'), function (b) { b.textContent = hi ? 'English' : 'हिन्दी'; b.lang = hi ? 'en' : 'hi'; b.setAttribute('aria-label', hi ? 'Read this page in English' : 'यह पेज हिन्दी में पढ़ें'); });
    Array.prototype.forEach.call(document.querySelectorAll('a[href^="https://wa.me/' + CONFIG.WHATSAPP + '"]'), function (a) { if (!a.closest('[data-own]')) a.href = 'https://wa.me/' + CONFIG.WHATSAPP + '?text=' + encodeURIComponent(tr(CONFIG.HELLO)); });
    relang.forEach(function (f) { f(); });
    if (at) jump(window.scrollY + at.getBoundingClientRect().top - top);      // what he was looking at stays where it is
    if (first) return;
    store('lang', l); try { if (/[?&]lang=/.test(location.search)) history.replaceState(history.state, '', location.pathname + location.search.replace(/([?&])lang=(hi|en)&?/, '$1').replace(/[?&]$/, '') + location.hash); } catch (e) {}      // a link's ?lang= has done its work
  }
  var TITLE = document.title;
