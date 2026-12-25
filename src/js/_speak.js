
  // the language: what a link asks for, what this visitor chose last time, or what his phone is set to. Then the switch in the header and the footer
  (function () {
    var q = /[?&]lang=(hi|en)/.exec(location.search), l = q ? q[1] : store('lang') || (/^hi/i.test(navigator.language || '') ? 'hi' : 'en');
    if (l === 'hi') setLang('hi', true);
    // the Hindi letters are fetched as a finger or the mouse comes near the button, and the page turns over once they are there: it never jumps after that
    var letters = null, fetchLetters = function () { return letters = letters || (document.fonts && document.fonts.load ? Promise.all([400, 500, 600].map(function (w) { return document.fonts.load(w + ' 16px Poppins', 'हि'); })) : Promise.resolve()); };
    all('.js-lang').forEach(function (b) {
      ['pointerenter', 'touchstart', 'focus'].forEach(function (ev) { b.addEventListener(ev, fetchLetters, { passive: true, once: true }); });
      b.addEventListener('click', function () {
        if (LANG === 'hi') return setLang('en'); var done = false, go = function () { if (!done) { done = true; setLang('hi'); } }; fetchLetters().then(go, go); setTimeout(go, 900);
      });
    });
  })();
