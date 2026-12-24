  /* ---------------- header and, on phones, the dock ---------------- */
  var hdr = el('hdr'), dock = el('dock'), bookSec = el('book'), heroCta = document.querySelector('.hr-cta'), PHONE = window.matchMedia('(max-width:760px)');
  function chrome() {
    var y = window.scrollY, vh = window.innerHeight;
    hdr.classList.toggle('solid', y > 8);
    var past = heroCta ? heroCta.getBoundingClientRect().bottom < 0 : y > vh;      // the first screen's own button has scrolled away
    var end = bookSec.getBoundingClientRect().top <= vh * 0.6;                     // from the booking form down the page has its own Call and WhatsApp buttons
    dock.classList.toggle('show', past && !end);
    hdr.classList.toggle('away', PHONE.matches && past);      // phones: the dock takes over from the header
  }
  window.addEventListener('resize', chrome);
  window.addEventListener('scroll', chrome, { passive: true }); chrome();

