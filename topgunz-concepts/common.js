/* Shared behaviour for all five Top Gunz concepts.
   Forms are demos: in production, point them at a form service (Formspree, Netlify Forms)
   or the newsletter provider (Mailchimp, MailerLite, Brevo). */
{
  // Mobile navigation toggle
  for (const btn of document.querySelectorAll('[data-navbtn]')) {
    const nav = document.getElementById(btn.getAttribute('aria-controls'));
    btn.addEventListener('click', () => {
      const open = btn.getAttribute('aria-expanded') === 'true';
      btn.setAttribute('aria-expanded', String(!open));
      nav.classList.toggle('open', !open);
    });
    nav.addEventListener('click', e => {
      if (e.target.closest('a')) { btn.setAttribute('aria-expanded', 'false'); nav.classList.remove('open'); }
    });
  }

  // Quote + newsletter forms (demo: no backend in a concept)
  for (const f of document.querySelectorAll('form[data-form]')) {
    f.addEventListener('submit', e => {
      e.preventDefault();
      if (!f.checkValidity()) { f.reportValidity(); return; }
      const kind = f.dataset.form;
      const msg = document.createElement('p');
      msg.className = 'form-done';
      msg.setAttribute('role', 'status');
      msg.textContent = kind === 'newsletter'
        ? 'You are on the list. (Concept demo: on the live site this signs up to the newsletter.)'
        : 'Thanks, we will be in touch with your quote. (Concept demo: on the live site this goes to topgunzautopaint@gmail.com.)';
      f.replaceWith(msg);
    });
  }

  // Before / after sliders: <div class="ba" style="--pos:50%"> ... <input type="range"> </div>
  for (const ba of document.querySelectorAll('.ba')) {
    const r = ba.querySelector('input[type=range]');
    const set = () => ba.style.setProperty('--pos', r.value + '%');
    r.addEventListener('input', set); set();
  }

  // Quote builder chips (concept 3)
  for (const g of document.querySelectorAll('[data-chips]')) {
    const out = document.getElementById(g.dataset.chips);
    const sync = () => {
      const picked = [...g.querySelectorAll('input:checked')].map(i => i.value);
      if (out) out.textContent = picked.length ? picked.join(' + ') : 'Pick what needs doing';
    };
    g.addEventListener('change', sync); sync();
  }

  // Gallery scrollers with prev/next buttons
  for (const wrap of document.querySelectorAll('[data-scroller]')) {
    const track = wrap.querySelector('.track');
    const step = d => track.scrollBy({ left: d * track.clientWidth * 0.8, behavior: 'smooth' });
    wrap.querySelector('[data-prev]')?.addEventListener('click', () => step(-1));
    wrap.querySelector('[data-next]')?.addEventListener('click', () => step(1));
    track.addEventListener('keydown', e => {
      if (e.key === 'ArrowRight') { e.preventDefault(); step(1); }
      if (e.key === 'ArrowLeft') { e.preventDefault(); step(-1); }
    });
  }

  for (const y of document.querySelectorAll('[data-year]')) y.textContent = new Date().getFullYear();
}
