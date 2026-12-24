(function () {
  'use strict';
  /* Set FORM_ENDPOINT to your Google Apps Script web app URL (see form-to-sheet.gs) or to a Make.com webhook to receive bookings. */
  var CONFIG = { FORM_ENDPOINT: '' };
  var REDUCE = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var el = function (i) { return document.getElementById(i); };

  function pinArea(pin) {                       // 'Agra' or 'Mathura' for a PIN code we serve, false for one we do not, null while it is incomplete
    if (!/^\d{6}$/.test(pin)) return null;
    if (/^28[23]/.test(pin)) return 'Agra';
    if (/^281/.test(pin)) return 'Mathura';
    return false;
  }

