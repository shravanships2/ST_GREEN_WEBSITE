/* Only in the preview inside Claude: a switch between the three ways the 3D design can play, so they can be compared before one is written into settings.js. */
(function () {
  var P = window.__phone3d, root = document.getElementById('design'); if (!P || !root) return;
  var box = document.createElement('div'); box.setAttribute('data-own', ''); box.style.cssText = 'position:absolute;z-index:9;right:16px;' + (window.innerWidth > 760 ? 'bottom:16px' : 'top:12px') + ';display:flex;align-items:center;gap:4px;padding:4px;border-radius:99px;background:rgba(9,30,12,.72);box-shadow:0 0 0 1px rgba(244,240,229,.22);font:500 13px/1 Poppins,sans-serif;color:#F4F0E5';
  box.innerHTML = '<span style="padding:0 6px 0 10px;opacity:.75">Preview only</span>' + [['loop', 'Loop'], ['scroll', 'Scroll'], ['picture', 'Picture']].map(function (m) { return '<button type="button" data-m="' + m[0] + '" style="height:32px;padding:0 13px;border:0;border-radius:99px;font:inherit;cursor:pointer;color:inherit;background:none">' + m[1] + '</button>'; }).join('');
  function mark() { [].forEach.call(box.querySelectorAll('button'), function (b) { var on = b.getAttribute('data-m') === P.mode(); b.style.background = on ? '#F9B233' : 'none'; b.style.color = on ? '#1D1606' : 'inherit'; b.setAttribute('aria-pressed', on); }); }
  box.addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; P.set(b.getAttribute('data-m')); mark(); setTimeout(function () { var y = root.getBoundingClientRect().top + window.scrollY; if (window.__lenis) { __lenis.resize(); __lenis.scrollTo(y, { immediate: true, force: true }); } else window.scrollTo(0, y); }, 60); });
  root.querySelector('.ph3-pin').appendChild(box); mark();
})();
