  /* ---------------- booking form: one component, used in the page and in the popup ----------------
     Four short steps: bill and PIN code, house and roof, day and time, name and WhatsApp number.
     All four lie on top of each other and one shows, so the form is as tall as its tallest step and nothing moves from step to step:
     Back and Next stay under the thumb. What is missing is said on the question's own line, so it takes no room either. */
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

  var TOUCH = window.matchMedia('(pointer: coarse)');
  function BookingForm(host, id, after) {      // after: called each time the form has been drawn
    var s = { step: 1, bill: -1, pin: '', wa: '', house: -1, roof: -1, day: 0, time: 0, name: '' }, days = nextDays(), popup = id === 'fm';
    function $(q) { return host.querySelector(q); }
    function slot() { var d = days[s.day]; return DOW[d.getDay()] + ' ' + d.getDate() + ' ' + MON[d.getMonth()] + ', ' + TIMES[s.time][0].toLowerCase(); }
    function ask(key, label, inner) {           // one question: its line (what is missing shows at the end of it) and what answers it
      return '<div class="fm-f' + (label.indexOf('<label') ? '" role="group" aria-labelledby="' + id + key + 'Q' : ' has-in') + '"><p class="fm-q">' + label + '<em id="' + id + key + 'Msg" aria-live="polite"></em></p>' + inner + '</div>';
    }
    function group(key, label, items, cls) {
      return ask(key, '<span id="' + id + key + 'Q">' + label + '</span>', '<div class="fm-opts ' + cls + '">' + items.map(function (it, i) {
        return '<button type="button" class="fm-opt" data-k="' + key + '" data-v="' + i + '" aria-pressed="' + (s[key] === i) + '">' + it + '</button>'; }).join('') + '</div>');
    }
    function sum() { return '<p class="fm-sum"><span>Visit</span><b>' + slot() + '</b><small>' + TIMES[s.time][1] + '</small></p>'; }
    function steps() {
      var o = [
        group('bill', 'Your monthly electricity bill?', BILLS, 'c2') +
          ask('Pin', '<label for="' + id + 'Pin">Your PIN code?</label>', '<input class="fm-in" id="' + id + 'Pin" inputmode="numeric" pattern="[0-9]*" maxlength="6" autocomplete="postal-code" enterkeyhint="next" placeholder="e.g. 282005" value="' + esc(s.pin) + '">' +
            '<p class="fm-msg" id="' + id + 'PinArea" aria-live="polite"></p>'),
        group('house', 'Whose house is it?', HOUSES, 'c2 two') + group('roof', 'What is the roof made of?', ROOFS_SHOWN, 'c2 two'),
        group('day', 'Which day suits you?', days.map(function (d) { return '<small>' + DOW[d.getDay()] + '</small><b>' + d.getDate() + '</b><small>' + MON[d.getMonth()] + '</small>'; }), 'c5') +
          group('time', 'What time?', TIMES.map(function (t) { return '<b>' + t[0] + '</b><small>' + t[1] + '</small>'; }), 'c3'),
        ask('Name', '<label for="' + id + 'Name">Who should we ask for?</label>', '<input class="fm-in" id="' + id + 'Name" placeholder="Your name" autocomplete="name" autocapitalize="words" enterkeyhint="next" value="' + esc(s.name) + '">') +
          ask('Wa', '<label for="' + id + 'Wa">Your WhatsApp number?</label>', '<div class="fm-tel"><span>+91</span><input class="fm-in" id="' + id + 'Wa" type="tel" inputmode="numeric" maxlength="10" autocomplete="tel-national" enterkeyhint="done" placeholder="10-digit number" value="' + esc(s.wa) + '"></div>') +
          sum() + '<p class="fm-note">Free visit. We never share your number.</p>'
      ];
      if (s.step > STEPS) o.push('<span class="fm-tick">' + I_TICK + '</span><h3>Thank you, ' + esc(s.name.split(' ')[0]) + '.</h3>' +
        '<p class="fm-say">' + (CONFIG.FORM_ENDPOINT ? 'We will confirm your visit on WhatsApp.' : 'Press send in WhatsApp. We will confirm your visit there.') + '</p>' + sum());
      return o;
    }
    function render(dir) {
      var now = s.step, done = now > STEPS, go;
      if (now < STEPS || (now === STEPS && CONFIG.FORM_ENDPOINT)) go = '<button type="button" class="bt bt-solid fm-go" data-next>' + (now < STEPS ? 'Next' : 'Book my visit') + I_NEXT + '</button>';
      else if (!done) go = '<a class="bt bt-solid fm-go" href="#" target="_blank" rel="noopener" data-next>Book my visit' + I_NEXT + '</a>';
      else if (!CONFIG.FORM_ENDPOINT) go = '<a class="bt bt-solid fm-go" href="' + esc(chat()) + '" target="_blank" rel="noopener">Open WhatsApp again</a>';
      else go = popup ? '<button type="button" class="bt bt-solid fm-go" data-close>Close</button>' : '';
      var had = host.contains(document.activeElement);
      host.innerHTML = '<div class="fm" tabindex="-1" style="--dir:' + (dir < 0 ? -1 : 1) + '">' +
        '<div class="fm-top"><div class="fm-bar" aria-hidden="true">' + [1, 2, 3, 4].map(function (k) { return '<i' + (k < now || (k === now && !(dir > 0)) ? ' class="on"' : '') + '></i>'; }).join('') + '</div>' +
          '<span class="fm-count">' + (done ? 'Done' : 'Step ' + now + ' of ' + STEPS) + '</span></div>' +
        '<div class="fm-body">' + steps().map(function (b, i) { return '<div class="fm-step' + (i > 3 ? ' fm-done' : '') + (i + 1 === now ? ' on' : '') + '">' + b + '</div>'; }).join('') + '</div>' +
        '<div class="fm-foot">' + (now > 1 && !done ? '<button type="button" class="bt fm-back" data-back aria-label="Back to step ' + (now - 1) + '">' + I_BACK + 'Back</button>' : '') + go + '</div></div>';
      if (dir > 0 && !done) {                     // the line of the step just reached fills after the step is on screen
        var seg = host.querySelectorAll('.fm-bar i')[now - 1];
        requestAnimationFrame(function () { requestAnimationFrame(function () { seg.classList.add('on'); }); });
      }
      area();
      if (had) $('.fm').focus({ preventScroll: true });      // the keyboard stays where the visitor is working, without opening the on-screen one
      if (after) after();
    }
    function msg(key, text) { var m = $('#' + id + key + 'Msg'); if (m) m.textContent = text || ''; }
    function area(short) {                      // the line under the PIN code: do we serve it
      var m = $('#' + id + 'PinArea'), p = $('#' + id + 'Pin'), a = pinArea(s.pin), no = short || a === false;
      p.classList.toggle('err', !!short || a === false);
      m.className = 'fm-msg' + (no ? ' no' : a ? ' ok' : '');
      m.textContent = a === false ? 'We serve Agra and Mathura only for now.' : a ? 'We serve ' + s.pin + ', ' + a + '.' : short ? 'Enter your 6-digit PIN code.' : 'Agra and Mathura PIN codes';
    }
    function check() {                          // true when the step on screen is complete; otherwise it says what is missing
      var ok = true;
      if (s.step === 1) {
        if (s.bill < 0) { ok = false; msg('bill', 'Choose one'); }
        if (!pinArea(s.pin)) { ok = false; area(true); }
      } else if (s.step === 2) {
        ['house', 'roof'].forEach(function (k) { if (s[k] < 0) { ok = false; msg(k, 'Choose one'); } });
      } else if (s.step === 4) {
        if (s.name.trim().length < 2) { ok = false; $('#' + id + 'Name').classList.add('err'); msg('Name', 'Enter your name'); }
        if (!/^[6-9]\d{9}$/.test(s.wa)) { ok = false; $('.fm-tel').classList.add('err'); msg('Wa', s.wa.length === 10 ? 'Check the number' : 'Enter 10 digits'); }
      }
      if (!ok && !TOUCH.matches) { var bad = $('.fm-step.on .fm-in.err, .fm-step.on .fm-tel.err .fm-in'); if (bad) bad.focus(); }      // on a phone this would open the keyboard over the question
      return ok;
    }
    function back() { if (s.step < 2 || s.step > STEPS) return false; s.step -= 1; render(-1); return true; }      // false where there is no step to go back to
    function ready(t) { if (TOUCH.matches && document.activeElement === t) t.blur(); }      // the number is complete: the phone's keyboard makes room for the button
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
      else if (e.target.closest('[data-back]')) back();
    });
    host.addEventListener('input', function (e) {
      var t = e.target;
      if (t.id === id + 'Pin') { t.value = t.value.replace(/\D/g, '').slice(0, 6); s.pin = t.value; area(); if (pinArea(s.pin)) ready(t); }
      else if (t.id === id + 'Wa') { t.value = t.value.replace(/\D/g, '').slice(0, 10); s.wa = t.value; $('.fm-tel').classList.remove('err'); msg('Wa', ''); if (/^[6-9]\d{9}$/.test(s.wa) && s.name.trim().length > 1) ready(t); }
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
      back: back,
      reset: function () { if (s.step > STEPS) { s.step = 1; render(0); } },
      get: function () { return { step: Math.min(s.step, STEPS), bill: s.bill, pin: s.pin, wa: s.wa, house: s.house, roof: s.roof, day: s.day, time: s.time, name: s.name }; },
      set: function (o) { if (!o) return; ['bill', 'pin', 'wa', 'house', 'roof', 'day', 'time', 'name'].forEach(function (k) { if (o[k] != null) s[k] = o[k]; }); s.step = o.step >= 1 && o.step <= STEPS ? o.step : 1; render(0); }
    };
  }
  var formInline = BookingForm(el('bookInline'), 'fi');
  var formModal = BookingForm(el('bookModal'), 'fm', function () { room(); });

