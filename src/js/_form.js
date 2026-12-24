  /* ---------------- booking form: one component, used in the page and in the popup ----------------
     Four short steps: bill and PIN code, house and roof, day and time, name and WhatsApp number. */
  var BILLS = ['Under ₹1,500', '₹1,500 to 3,000', '₹3,000 to 6,000', 'Above ₹6,000'];
  var HOUSES = ['Own house, own roof', 'Own house, shared roof', 'Rented house', 'Flat or apartment'];
  var ROOFS = ['RCC', 'Stone slabs on girders (gatter patthar)', 'Tin or asbestos sheet', 'Not sure'];       // what is sent
  var ROOFS_SHOWN = ['RCC', 'Stone slabs (gatter patthar)', 'Tin or asbestos sheet', 'Not sure'];             // what the buttons say
  var TIMES = [['Morning', '10 AM to 1 PM', '10 to 1'], ['Afternoon', '1 PM to 4 PM', '1 to 4'], ['Evening', '4 PM to 7 PM', '4 to 7']];
  var DOW = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
  var MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  var STEPS = 4;
  function nextDays() {                         // the next five working days: Monday to Saturday, never today
    var out = [], d = new Date(); d.setHours(12, 0, 0, 0);
    while (out.length < 5) { d.setDate(d.getDate() + 1); if (d.getDay() !== 0) out.push(new Date(d)); }
    return out;
  }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); }
  var I_NEXT = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>';
  var I_BACK = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5M11 6l-6 6 6 6"/></svg>';
  var I_TICK = '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path pathLength="1" d="M5 12.5l4.5 4.5L19 7.5"/></svg>';

  function BookingForm(host, id) {
    var s = { step: 1, bill: -1, pin: '', wa: '', house: -1, roof: -1, day: 0, time: 0, name: '' }, days = nextDays(), popup = id === 'fm';
    function $(q) { return host.querySelector(q); }
    function slot() { var d = days[s.day]; return DOW[d.getDay()] + ' ' + d.getDate() + ' ' + MON[d.getMonth()] + ', ' + TIMES[s.time][0].toLowerCase(); }
    function group(key, label, items, cls) {
      return '<fieldset class="fm-f"><legend>' + label + '</legend><div class="fm-opts ' + cls + '">' + items.map(function (it, i) {
        return '<button type="button" class="fm-opt" data-k="' + key + '" data-v="' + i + '" aria-pressed="' + (s[key] === i) + '">' + it + '</button>'; }).join('') +
        '</div><p class="fm-msg err" id="' + id + key + 'Msg" aria-live="polite" hidden></p></fieldset>';
    }
    function render(dir) {
      var b = '', h = '';
      if (s.step === 1) {
        b = group('bill', 'Your monthly electricity bill?', BILLS, 'c2') +
          '<div class="fm-f"><label for="' + id + 'Pin">Your PIN code?</label><input class="fm-in" id="' + id + 'Pin" inputmode="numeric" pattern="[0-9]*" maxlength="6" autocomplete="postal-code" enterkeyhint="next" placeholder="e.g. 282005" value="' + esc(s.pin) + '">' +
          '<p class="fm-msg" id="' + id + 'PinMsg" aria-live="polite"></p></div>';
      } else if (s.step === 2) {
        b = group('house', 'Whose house is it?', HOUSES, 'c2 two') + group('roof', 'What is the roof made of?', ROOFS_SHOWN, 'c2 two');
      } else if (s.step === 3) {
        b = group('day', 'Which day suits you?', days.map(function (d) { return '<small>' + DOW[d.getDay()] + '</small><b>' + d.getDate() + '</b><small>' + MON[d.getMonth()] + '</small>'; }), 'c5') +
          group('time', 'What time?', TIMES.map(function (t) { return '<b>' + t[0] + '</b><small>' + t[1] + '</small>'; }), 'c3');
      } else if (s.step === 4) {
        b = '<div class="fm-f"><label for="' + id + 'Name">Who should we ask for?</label><input class="fm-in" id="' + id + 'Name" placeholder="Your name" autocomplete="name" autocapitalize="words" enterkeyhint="next" value="' + esc(s.name) + '">' +
          '<p class="fm-msg err" id="' + id + 'NameMsg" aria-live="polite" hidden></p></div>' +
          '<div class="fm-f"><label for="' + id + 'Wa">Your WhatsApp number?</label><div class="fm-tel"><span>+91</span><input class="fm-in" id="' + id + 'Wa" type="tel" inputmode="numeric" maxlength="10" autocomplete="tel-national" enterkeyhint="done" placeholder="98765 43210" value="' + esc(s.wa) + '"></div>' +
          '<p class="fm-msg err" id="' + id + 'WaMsg" aria-live="polite" hidden></p></div>' +
          '<p class="fm-sum"><span>Visit</span><b>' + slot() + '</b><small>' + TIMES[s.time][1] + '</small></p>';
      }
      if (s.step <= STEPS) {
        h = '<div class="fm-top"><span class="fm-count">Step ' + s.step + ' of ' + STEPS + '</span>' + (s.step > 1 ? '<button type="button" class="fm-back" data-back>' + I_BACK + 'Back</button>' : '') + '</div>' +
          '<div class="fm-bar" aria-hidden="true">' + [1, 2, 3, 4].map(function (k) { return '<i' + (k < s.step || (k === s.step && !(dir > 0)) ? ' class="on"' : '') + '></i>'; }).join('') + '</div>' +
          '<div class="fm-body">' + b + '</div>' +
          (s.step < STEPS || CONFIG.FORM_ENDPOINT ? '<button type="button" class="bt bt-solid fm-go" data-next>' + (s.step < STEPS ? 'Next' : 'Book my visit') + I_NEXT + '</button>' :
            '<a class="bt bt-solid fm-go" href="#" target="_blank" rel="noopener" data-next>Book my visit' + I_NEXT + '</a>') +
          (s.step === STEPS ? '<p class="fm-note">Free visit. We never share your number.</p>' : '');
      } else {
        var first = s.name.split(' ')[0];
        h = '<div class="fm-done"><span class="fm-tick">' + I_TICK + '</span><h3>Thank you, ' + esc(first) + '.</h3>' +
          '<p class="fm-say">' + (CONFIG.FORM_ENDPOINT ? 'We will confirm your visit on WhatsApp.' : 'Press send in WhatsApp. We will confirm your visit there.') + '</p>' +
          '<p class="fm-sum"><span>Visit</span><b>' + slot() + '</b><small>' + TIMES[s.time][1] + '</small></p></div>' +
          (CONFIG.FORM_ENDPOINT ? (popup ? '<button type="button" class="bt bt-solid fm-go" data-close>Close</button>' : '') :
            '<a class="bt bt-solid fm-go" href="' + esc(chat()) + '" target="_blank" rel="noopener">Open WhatsApp again</a>');
      }
      var had = host.contains(document.activeElement);
      host.innerHTML = '<div class="fm' + (s.step > STEPS ? ' is-done' : '') + '" tabindex="-1" style="--dir:' + (dir < 0 ? -1 : 1) + '">' + h + '</div>';
      if (dir > 0 && s.step <= STEPS) {           // the line of the step just reached fills after the step is on screen
        var seg = host.querySelectorAll('.fm-bar i')[s.step - 1];
        requestAnimationFrame(function () { requestAnimationFrame(function () { seg.classList.add('on'); }); });
      }
      if (s.step === 1) pinMsg();
      if (had) $('.fm').focus({ preventScroll: true });      // the keyboard stays where the visitor is working, without opening the on-screen one
    }
    function msg(key, text) { var m = $('#' + id + key + 'Msg'); if (!m) return; m.textContent = text || ''; m.hidden = !text; }
    function pinMsg() {
      var m = $('#' + id + 'PinMsg'), p = $('#' + id + 'Pin'); if (!m) return;
      var a = pinArea(s.pin); p.classList.remove('err');
      if (a === 'Agra' || a === 'Mathura') { m.className = 'fm-msg ok'; m.textContent = 'We serve ' + s.pin + ', ' + a + '.'; }
      else if (a === false) { m.className = 'fm-msg no'; m.textContent = 'Not in our area yet. We serve Agra and Mathura.'; }
      else { m.className = 'fm-msg'; m.textContent = 'Agra and Mathura PIN codes'; }
    }
    function check() {                          // true when the step on screen is complete; otherwise it says what is missing
      var ok = true, a;
      if (s.step === 1) {
        if (s.bill < 0) { ok = false; msg('bill', 'Choose your monthly bill.'); }
        a = pinArea(s.pin);
        if (a !== 'Agra' && a !== 'Mathura') { ok = false; $('#' + id + 'Pin').classList.add('err'); var m = $('#' + id + 'PinMsg'); m.className = 'fm-msg err'; m.textContent = a === false ? 'We serve Agra and Mathura only for now.' : 'Enter your 6-digit PIN code.'; }
      } else if (s.step === 2) {
        ['house', 'roof'].forEach(function (k) { if (s[k] < 0) { ok = false; msg(k, 'Choose one.'); } });
      } else if (s.step === 4) {
        if (s.name.trim().length < 2) { ok = false; $('#' + id + 'Name').classList.add('err'); msg('Name', 'Enter your name.'); }
        if (!/^[6-9]\d{9}$/.test(s.wa)) { ok = false; $('.fm-tel').classList.add('err'); msg('Wa', 'Enter a 10-digit mobile number.'); }
      }
      if (!ok) { var bad = $('.fm-in.err, .fm-tel.err .fm-in'); if (bad) bad.focus(); }
      return ok;
    }
    function next() {                           // true when the step was complete
      if (!check()) return false;
      if (s.step === STEPS) { s.name = s.name.trim(); if (CONFIG.FORM_ENDPOINT) send(); }
      s.step += 1; render(1); return true;
    }
    function chat() {                           // the booking as a WhatsApp message to us
      return 'https://wa.me/' + CONFIG.WHATSAPP + '?text=' + encodeURIComponent([CONFIG.HELLO, '', 'Free site visit: ' + slot() + ' (' + TIMES[s.time][1] + ')', 'Name: ' + s.name.trim(), 'Monthly bill: ' + BILLS[s.bill],
        'PIN code: ' + s.pin + ' (' + pinArea(s.pin) + ')', 'House: ' + HOUSES[s.house], 'Roof: ' + ROOFS[s.roof]].join('\n'));
    }
    function send() {
      var d = days[s.day], pad = function (n) { return (n < 10 ? '0' : '') + n; };
      var lead = { name: s.name, whatsapp: '91' + s.wa, pin: s.pin, area: pinArea(s.pin), bill: BILLS[s.bill], house: HOUSES[s.house] || '', roof: ROOFS[s.roof] || '',
        visit_date: d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()), visit_slot: TIMES[s.time][0] + ' (' + TIMES[s.time][2] + ')',
        source: popup ? 'popup' : 'form', page: location.href, at: new Date().toISOString() };
      try { fetch(CONFIG.FORM_ENDPOINT, { method: 'POST', mode: 'no-cors', keepalive: true, headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(lead) }); } catch (e) {}
    }
    host.addEventListener('click', function (e) {
      var o = e.target.closest('.fm-opt');
      if (o && host.contains(o)) {
        var k = o.getAttribute('data-k'); s[k] = +o.getAttribute('data-v');
        Array.prototype.forEach.call(o.parentNode.children, function (x) { x.setAttribute('aria-pressed', String(x === o)); });
        msg(k, '');
        return;
      }
      var n = e.target.closest('[data-next]');
      if (n && n.tagName === 'A') {             // the last step without an endpoint: this same tap opens WhatsApp with the booking
        if (!check()) { e.preventDefault(); return; }
        n.href = chat(); setTimeout(next, 60); return;
      }
      if (n) next();
      else if (e.target.closest('[data-back]')) { s.step -= 1; render(-1); }
    });
    host.addEventListener('input', function (e) {
      var t = e.target;
      if (t.id === id + 'Pin') { t.value = t.value.replace(/\D/g, '').slice(0, 6); s.pin = t.value; pinMsg(); }
      else if (t.id === id + 'Wa') { t.value = t.value.replace(/\D/g, '').slice(0, 10); s.wa = t.value; $('.fm-tel').classList.remove('err'); msg('Wa', ''); }
      else if (t.id === id + 'Name') { s.name = t.value; t.classList.remove('err'); msg('Name', ''); }
    });
    host.addEventListener('keydown', function (e) {
      if (e.key !== 'Enter' || !e.target.classList.contains('fm-in')) return;
      e.preventDefault();
      if (e.target.id === id + 'Name') $('#' + id + 'Wa').focus(); else $('[data-next]').click();
    });
    render(0);
    return {
      prefill: function (o) { if (o.step === 1 || s.step > STEPS) s.step = 1; if (o.bill != null) s.bill = o.bill; if (o.pin) s.pin = o.pin; render(0); },
      reset: function () { if (s.step > STEPS) { s.step = 1; render(0); } },
      get: function () { return { step: Math.min(s.step, STEPS), bill: s.bill, pin: s.pin, wa: s.wa, house: s.house, roof: s.roof, day: s.day, time: s.time, name: s.name }; },
      set: function (o) { if (!o) return; ['bill', 'pin', 'wa', 'house', 'roof', 'day', 'time', 'name'].forEach(function (k) { if (o[k] != null) s[k] = o[k]; }); s.step = o.step >= 1 && o.step <= STEPS ? o.step : 1; render(0); }
    };
  }
  var formInline = BookingForm(el('bookInline'), 'fi');
  var formModal = BookingForm(el('bookModal'), 'fm');

