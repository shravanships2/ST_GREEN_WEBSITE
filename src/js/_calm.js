
  // pages without a story: what is below the first screen comes up a little as it arrives, once
  if (!REDUCE && 'IntersectionObserver' in window) {
    var up = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-up'); up.unobserve(e.target); } }); }, { rootMargin: '0px 0px -10% 0px' });
    all('[data-up], .vs-copy, .vs-pick').forEach(function (n) { if (n.getBoundingClientRect().top > window.innerHeight * 0.9) { n.classList.add('to-up'); up.observe(n); } });
  }
