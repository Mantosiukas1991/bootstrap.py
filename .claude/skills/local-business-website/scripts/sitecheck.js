// Checks every page of a built static site at desktop (1440) and phone (390) width:
// horizontal overflow, elements wider than the screen, JS errors, plus optional interaction
// tests. Saves a full-page screenshot of each page.
//
// Usage: node sitecheck.js /abs/path/to/dist /abs/path/to/screenshot-dir
// Uses the pre-installed Playwright (require('playwright') works from any directory).
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const dir = path.resolve(process.argv[2] || 'dist');
const out = path.resolve(process.argv[3] || 'sitecheck-shots');
fs.mkdirSync(out, { recursive: true });
const pages = fs.readdirSync(dir).filter(f => f.endsWith('.html'));

(async () => {
  const b = await chromium.launch();
  let problems = 0;
  for (const p of pages) {
    for (const [tag, vp] of [['d', { width: 1440, height: 900 }], ['m', { width: 390, height: 844 }]]) {
      const pg = await b.newPage({ viewport: vp, reducedMotion: 'reduce' });
      const errs = [];
      pg.on('pageerror', e => errs.push(e.message));
      pg.on('console', m => { if (m.type() === 'error' && !/fonts\.g/.test(m.text())) errs.push(m.text()); });
      await pg.goto('file://' + path.join(dir, p), { waitUntil: 'load' });
      await pg.waitForTimeout(300);
      const overflow = await pg.evaluate(() => document.documentElement.scrollWidth > innerWidth);
      // Elements poking past the right edge, ignoring carousels and anything clipped by an
      // overflow:hidden ancestor (those can't cause sideways scrolling).
      const wide = await pg.evaluate(() => [...document.querySelectorAll('body *')].filter(e => {
        if (e.getBoundingClientRect().right <= innerWidth + 1) return false;
        for (let a = e.parentElement; a; a = a.parentElement) {
          const o = getComputedStyle(a).overflowX;
          if (o === 'hidden' || o === 'auto' || o === 'scroll' || o === 'clip') return false;
        }
        return true;
      }).slice(0, 3).map(e => e.tagName + '.' + e.className));
      const broken = await pg.evaluate(() => [...document.images].filter(i => i.complete && i.loading !== 'lazy' && !i.naturalWidth).map(i => i.getAttribute('src')));
      await pg.screenshot({ path: `${out}/${p.replace('.html', '')}-${tag}.png`, fullPage: true });
      const bad = overflow || wide.length || errs.length || broken.length;
      if (bad) problems++;
      console.log(p.padEnd(42), tag, overflow ? 'OVERFLOW' : 'ok',
        wide.length ? 'WIDE:' + wide.join(',') : '', broken.length ? 'BROKEN IMG:' + broken.join(',') : '', errs.join(' | '));
      await pg.close();
    }
  }

  // Optional interaction tests: run only when the page has the matching elements.
  const pg = await b.newPage({ viewport: { width: 390, height: 844 }, reducedMotion: 'reduce' });
  await pg.goto('file://' + path.join(dir, 'index.html'));
  if (await pg.$('.navbtn')) {
    await pg.click('.navbtn');
    console.log('mobile menu opens:', await pg.$eval('#nav', n => getComputedStyle(n).display !== 'none'));
    await pg.keyboard.press('Escape');
  }
  if (await pg.$('[data-via-wa]')) {
    console.log('quote form WhatsApp link:', decodeURIComponent(await pg.$eval('[data-via-wa]', a => a.href)).split('\n').slice(0, 2).join(' / '));
  }
  for (const f of pages) {
    await pg.goto('file://' + path.join(dir, f));
    const ba = await pg.$('.ba input');
    if (!ba) continue;
    await ba.evaluate(r => { r.value = 20; r.dispatchEvent(new Event('input')); });
    console.log('before/after slider on', f + ':', await pg.$eval('.ba', e => e.style.getPropertyValue('--pos')));
    break;
  }
  await b.close();
  console.log(problems ? `\n${problems} page views need a look.` : '\nAll pages clean.');
})();
