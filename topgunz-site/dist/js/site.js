/* Top Gunz Autopaint — site behaviour.
   Forms use Netlify Forms: on the live site (topgunzautopaint.com or *.netlify.app) they post for real,
   enquiries arrive in the Netlify dashboard and can be emailed to topgunzautopaint@gmail.com.
   Anywhere else (a preview) they show a demo message and send nothing. */
{
  const LIVE = /(^|\.)topgunzautopaint\.com$|\.netlify\.app$/.test(location.hostname);

  // Mobile navigation
  for (const btn of document.querySelectorAll('[data-navbtn]')) {
    const nav = document.getElementById(btn.getAttribute('aria-controls'));
    const set = open => { btn.setAttribute('aria-expanded', String(open)); nav.classList.toggle('open', open); };
    btn.addEventListener('click', () => set(btn.getAttribute('aria-expanded') !== 'true'));
    nav.addEventListener('click', e => { if (e.target.closest('a')) set(false); });
    document.addEventListener('keydown', e => { if (e.key === 'Escape') set(false); });
  }

  // Forms (quote, callback, newsletter)
  for (const f of document.querySelectorAll('form[data-netlify]')) {
    f.addEventListener('submit', async e => {
      e.preventDefault();
      if (!f.checkValidity()) { f.reportValidity(); return; }
      const isNews = f.getAttribute('name') === 'newsletter';
      const done = text => {
        const p = document.createElement('p');
        p.className = 'form-done'; p.setAttribute('role', 'status'); p.textContent = text;
        f.replaceWith(p);
      };
      const ok = isNews ? 'You are on the list. Thanks for signing up.'
                        : 'Thanks, your request is in. We will get back to you within working hours.';
      if (!LIVE) { done(ok + ' (Preview: nothing was sent.)'); return; }
      const btn = f.querySelector('[type=submit]');
      btn.disabled = true;
      try {
        const res = await fetch('/', { method: 'POST', body: new FormData(f) });
        if (!res.ok) throw new Error(res.status);
        done(ok);
      } catch {
        btn.disabled = false;
        let err = f.querySelector('.form-err');
        if (!err) { err = document.createElement('p'); err.className = 'form-err'; err.setAttribute('role', 'alert'); f.append(err); }
        err.textContent = 'That did not send. Please call or text 07814 763070 instead.';
      }
    });
  }

  // Pre-select the service on quote forms from ?service= links is not possible in all previews,
  // so service pages set data-service on the form instead.
  for (const f of document.querySelectorAll('form[data-service]')) {
    const sel = f.querySelector('select[name=service]');
    if (sel) for (const o of sel.options) if (o.value === f.dataset.service) o.selected = true;
  }

  // Before / after sliders
  for (const ba of document.querySelectorAll('.ba')) {
    const r = ba.querySelector('input[type=range]');
    const set = () => ba.style.setProperty('--pos', r.value + '%');
    r.addEventListener('input', set); set();
  }

  // Horizontal galleries
  for (const wrap of document.querySelectorAll('[data-scroller]')) {
    const track = wrap.querySelector('.track');
    const step = d => track.scrollBy({ left: d * track.clientWidth * 0.8, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    wrap.querySelector('[data-prev]')?.addEventListener('click', () => step(-1));
    wrap.querySelector('[data-next]')?.addEventListener('click', () => step(1));
    track.addEventListener('keydown', e => {
      if (e.key === 'ArrowRight') { e.preventDefault(); step(1); }
      if (e.key === 'ArrowLeft') { e.preventDefault(); step(-1); }
    });
  }

  // Google Map: on the live site, replace the preview picture with the interactive map
  // (only when it scrolls near view, so it doesn't slow the page down).
  const maps = document.querySelectorAll('.mapframe[data-embed]');
  if (LIVE && maps.length) {
    const load = el => {
      const f = document.createElement('iframe');
      f.src = el.dataset.embed;
      f.title = 'Map: Top Gunz Autopaint, Wharf Road, Burton upon Trent';
      f.loading = 'lazy';
      f.referrerPolicy = 'no-referrer-when-downgrade';
      f.allowFullscreen = true;
      el.replaceChildren(f);
    };
    const mapObserver = new IntersectionObserver(entries => {
      for (const en of entries) if (en.isIntersecting) { mapObserver.unobserve(en.target); load(en.target); }
    }, { rootMargin: '400px' });
    maps.forEach(m => mapObserver.observe(m));
  }

  for (const y of document.querySelectorAll('[data-year]')) y.textContent = new Date().getFullYear();
}
