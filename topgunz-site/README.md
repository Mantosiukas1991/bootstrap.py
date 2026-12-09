# Top Gunz Autopaint website

The new website for Top Gunz Autopaint (Burton upon Trent), built from the "Spray Booth" concept. It is a plain static site: HTML, one stylesheet and one small script. No Wix, no WordPress, nothing to update or patch.

## What's here

```
topgunz-site/
  build.py        builds every page from src/ into dist/
  src/            page content (one file per page)
  dist/           the finished site: this folder is what gets hosted
    css/site.css  all the styling
    js/site.js    menu, forms, before/after sliders, gallery arrows
    img/          the client's photos
    sitemap.xml, robots.txt, _redirects (all generated)
```

### Pages

| Page | File | Aimed at searches like |
|---|---|---|
| Home | `index.html` | body shop Burton upon Trent |
| Body repairs | `body-repairs.html` | dent repair Burton, car body repair |
| Bumper repairs | `bumper-repairs.html` | bumper repair Burton, cracked bumper repair, bumper scuff repair |
| Resprays | `resprays.html` | car respray Burton upon Trent |
| Alloy wheel repairs | `alloy-wheel-repairs.html` | alloy wheel repair Burton |
| Lease & insurance repairs | `lease-insurance-repairs.html` | lease return damage repair |
| Gallery | `gallery.html` | (replaces the old "Top Gunz Vidz" page) |
| Blog | `blog.html` + 3 articles | the questions customers ask |
| Contact | `contact.html` | Top Gunz Autopaint contact |
| 404 | `404.html` | shown for missing pages |

### SEO built in

- A unique title, description and single H1 on every page
- Structured data on every page: the business itself (address, phone, hours, socials), plus breadcrumbs, FAQs, services and blog posts where they apply
- `sitemap.xml` and `robots.txt`
- A 301 redirect from the old `/top-gunz-vidz` page to `/gallery`, so it keeps any Google ranking it has
- Real image sizes and lazy loading, so pages load fast and don't jump around

## Editing

1. Change the page in `src/` (or `dist/css/site.css` for styling).
2. Run `python3 build.py` (Pillow, `pip install pillow`, is used to read image sizes).
3. The updated pages are in `dist/`.

Shared parts live in `build.py`, so they only need changing once:
- phone, email, address and social links: the `BIZ` dictionary
- the menu: `SERVICE_NAV` (the Services drop-down and the footer's Services column) and `NAV`
- the services in the quote form's "What do you need?" list: `SERVICES`
- the quote form, newsletter box, review and green call-to-action band

In a page, these placeholders are filled in by the build: `{{QUOTE_FORM}}` (or `{{QUOTE_FORM:Respray}}` to preselect a service), `{{NEWSLETTER}}`, `{{REVIEWS}}`, `{{CTA}}` (or `{{CTA:Title|Text}}`, or `{{CTA:Title|Text|Respray}}` to name the service in the WhatsApp message), `{{WA}}` / `{{WA:Respray}}` (a WhatsApp link), `{{WAICON}}` (the WhatsApp icon), `{{QUOTE:Keith S.}}` (one of the Google reviews in `REVIEWS`, word for word), `{{MAP}}` (Google Map of the workshop with directions buttons) and `{{CRUMBS}}`.

WhatsApp is the main call to action, because it is the quickest way for customers to send photos. Every WhatsApp button opens a chat with 07814 763070 (`whatsapp` in `BIZ`) with a message already typed, for example "Hi Top Gunz, I'd like a free quote for a respray. Here's a photo of the damage:", so the customer only has to attach the photo. Calling is the second button everywhere. On phones a bar at the bottom of the screen has WhatsApp and Call; on larger screens a round WhatsApp button stays in the bottom-right corner.

The map is pinned to the "Top Gunz Autopaint" Google listing (`map_embed`, `lat`, `lng` in `BIZ`). On the live site it loads the interactive Google Map; in previews that block other sites it shows `img/map.jpg` instead.

### Logo

The client's logo (`brand/logo-original.jpg`) was cut out of its background along its white outline (`brand/logo-cutout.png`). The site uses:
- `img/logo-wordmark.webp`: the "Top Gunz Autopaint" lettering in the header
- `img/logo-emblem.webp`: the full logo with the crossed spray guns, in the footer
- `img/favicon-32.png` and `img/apple-touch-icon.png`: the spray guns, for browser tabs and phone home screens
- `img/logo.jpg`: square logo on black, given to Google in the structured data

If the client has the logo as a vector file (SVG, AI or EPS) or a PNG with a transparent background, swap it in for sharper results.

### Adding a blog post

Copy one of the article files in `src/`, change the `path`, `title`, `description`, `crumbs` and `article.date` in its header, write the post, add a card for it to `src/blog.html` (and the homepage if you like), add it to the top of `BLOG_POSTS` in `build.py` so it appears in the "More from the blog" cards (`{{RELATED}}`) at the foot of every other post, then run the build. The sitemap updates by itself. Where it reads naturally, link to the new post from the text of older ones too.

## Going live

1. **Host on Netlify** (free tier is enough): create a site and drag the `dist/` folder in, or connect this repository with `topgunz-site/dist` as the publish directory. In Site settings, turn on **Pretty URLs** so `/resprays` works without `.html`.
2. **Forms**: the quote form's main button, **Send on WhatsApp**, needs no setup. It opens WhatsApp on the customer's phone (or WhatsApp Web on a computer) with their name, service, registration and damage typed into a message to 07814 763070. The customer presses send and adds photos in the chat. A website cannot send a WhatsApp message by itself; that would need the paid WhatsApp Business API. The second button, **Send by email instead**, and the newsletter use Netlify Forms and work as soon as the site is on Netlify. Under Forms → Form notifications, add an email notification to `topgunzautopaint@gmail.com`. In a preview anywhere else, the forms show a message and send nothing.
3. **Domain**: in the domain registrar (currently pointed at Wix), point `topgunzautopaint.com` at Netlify, then cancel the Wix plan once the new site is live.
4. **Google**: add the site to Google Search Console, submit `https://www.topgunzautopaint.com/sitemap.xml`, and update the website link on the Google Business Profile.
5. **Newsletter**: Netlify collects sign-ups to start with. When the client picks a newsletter tool (MailerLite, Mailchimp or Brevo), swap the newsletter form in `build.py` for that tool's embed form.

## Check with the client before launch

- That each before and after pair in the gallery is the same car (the alloy pair is captioned as two different wheels)
- That they are closed on Sundays (the old site only listed Mon–Fri and Saturday)
- The service and blog wording, so it sounds like them
- That 07814 763070 is on WhatsApp (ideally WhatsApp Business, with a greeting message and opening hours set), and who answers it
- **Alloy wheel example photos** (`img/refurbished-alloy-wheels-spray-booth.webp`, `img/alloy-wheel-refurbishment-spraying.webp`, `img/alloy-wheel-repair-burton.jpg`): supplied without a source, captioned as examples. If the hanging-wheels photo is the client's own work, the caption can say so; otherwise check the licence or replace before launch.
- **Paint protection example photos** (`img/ceramic-coating-application-blue-car.webp`, `img/paint-protection-coating-microfibre-wipe.webp`, `img/paint-protection-coating-burton.jpg`, `img/water-beading-hydrophobic-coating.webp`, `img/water-sheeting-coated-car-bonnet.webp`, `img/applying-paint-protection-coating-masked-headlight.webp`, `img/deep-gloss-after-paint-protection.webp`): supplied without a source (the last four were cut from one collage), captioned as examples. Check the licences or replace before launch. The blog post does not claim the garage applies ceramic coatings; if it does, say so in the post and add it to the services.
- **Lease and insurance example photos** (`img/accident-damage-insurance-repair.webp`, `img/photographing-car-damage-insurance-claim.webp`, `img/insurance-repair-burton.jpg`): these also came from the web and are captioned as examples. The crash photo looks AI-generated or heavily edited and shows worse damage than most jobs. Check the licence or replace both with the client's own photos before launch.
- **Headlight restoration and machine polishing example photos** (`img/*headlight-restoration*`, `img/machine-polishing-*`, `img/microfibre-finish-after-polishing.webp`): these came from the web, are not the client's own work, and are captioned as examples. Check they are licensed for use, or replace them with the client's own before and after photos, before launch
- Photos for the machine polishing and headlight restoration pages (before and after, ideally). Until then those pages use existing workshop photos as backgrounds only
- The machine polishing and headlight restoration copy, including whether they seal headlights after restoring and what protection they offer after polishing
- Spray booth and colour matching details, so the copy can be more specific: the booth make and whether it is heated with a bake cycle, the paint brand they use, and whether the colour matching system includes a spectrophotometer (colour camera). The site currently says only "full professional spray booth" and "colour matching system"
- Any more reviews they are happy to show, and any accreditations or guarantees to add
