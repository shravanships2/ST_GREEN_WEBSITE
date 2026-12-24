(function () {
  'use strict';
  /* Bookings. With FORM_ENDPOINT empty, the last tap opens WhatsApp with the whole booking written out, ready to send to WHATSAPP.
     Put a Make.com webhook link (or the web app link of tools/form-to-sheet.gs) in FORM_ENDPOINT and bookings go there instead. */
  var CONFIG = { FORM_ENDPOINT: '', WHATSAPP: '919762669501', HELLO: 'Hello, I want solar on my roof.' };
  var REDUCE = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var el = function (i) { return document.getElementById(i); };

  function pinArea(pin) {                       // 'Agra' or 'Mathura' for a PIN code we serve, false for one we do not, null while it is incomplete
    if (!/^\d{6}$/.test(pin)) return null;
    if (/^28[23]/.test(pin)) return 'Agra';
    if (/^281/.test(pin)) return 'Mathura';
    return false;
  }

