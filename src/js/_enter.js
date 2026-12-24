
  // sections come up a little as they enter the screen, once
  gsap.utils.toArray('.ev-head, .ev-list li, .ap-lead, .ap-sub, .cx-head, .cx-card, .wk-head, .wk-stats > div, .gl, .fq-head, .qa, .bk-head, .bk-form, .bk-steps li, .bk-talk').forEach(function (n) {
    gsap.from(n, { y: 50, autoAlpha: 0, duration: 0.9, ease: 'power3.out', scrollTrigger: { trigger: n, start: 'top 88%', once: true } });
  });

