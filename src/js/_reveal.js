
  // sections come up a little as they enter the screen, once
  gsap.utils.toArray('.ev-head, .ev-list li, .ap-lead, .ph3-copy > .eb, .ph3-copy > .h2n, .cx-head, .cx-card, .sv-book, .wk-head, .wk-stats > div, .gl, .fq-head, .qa, .bk-head, .bk-form, .bk-steps li, .bk-talk, .wy .h2n, .wy-list li, .kv-copy > *, .kv-list li, .vs-copy, .vs-pick, .ws-fig, .ws-copy > *, .gu-head, .gu-list li, .gu-note').forEach(function (n) {
    gsap.from(n, { y: 50, autoAlpha: 0, duration: 0.9, ease: 'power3.out', scrollTrigger: { trigger: n, start: 'top 88%', once: true } });
  });

  // with every plant: the sun moves along the five years
  var evLine = el('evLine');
  if (evLine && !REDUCE) gsap.fromTo(evLine, { '--y': 0 }, { '--y': 1, ease: 'none', scrollTrigger: { trigger: evLine, start: 'top 86%', end: 'top 40%', scrub: 0.5 } });
