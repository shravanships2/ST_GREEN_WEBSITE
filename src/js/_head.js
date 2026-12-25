
(function () {
  'use strict';
  /* What the owner sets in settings.js (public/settings.js), with what holds where he has set nothing.
     Bookings: with bookingLink empty, the last tap opens WhatsApp with the whole booking written out, ready to send to WHATSAPP.
     With a Make.com webhook link (or the web app link of tools/form-to-sheet.gs) in it, bookings go there instead. */
  var SET = window.STG || {}, KV = SET.kavach || {};
  var CONFIG = { FORM_ENDPOINT: SET.bookingLink || '', WHATSAPP: '919762669501', HELLO: 'Hello, I want solar on my roof.' };
  var REDUCE = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var ROOT = document.documentElement.getAttribute('data-root') || '';      // the way up to the front page's folder
  var el = function (i) { return document.getElementById(i); };
  var all = function (q, r) { return Array.prototype.slice.call((r || document).querySelectorAll(q)); };
  function seen(node, f, o) {                   // calls f(true or false) as the node comes on and off the screen
    if (!node) return; if (!('IntersectionObserver' in window)) return f(true);
    new IntersectionObserver(function (es) { f(es[es.length - 1].isIntersecting); }, o || {}).observe(node);
  }

  function pinArea(pin) {                       // 'Agra' or 'Mathura' for a PIN code we serve, false for one we do not, null while it is incomplete
    if (!/^\d{6}$/.test(pin)) return null;
    if (/^28[23]/.test(pin)) return 'Agra';
    if (/^281/.test(pin)) return 'Mathura';
    return false;
  }
