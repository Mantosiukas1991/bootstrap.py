---
name: local-business-website
description: Build or extend a fast, SEO-structured static website for a local service business (body shop, trades, salon, garage, clinic): service pages, blog posts, WhatsApp-first calls to action, quote form, Google reviews, map, photo preparation, testing and publishing. Use when asked to build a business website, modernise a Wix/Squarespace site, add a service page or blog post, prepare photos for a site, or improve local SEO. Works with the helper agents web-seo-copywriter, web-image-editor and web-qa-tester.
---

# Local business website

The proven setup from the Top Gunz Autopaint site (`topgunz-site/` in this repo). Reuse its
generator and patterns instead of starting from scratch.

## The team

Run the work yourself; hand these off to the project agents in `.claude/agents/` when the task is
big enough to benefit (several pages, a batch of photos, a full QA pass):

| Agent | Use it for |
|---|---|
| `web-seo-copywriter` | Service pages and blog posts: keyword-led headings, FAQs, internal links, honest claims |
| `web-image-editor` | User or web photos: strip metadata, crop, SEO names, alt text, captions, OG images |
| `web-qa-tester` | Build, run `sitecheck.js` and `seo_audit.py`, screenshot desktop and phone, report |

## 1. Start from the generator

Copy `topgunz-site/` as the starting point for a new site and edit `BIZ`, `SERVICE_NAV`,
`SERVICES`, `REVIEWS`, `BLOG_POSTS` and the brand colours in `dist/css/site.css`.

- `build.py` turns `src/*.html` into `dist/`. Each source page starts with a JSON header:
  `<!--meta {"path", "title", "description", "og", "service", "crumbs", "article", "nav"} -->`.
- It writes the head (canonical, Open Graph, JSON-LD: business, breadcrumbs, FAQ from
  `<details>` blocks, `Service` when `service` is set, `BlogPosting` when `article` is set),
  header with Services drop-down, footer, sitemap, robots, redirects, and image sizes.
- Placeholders: `{{QUOTE_FORM:Service}}`, `{{CTA:Title|Text|Service}}`, `{{WA:Service}}`,
  `{{WAICON}}`, `{{QUOTE:Reviewer}}`, `{{REVIEWS}}`, `{{MAP}}`, `{{SOCIAL}}`, `{{CRUMBS}}`,
  `{{NEWSLETTER}}`, `{{RELATED}}` (blog cards from `BLOG_POSTS`).
- Run `python3 build.py` after every change. CSS and JS live directly in `dist/css` and `dist/js`.

## 2. Calls to action

- Lead with the fastest channel for the business (WhatsApp for photo-quoted trades), phone second.
- WhatsApp links are real `wa.me` links with a pre-typed message. Never open them from a script:
  phones then land on api.whatsapp.com. The quote form's "Send on WhatsApp" is an `<a>` whose
  href is kept in sync as the customer types; email (Netlify Forms) is the fallback.
- Floating buttons: WhatsApp (desktop), WhatsApp + Call bar (phones), Directions (Google Maps).

## 3. SEO structure for every service page

- Title ≤ 60 chars: `Service + Town | Brand` or `Service Town | Benefit`. Description 120–160
  chars ending with the phone number.
- One H1 with service + town. H2s worded like searches ("Can a cracked bumper be repaired?").
- Sections: what we fix, repair vs replace (table), how it works (steps), quality/colour
  matching, cost factors (no invented prices), reviews quote, lease/insurance, local area
  (address, nearby areas, hours), 6–8 FAQs, other services, CTA.
- 800–1,700 words. Link to and from related services and blog posts. Add the page to
  `SERVICE_NAV`, `SERVICES` and the homepage services carousel.
- Blog posts: quick answer box, why it matters, DIY steps, mistakes, when to call a pro,
  sidebar CTA, `{{RELATED}}`. Add to the top of `BLOG_POSTS` and to `blog.html`.

## 4. Photos

Use `scripts/clean_image.py` (see the agent `web-image-editor`). Rules: strip all metadata,
SEO file names, descriptive alt text, explicit width/height. Photos not taken by the business
are captioned "Example" and listed in the README for licence checks. Never pass off stock or
web photos as the business's own work.

## 5. Honesty rules

No invented prices, timings, guarantees, certifications, equipment brands or services the
business hasn't confirmed. Check facts (laws, MOT rules, studies) with a web search and cite
them to the user. Keep a "Check with the client before launch" list in the README.

## 6. Test, publish, commit

```bash
python3 build.py
node .claude/skills/local-business-website/scripts/sitecheck.js "$PWD/dist" /tmp/shots
python3 -I .claude/skills/local-business-website/scripts/seo_audit.py dist
```

Look at desktop (1440) and phone (390) screenshots of anything changed; use
`reducedMotion: 'reduce'` and `scrollIntoViewIfNeeded` for section shots. Then publish the
changed `dist/` files to the preview artifact (if one exists), commit and push.
