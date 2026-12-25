
  // the language: what a link asks for, what this visitor chose last time, or what his phone is set to. Then the switch in the header and the footer
  (function () {
    var q = /[?&]lang=(hi|en)/.exec(location.search), l = q ? q[1] : store('lang') || (/^hi/i.test(navigator.language || '') ? 'hi' : 'en');
    if (l === 'hi') setLang('hi', true);
    Array.prototype.forEach.call(document.querySelectorAll('.js-lang'), function (b) { b.addEventListener('click', function () { setLang(LANG === 'hi' ? 'en' : 'hi'); }); });
  })();
