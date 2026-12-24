{
  const nav = document.getElementById('nav');
  const menu = document.getElementById('menu');
  const links = document.getElementById('links');
  const toast = document.getElementById('toast');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  const onScroll = () => nav.classList.toggle('solid', scrollY > 30);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  const close = () => { links.classList.remove('open'); menu.setAttribute('aria-expanded', 'false'); };
  menu.addEventListener('click', () => { const o = links.classList.toggle('open'); menu.setAttribute('aria-expanded', String(o)); });
  links.addEventListener('click', e => { if (e.target.closest('a')) close(); });
  addEventListener('keydown', e => { if (e.key === 'Escape') close(); });

  // logo links: smooth scroll to top and replay the hero logo build
  const hero = document.querySelector('.logo-hero');
  const replay = () => { if (!hero || reduce) return; hero.querySelectorAll('.lg-body,.lg-bar,.lg-line').forEach(el => { el.style.animation = 'none'; void el.getBoundingClientRect(); el.style.animation = ''; }); type(); };
  document.querySelectorAll('a[href="#top"]').forEach(a => a.addEventListener('click', e => { e.preventDefault(); close(); scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' }); history.replaceState(null, '', location.pathname); setTimeout(replay, 350); }));

  // typed tagline
  const tEl = document.getElementById('type');
  let tTimer;
  function type() {
    const s = tEl.dataset.text; clearTimeout(tTimer);
    if (reduce) { tEl.textContent = s; return; }
    tEl.textContent = ''; let i = 0;
    const step = () => { tEl.textContent = s.slice(0, ++i); if (i < s.length) tTimer = setTimeout(step, 55); };
    tTimer = setTimeout(step, 2700);
  }
  type();

  // count-up numbers
  const fmt = n => n.toLocaleString('en-US');
  const count = el => { const end = +el.dataset.count; if (reduce) { el.textContent = fmt(end); return; } const t0 = performance.now(), d = 1100; const f = t => { const k = Math.min((t - t0) / d, 1), e = 1 - (1 - k) ** 3; el.textContent = fmt(Math.round(end * e / 1000) * 1000); if (k < 1) requestAnimationFrame(f); }; requestAnimationFrame(f); };

  // reveals, staggered within each parent
  const items = [...document.querySelectorAll('[data-reveal]')];
  const groups = new Map();
  items.forEach(el => { const p = el.parentElement; const n = groups.get(p) || 0; if (!el.style.getPropertyValue('--dl')) el.style.setProperty('--dl', (n * 0.08).toFixed(2) + 's'); groups.set(p, n + 1); });
  // clipped headings have no visible area, so watch their parent instead
  const watch = new Map();
  items.forEach(el => { const t = el.matches('h1,h2') ? el.parentElement : el; (watch.get(t) || watch.set(t, []).get(t)).push(el); });
  const revealer = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    revealer.unobserve(e.target);
    for (const el of watch.get(e.target)) { el.classList.add('in'); el.querySelectorAll('[data-count]').forEach(count); }
  }), { threshold: 0, rootMargin: '0px 0px -60px 0px' });
  watch.forEach((_, t) => revealer.observe(t));

  // active nav link
  const secs = [...document.querySelectorAll('main section[id]')];
  const spy = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) links.querySelectorAll('a').forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + e.target.id)); }), { rootMargin: '-45% 0px -50% 0px' });
  secs.forEach(s => spy.observe(s));

  // copy email
  const say = m => { toast.textContent = m; toast.classList.add('show'); clearTimeout(say.t); say.t = setTimeout(() => toast.classList.remove('show'), 2200); };
  document.querySelectorAll('.copy').forEach(b => b.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(b.dataset.copy); say('Email copied'); }
    catch { say(b.dataset.copy); }
  }));
}

// parallax on photos
(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const els = [...document.querySelectorAll('[data-parallax]')];
  let tick = false;
  const run = () => { tick = false; const vh = innerHeight; for (const el of els) { const r = el.parentElement.getBoundingClientRect(); if (r.bottom < 0 || r.top > vh) continue; const k = parseFloat(el.dataset.parallax); el.style.transform = `translate3d(0,${((r.top + r.height / 2 - vh / 2) * -k).toFixed(1)}px,0) translateY(-5%)`; } };
  addEventListener('scroll', () => { if (!tick) { tick = true; requestAnimationFrame(run); } }, { passive: true });
  addEventListener('resize', run); run();
})();

// coming soon: countdown, then switch to "out now"
(() => {
  const sec = document.getElementById('soon'), cd = document.getElementById('cd');
  if (!sec) return;
  new IntersectionObserver((es, o) => es.forEach(e => { if (e.isIntersecting) { sec.classList.add('on'); o.disconnect(); } }), { threshold: .2 }).observe(sec);
  if (!cd) return; // no countdown when the section shows an episode that is already out
  const end = Date.parse(cd.dataset.target), pad = n => String(n).padStart(2, '0');
  const u = k => cd.querySelector(`[data-u="${k}"]`);
  const tick = () => {
    const ms = end - Date.now();
    if (ms <= 0) {
      sec.classList.add('done');
      sec.querySelector('.sw1').textContent = 'Out';
      sec.querySelector('.sw2 span').textContent = 'Now';
      document.getElementById('soon-tag').textContent = document.getElementById('soon-tag').textContent.replace('New episode', 'Now on YouTube');
      const b = document.querySelector('#soon-cta .btn-y'); b.textContent = 'Watch it on YouTube'; b.href = b.href.replace('?sub_confirmation=1', '/videos');
      document.querySelector('#soon-cta .btn-o')?.remove();
      document.querySelector('.pill b') && (document.querySelector('.pill b').textContent = 'Out now');
      return;
    }
    const s = Math.floor(ms / 1000);
    u('d').textContent = pad(Math.floor(s / 86400)); u('h').textContent = pad(Math.floor(s / 3600) % 24);
    u('m').textContent = pad(Math.floor(s / 60) % 60); u('s').textContent = pad(s % 60);
    setTimeout(tick, 1000 - (Date.now() % 1000));
  };
  tick();
})();
