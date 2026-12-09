#!/usr/bin/env python3
"""Build the Top Gunz Autopaint static site.

Each page's content lives in src/<name>.html and starts with a JSON header:
    <!--meta {"title": "...", "description": "...", ...} -->
This script wraps it in the shared head, header, footer and call bar, fills in
the {{QUOTE_FORM}}, {{NEWSLETTER}}, {{CTA}}, {{WA}}, {{WAICON}}, {{REVIEW}}, {{RELATED}} and {{MAP}} placeholders, adds
structured data (business, breadcrumbs, FAQ, blog posts) and writes dist/<name>.html,
plus sitemap.xml, robots.txt and _redirects.

Run:  python3 build.py
"""
import html
import json
from functools import lru_cache
import re
from urllib.parse import quote as urlquote
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
SRC, DIST = ROOT / "src", ROOT / "dist"
SITE = "https://www.topgunzautopaint.com"

BIZ = {
    "name": "Top Gunz Autopaint",
    "phone": "07814 763070",
    "tel": "+447814763070",
    # WhatsApp number in international form without + or spaces, for wa.me links
    "whatsapp": "447814763070",
    "email": "topgunzautopaint@gmail.com",
    "street": "Unit 7-8 Yeomans Industrial Estate, Wharf Road",
    "town": "Burton upon Trent",
    "postcode": "DE14 1PZ",
    # Google Maps: the business listing "Top Gunz Autopaint, Wharf Rd" (checked against Google, Dec 2026)
    "maps": "https://www.google.com/maps/search/?api=1&query=Top+Gunz+Autopaint%2C+Wharf+Rd%2C+Burton-on-Trent+DE14+1PZ",
    "directions": "https://www.google.com/maps/dir/?api=1&destination=Top+Gunz+Autopaint%2C+Wharf+Rd%2C+Burton-on-Trent+DE14+1PZ",
    "map_embed": "https://www.google.com/maps?q=Top+Gunz+Autopaint,+Wharf+Rd,+Burton-on-Trent+DE14+1PZ&z=16&output=embed",
    "lat": 52.8144705,
    "lng": -1.626338,
    # Link for the "Leave us a Google review" button. Swap in the direct review link from
    # Google Business Profile (Home → "Ask for reviews" → copy link, looks like https://g.page/r/.../review)
    # so customers land straight on the review box. Until then it opens the Google Maps listing.
    # Google rating shown in the review strip. Copy these from the Google listing now and then;
    # they do not update by themselves. Set google_rating to "" to hide the rating line.
    # (Last checked 8 Dec 2026: 4.6 from 14 reviews.)
    "google_rating": "4.6",
    "google_review_count": 14,
    "google_review": "https://www.google.com/maps/search/?api=1&query=Top+Gunz+Autopaint%2C+Wharf+Rd%2C+Burton-on-Trent+DE14+1PZ",
    "facebook": "https://www.facebook.com/topgunzautopaint",
    "instagram": "https://www.instagram.com/topgunzautopaint/",
}

# Services: shown in the "Services" drop-down in the menu and the footer's Services column
SERVICE_NAV = [
    ("body-repairs", "Body repairs"),
    ("bumper-repairs", "Bumper repairs"),
    ("resprays", "Resprays"),
    ("alloy-wheel-repairs", "Alloy wheels"),
    ("lease-insurance-repairs", "Lease & insurance"),
    ("machine-polishing", "Machine polishing"),
    ("headlight-restoration", "Headlight restoration"),
]
NAV = SERVICE_NAV + [
    ("gallery", "Gallery"),
    ("blog", "Blog"),
    ("contact", "Contact"),
]

PIN_ICON = '<svg class="pinicon" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg>'
WA_ICON = '<svg class="waicon" viewBox="0 0 32 32" aria-hidden="true"><path fill="currentColor" d="M16 3C8.8 3 3 8.7 3 15.8c0 2.5.7 4.9 2 6.9L3 29l6.5-2c1.9 1 4.1 1.6 6.5 1.6 7.2 0 13-5.7 13-12.8S23.2 3 16 3zm0 23.3c-2.1 0-4.1-.6-5.8-1.7l-.4-.3-3.9 1.2 1.2-3.7-.3-.4c-1.2-1.7-1.8-3.6-1.8-5.6C5 9.9 9.9 5.2 16 5.2s11 4.7 11 10.6-4.9 10.5-11 10.5zm6-7.8c-.3-.2-2-1-2.3-1.1-.3-.1-.5-.2-.8.2-.2.3-.9 1.1-1 1.3-.2.2-.4.3-.7.1-.3-.2-1.4-.5-2.7-1.7-1-.9-1.7-2-1.9-2.3-.2-.3 0-.5.1-.7l.5-.6c.2-.2.2-.3.3-.6.1-.2 0-.4 0-.6l-1-2.5c-.3-.7-.5-.6-.8-.6h-.6c-.2 0-.6.1-.9.4-.3.3-1.2 1.2-1.2 2.9s1.2 3.4 1.4 3.6c.2.2 2.4 3.7 5.9 5.2 3 1.2 3.6.9 4.2.9.7-.1 2-.8 2.3-1.6.3-.8.3-1.5.2-1.6-.1-.1-.3-.2-.6-.4z"/></svg>'


FB_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M24 12.07C24 5.4 18.63 0 12 0S0 5.4 0 12.07C0 18.1 4.39 23.1 10.13 24v-8.44H7.08v-3.49h3.04V9.41c0-3.02 1.8-4.7 4.54-4.7 1.31 0 2.68.24 2.68.24v2.97h-1.5c-1.5 0-1.96.93-1.96 1.89v2.26h3.32l-.53 3.5h-2.8V24C19.62 23.1 24 18.1 24 12.07z"/></svg>'
IG_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2.2c3.2 0 3.6 0 4.8.1 3.3.1 4.8 1.7 4.9 4.9.1 1.3.1 1.6.1 4.8s0 3.6-.1 4.8c-.1 3.2-1.7 4.8-4.9 4.9-1.3.1-1.6.1-4.8.1s-3.6 0-4.8-.1c-3.3-.1-4.8-1.7-4.9-4.9C2.2 15.6 2.2 15.2 2.2 12s0-3.6.1-4.8C2.4 3.9 3.9 2.4 7.2 2.3 8.4 2.2 8.8 2.2 12 2.2zM12 0C8.7 0 8.3 0 7.1.1 2.7.3.3 2.7.1 7.1 0 8.3 0 8.7 0 12s0 3.7.1 4.9c.2 4.4 2.6 6.8 7 7 1.2.1 1.6.1 4.9.1s3.7 0 4.9-.1c4.4-.2 6.8-2.6 7-7 .1-1.2.1-1.6.1-4.9s0-3.7-.1-4.9c-.2-4.4-2.6-6.8-7-7C15.7 0 15.3 0 12 0zm0 5.8a6.2 6.2 0 1 0 0 12.4 6.2 6.2 0 0 0 0-12.4zM12 16a4 4 0 1 1 0-8 4 4 0 0 1 0 8zm6.4-11.8a1.4 1.4 0 1 0 0 2.9 1.4 1.4 0 0 0 0-2.9z"/></svg>'


def social_links():
    return (f'<p class="social"><a href="{BIZ["facebook"]}" aria-label="Top Gunz Autopaint on Facebook">{FB_ICON}<span>Facebook</span></a>'
            f'<a href="{BIZ["instagram"]}" aria-label="Top Gunz Autopaint on Instagram">{IG_ICON}<span>Instagram</span></a></p>')


def wa_url(service=""):
    """wa.me link that opens a WhatsApp chat with the shop and a message already typed,
    so the customer only has to attach the photo and press send."""
    s = service.strip().lower()
    if s in ("machine polishing", "headlight restoration"):
        what, photo = f" for {s}", "Here's a photo:"
    else:
        what = f" for {'an' if s[:1] in 'aeiou' else 'a'} {s}" if s and s != "something else" else ""
        photo = "Here's a photo of the damage:"
    msg = f"Hi Top Gunz, I'd like a free quote{what}. {photo}"
    return f"https://wa.me/{BIZ['whatsapp']}?text={urlquote(msg)}"


def wa_btn(service="", label="WhatsApp us a photo", cls="fill"):
    return f'<a class="btn {cls} wa" href="{html.escape(wa_url(service))}">{WA_ICON}{label}</a>'


SERVICES = ["Body repair", "Bumper repair", "Respray", "Alloy wheel repair", "Lease / insurance repair", "Machine polishing", "Headlight restoration", "Something else"]


def url(path):
    """Public URL for a page path ('' is the home page)."""
    return f"{SITE}/{path}" if path else f"{SITE}/"


def href(path):
    """Link used inside the site. Files are flat, so .html links work everywhere,
    and Netlify's pretty URLs turn them into /path on the live site."""
    return f"{path}.html" if path else "index.html"


BUSINESS_SCHEMA = {
    "@context": "https://schema.org",
    "@type": "AutoBodyShop",
    "@id": f"{SITE}/#business",
    "name": BIZ["name"],
    "url": url(""),
    "telephone": BIZ["tel"],
    "email": BIZ["email"],
    "image": f"{SITE}/img/red-door-after.jpg",
    "logo": f"{SITE}/img/logo.jpg",
    "hasMap": BIZ["maps"],
    "geo": {"@type": "GeoCoordinates", "latitude": BIZ["lat"], "longitude": BIZ["lng"]},
    "address": {
        "@type": "PostalAddress",
        "streetAddress": BIZ["street"],
        "addressLocality": BIZ["town"],
        "addressRegion": "Staffordshire",
        "postalCode": BIZ["postcode"],
        "addressCountry": "GB",
    },
    "areaServed": {"@type": "City", "name": "Burton upon Trent"},
    "openingHoursSpecification": [
        {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "08:00", "closes": "17:00"},
        {"@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday", "opens": "08:00", "closes": "12:00"},
    ],
    "sameAs": [BIZ["facebook"], BIZ["instagram"]],
}


def quote_form(service="", heading="Free quote", intro="Fill this in and tap <b>Send on WhatsApp</b>. Your details open in a WhatsApp chat with us, ready to send. Then add photos of the damage in the chat."):
    """Quote form. Main button: opens WhatsApp with the details typed into a message to the
    garage (js/site.js); the customer presses send and attaches photos in the chat.
    Second button: the same form by email through Netlify Forms, with phone and photo upload.
    Without JavaScript it is a normal Netlify form."""
    opts = "".join(f'<option value="{s}">{s}</option>' for s in SERVICES)
    data_service = f' data-service="{html.escape(service)}"' if service else ""
    return f"""<form class="quote" id="quote" name="quote" method="POST" data-netlify="true" netlify-honeypot="bot-field" enctype="multipart/form-data" data-wa="{BIZ['whatsapp']}"{data_service}>
  <input type="hidden" name="form-name" value="quote">
  <p class="hp"><label>Leave this empty <input name="bot-field"></label></p>
  <h2>{heading}</h2>
  <p>{intro}</p>
  <label for="q-name">Name</label><input id="q-name" name="name" autocomplete="name" required>
  <label for="q-svc">What do you need?</label>
  <select id="q-svc" name="service">{opts}</select>
  <label for="q-reg">Registration (optional)</label>
  <input id="q-reg" name="registration" autocomplete="off" placeholder="e.g. AB12 CDE">
  <label for="q-msg">Car and damage (optional)</label>
  <textarea id="q-msg" name="message" placeholder="e.g. 2016 Corsa, scraped rear bumper"></textarea>
  <div class="byemail" data-byemail>
    <p class="byemail-note">Sending by email: add your phone number so we can call you back, and a photo if you have one.</p>
    <label for="q-phone">Phone</label><input id="q-phone" name="phone" type="tel" autocomplete="tel" required>
    <label for="q-photo">Photo of the damage (optional)</label>
    <input id="q-photo" name="photo" type="file" accept="image/*">
  </div>
  <a class="btn fill wa" data-via-wa href="{html.escape(wa_url(service))}" target="_blank" rel="noopener">{WA_ICON}Send on WhatsApp</a>
  <button class="btn line" type="submit" name="via" value="email" data-via-email>Send my quote request</button>
</form>"""


# Blog posts, newest first. Used for the "More from the blog" cards at the foot of
# each post ({{RELATED}}). Add new posts here as well as to blog.html.
BLOG_POSTS = [
    ("car-paint-protection-coating-guide", "Paint care", "Car paint protection: wax, sealant or ceramic coating?",
     "img/water-beading-hydrophobic-coating.webp", "Water beading on a coated car panel",
     "What each type of protection does, how long it lasts, and how to apply it yourself."),
    ("machine-polishing-guide-diy", "Paint care", "Machine polishing: why it matters and how to do it yourself",
     "img/machine-polishing-50-50-bonnet.webp", "Black bonnet half polished, half swirled",
     "What polishing does for your paint, and a step by step DIY guide."),
    ("cloudy-headlights-diy-restoration", "Headlights", "Cloudy headlights: why they matter and how to fix them",
     "img/headlight-restoration-before.webp", "Yellowed, cloudy car headlight",
     "Why clear lenses matter at night and at your MOT, and a budget DIY fix."),
    ("kerbed-alloys-repair-or-replace", "Alloy wheels", "Kerbed alloys: repair or replace?",
     "img/alloy-kerbed.jpg", "Kerbed alloy wheel rim",
     "What can be saved, and when a new wheel is the safer call."),
    ("how-we-colour-match-car-paint", "Resprays", "How we colour match your paint",
     "img/door-masking.jpg", "Car masked for paint",
     "Paint codes, blending and why daylight matters."),
    ("lease-car-return-damage", "Lease returns", "Handing back a lease car? Check these first",
     "img/bumper-before.jpg", "Scuffed bumper corner",
     "The scuffs and chips worth sorting before inspection."),
]


def related_posts(current, n=3):
    cards = "".join(
        f'<a class="post" href="{p}.html"><img src="{img}" alt="{html.escape(alt)}" loading="lazy">'
        f'<div><small>{tag}</small><h3>{html.escape(t)}</h3><p>{html.escape(blurb)}</p></div></a>'
        for p, tag, t, img, alt, blurb in [b for b in BLOG_POSTS if b[0] != current][:n])
    return (f'<section class="band alt related"><div class="wrap">\n  <h2>More from the blog</h2>\n'
            f'  <div class="posts">{cards}</div>\n</div></section>')


NEWSLETTER = """<div class="news">
  <div><h3>Car care tips, once a month</h3><p>Seasonal paint care, a before and after from the workshop and any offers. No spam, unsubscribe any time.</p></div>
  <form name="newsletter" method="POST" data-netlify="true" netlify-honeypot="bot-field">
    <input type="hidden" name="form-name" value="newsletter">
    <p class="hp"><label>Leave this empty <input name="bot-field"></label></p>
    <label class="sr" for="n-email">Email address</label>
    <input id="n-email" type="email" name="email" placeholder="Your email" autocomplete="email" required>
    <button class="btn" type="submit">Sign up</button>
  </form>
</div>"""

def review_quote(name):
    """{{QUOTE:Keith S.}}: one of the real Google reviews in REVIEWS, word for word."""
    text = dict(REVIEWS)[name.strip()]
    return (f'<blockquote class="pquote"><p>{html.escape(text)}</p>'
            f'<cite>{html.escape(name.strip())}, Google review</cite></blockquote>')


def map_block():
    """Google Map of the workshop. The live site swaps the preview picture for the
    interactive map (js/site.js); previews that block other sites keep the picture."""
    e = lambda v: html.escape(v, quote=True)
    return f"""<div class="map">
  <div class="mapframe" data-embed="{e(BIZ['map_embed'])}">
    <a href="{e(BIZ['maps'])}"><img src="img/map.jpg" alt="Google Map showing Top Gunz Autopaint on Wharf Road, Burton upon Trent, near the River Trent" loading="lazy"></a>
  </div>
  <div class="mapbar">
    <div><b>Top Gunz Autopaint</b><span>{BIZ['street']}, {BIZ['town']} {BIZ['postcode']}</span></div>
    <div class="ctas"><a class="btn fill" href="{e(BIZ['directions'])}">Get directions</a><a class="btn line" href="{e(BIZ['maps'])}">Open in Google Maps</a></div>
  </div>
</div>"""


# Google reviews for the carousel, copied word for word from the Google listing (Dec 2026).
# Newest first. Names are shortened to first name + last initial. To add one, copy it exactly
# (don't fix spelling) and keep only reviews that are complete, not cut off by "More".
REVIEWS = [
    ("Felix S.", "Communicative Staff and quick turnaround. Good quality work."),
    ("Stephen", "Went to get a quote for the car. Great staff. Offered advice of what to do 1st. Couldn't ask for more. So once I've dealt with the advice. I will go back to get the work finished"),
    ("John W.", "Outstanding service, expert craftsmanship at a fantastic price. Highly recommended"),
    ("Pat T.", "Had some bodywork done via insurance. Communication was safly lacking until I spoke directly to Nick.  Then I had full explanation of progress. Great final job. Above and beyond. Would definitely return."),
    ("Jamie K.", "Brilliant place they done a repair on my cracked alloy, friendly staff cannot fault them 👍"),
    ("Keith S.", "Took my car for repair and what an excellent job they have made and gave me a very good price for the work i needed doing,nick kept me informed what was going on,i cannot thank them enough,i would highly recommend them to anybody who needs body work doing on there vehicle"),
    ("Dave G.", "Did a marvellous job of painting and replacing decals on some motorbike panels. Fast turn a round, nice people to deal with. Highly recommend A***"),
    ("S", "Excellent work really pleased with new colour of my alloys and at a great price to highly recommend 👍"),
    ("Vladislavs D.", "Great job done. Highly recommended. Other companies asked twice the price I paid for these guys."),
]

GLOGO = '''<svg class="g" viewBox="0 0 48 48" aria-hidden="true"><path fill="#4285F4" d="M45.1 24.5c0-1.6-.1-3.1-.4-4.5H24v8.5h11.8c-.5 2.8-2.1 5.1-4.4 6.7v5.5h7.1c4.2-3.8 6.6-9.5 6.6-16.2z"/><path fill="#34A853" d="M24 46c5.9 0 10.9-2 14.5-5.3l-7.1-5.5c-2 1.3-4.5 2.1-7.4 2.1-5.7 0-10.5-3.8-12.2-9H4.5v5.7C8.1 41.1 15.5 46 24 46z"/><path fill="#FBBC05" d="M11.8 28.3c-.4-1.3-.7-2.7-.7-4.3s.3-3 .7-4.3V14H4.5C3 17 2 20.4 2 24s1 7 2.5 10l7.3-5.7z"/><path fill="#EA4335" d="M24 10.7c3.2 0 6.1 1.1 8.4 3.3l6.3-6.3C34.9 4.2 29.9 2 24 2 15.5 2 8.1 6.9 4.5 14l7.3 5.7c1.7-5.2 6.5-9 12.2-9z"/></svg>'''


def reviews_block():
    """Auto-scrolling carousel of Google reviews. js/site.js moves it slowly and pauses on
    hover, touch or keyboard focus; with reduced motion it stays still and the arrows scroll it.
    Not marked up as Review structured data: Google ignores (and can penalise) reviews a
    business marks up about itself."""
    cards = "".join(
        f'''<figure class="rv"><blockquote>{html.escape(text)}</blockquote>
  <figcaption><span class="av" aria-hidden="true">{html.escape(name[0])}</span><span><b>{html.escape(name)}</b><small>{GLOGO} Google review</small></span></figcaption></figure>'''
        for name, text in REVIEWS)
    return f'''<div class="reviews" data-reviews>
  <div class="rvhead">
    <div><h2>What customers say on Google</h2>{rating_line()}</div>
    <div class="ctas"><a class="btn line" href="{html.escape(BIZ['maps'])}">Read all reviews on Google</a><a class="btn fill" href="{html.escape(BIZ['google_review'])}">Leave a review</a></div>
  </div>
  <div class="rvtrack" tabindex="0" role="region" aria-label="Google reviews, scrolling. Hover or focus to pause.">{cards}</div>
  <div class="arrows"><button type="button" data-rv-prev aria-label="Previous reviews">←</button><button type="button" data-rv-next aria-label="Next reviews">→</button></div>
</div>'''


REVIEW = """<blockquote class="review">“Very happy with the results! Highly recommend. Good to know there’s a collection and delivery service as well.”<cite>Customer review</cite></blockquote>"""


def cta(title="Get your free quote", text="WhatsApp a photo of the damage and we will price it for you.", service=""):
    return f"""<section class="ctaband"><div class="wrap">
  <div><h2>{title}</h2><p>{text}</p></div>
  <div class="ctas">{wa_btn(service, cls="dark")}<a class="btn line" href="tel:{BIZ['tel']}">Call {BIZ['phone']}</a></div>
</div></section>"""


def header(active):
    cur = ' aria-current="page"'
    link = lambda p, label: f'<li><a href="{href(p)}"{cur if p == active else ""}>{html.escape(label)}</a></li>'
    in_svc = " cur" if active in dict(SERVICE_NAV) else ""
    items = (f'<li class="dd"><button class="ddbtn{in_svc}" type="button" aria-expanded="false" aria-controls="svcmenu">Services</button>'
             f'<ul class="ddmenu" id="svcmenu">{"".join(link(p, l) for p, l in SERVICE_NAV)}</ul></li>'
             + "".join(link(p, l) for p, l in NAV[len(SERVICE_NAV):]))
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="wrap bar">
  <a class="logo" href="{href('')}"><img src="img/logo-wordmark.webp" alt="Top Gunz Autopaint home" width="480" height="108"></a>
  <nav class="main" id="nav" aria-label="Main"><ul>{items}</ul></nav>
  <a class="hphone" href="tel:{BIZ['tel']}">{BIZ['phone']}</a>
  {wa_btn(label="WhatsApp a photo")}
  <button class="navbtn" type="button" data-navbtn aria-controls="nav" aria-expanded="false" aria-label="Menu">☰</button>
</div></header>"""


def rating_line():
    """'4.6 ★★★★★ from 14 Google reviews', with the stars filled to the real rating.
    Deliberately not added to structured data: Google does not allow a business to mark up
    its own Google rating, and doing so can get the site's rich results removed."""
    r = BIZ.get("google_rating")
    if not r:
        return ""
    n = BIZ["google_review_count"]
    pct = round(float(r) / 5 * 100)
    return (f'<p class="grating"><a href="{html.escape(BIZ["maps"])}">'
            f'<b>{r}</b><span class="stars" style="--fill:{pct}%" aria-hidden="true"></span>'
            f'<span>from {n} Google review{"s" if n != 1 else ""}</span>'
            f'<span class="sr">Rated {r} out of 5 from {n} Google reviews</span></a></p>')


def footer():
    svc = "".join(f'<li><a href="{href(p)}">{html.escape(l)}</a></li>' for p, l in SERVICE_NAV)
    more = "".join(f'<li><a href="{href(p)}">{html.escape(l)}</a></li>' for p, l in NAV[len(SERVICE_NAV):])
    return f"""<section class="greview" aria-labelledby="greview-h"><div class="wrap">
  <svg class="glogo" viewBox="0 0 48 48" aria-hidden="true"><path fill="#4285F4" d="M45.1 24.5c0-1.6-.1-3.1-.4-4.5H24v8.5h11.8c-.5 2.8-2.1 5.1-4.4 6.7v5.5h7.1c4.2-3.8 6.6-9.5 6.6-16.2z"/><path fill="#34A853" d="M24 46c5.9 0 10.9-2 14.5-5.3l-7.1-5.5c-2 1.3-4.5 2.1-7.4 2.1-5.7 0-10.5-3.8-12.2-9H4.5v5.7C8.1 41.1 15.5 46 24 46z"/><path fill="#FBBC05" d="M11.8 28.3c-.4-1.3-.7-2.7-.7-4.3s.3-3 .7-4.3V14H4.5C3 17 2 20.4 2 24s1 7 2.5 10l7.3-5.7z"/><path fill="#EA4335" d="M24 10.7c3.2 0 6.1 1.1 8.4 3.3l6.3-6.3C34.9 4.2 29.9 2 24 2 15.5 2 8.1 6.9 4.5 14l7.3 5.7c1.7-5.2 6.5-9 12.2-9z"/></svg>
  <div class="gtext"><h2 id="greview-h">Happy with your repair? <span>Leave us a Google review</span></h2>
    {rating_line()}<p class="gnote">It only takes a minute and helps other drivers in Burton find us.</p></div>
  <a class="btn fill" href="{BIZ['google_review']}">Review us on Google</a>
</div></section>
<footer class="site"><div class="wrap">
  <div class="fgrid">
    <div><a class="logo emblem" href="{href('')}"><img src="img/logo-emblem.webp" alt="Top Gunz Autopaint home" width="440" height="407" loading="lazy"></a>
      <p>Body repairs, resprays and alloy wheel repairs in Burton upon Trent. Lease and insurance work undertaken. Collection and delivery available.</p>
      {social_links()}</div>
    <div><h3>Services</h3><ul>{svc}</ul></div>
    <div><h3>More</h3><ul>{more}</ul></div>
    <div><h3>Visit</h3><p>{BIZ['street']}<br>{BIZ['town']} {BIZ['postcode']}</p>
      <p><a href="{html.escape(BIZ['directions'])}">Get directions</a></p>
      <p>Mon–Fri 8am–5pm<br>Sat 8am–12pm</p>
      <p><a href="{html.escape(wa_url())}">WhatsApp {BIZ['phone']}</a><br><a href="tel:{BIZ['tel']}">Call {BIZ['phone']}</a><br><a href="mailto:{BIZ['email']}">{BIZ['email']}</a></p></div>
  </div>
  <div class="fbase"><span>© <span data-year>{date.today().year}</span> Top Gunz Autopaint, Burton upon Trent</span>
    <span><a href="{BIZ['facebook']}">Facebook</a> · <a href="{BIZ['instagram']}">Instagram</a></span></div>
</div></footer>
<div class="callbar">{wa_btn(label="WhatsApp")}<a class="btn line" href="tel:{BIZ['tel']}">Call now</a></div>
<a class="wafloat" href="{html.escape(wa_url())}" aria-label="WhatsApp us a photo of the damage">{WA_ICON}<span>WhatsApp us</span></a>
<a class="mapfloat" href="{html.escape(BIZ['directions'])}" target="_blank" rel="noopener" aria-label="Directions to Top Gunz Autopaint on Google Maps">{PIN_ICON}<span>Directions</span></a>"""


def faq_schema(body):
    qa = re.findall(r"<details[^>]*>\s*<summary>(.*?)</summary>\s*<p>(.*?)</p>", body, re.S)
    if not qa:
        return None
    strip = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s)).strip()
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}}
            for q, a in qa
        ],
    }


def breadcrumb_schema(meta):
    trail = [("Home", "")] + [(c[0], c[1]) for c in meta.get("crumbs", [])]
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": url(p)} for i, (n, p) in enumerate(trail)
        ],
    }


def crumbs_html(meta):
    trail = [("Home", "")] + [(c[0], c[1]) for c in meta.get("crumbs", [])]
    parts = []
    for i, (n, p) in enumerate(trail):
        last = i == len(trail) - 1
        parts.append(f'<span aria-current="page">{html.escape(n)}</span>' if last else f'<a href="{href(p)}">{html.escape(n)}</a>')
    return '<nav class="crumbs" aria-label="Breadcrumb">' + "<span>›</span>".join(parts) + "</nav>"


@lru_cache(maxsize=None)
def image_size(rel):
    """Real pixel size of an image in dist/, so <img> tags reserve their space (no layout jump)."""
    try:
        from PIL import Image
        with Image.open(DIST / rel) as im:
            return im.size
    except Exception:
        return None


def add_image_sizes(page):
    def fix(m):
        tag = m.group(0)
        src = re.search(r'src="(img/[^"]+)"', tag)
        size = src and image_size(src.group(1))
        if not size:
            return tag
        tag = re.sub(r'\s(width|height)="\d+"', "", tag)
        return tag[:-1].rstrip() + f' width="{size[0]}" height="{size[1]}">'
    return re.sub(r"<img\b[^>]*>", fix, page)


def build_page(src_file):
    raw = src_file.read_text(encoding="utf-8")
    m = re.match(r"\s*<!--meta\s*(\{.*?\})\s*-->\s*", raw, re.S)
    if not m:
        raise SystemExit(f"{src_file.name}: missing <!--meta {{...}} --> header")
    meta = json.loads(m.group(1))
    body = raw[m.end():]
    path = meta["path"]

    body = body.replace("{{SOCIAL}}", social_links())
    body = body.replace("{{RELATED}}", related_posts(path))
    body = re.sub(r"\{\{QUOTE:([^}]*)\}\}", lambda mm: review_quote(mm.group(1)), body)
    body = body.replace("{{MAP}}", map_block()).replace("{{WAICON}}", WA_ICON)
    body = re.sub(r"\{\{WA(?::([^}]*))?\}\}", lambda mm: html.escape(wa_url(mm.group(1) or "")), body)
    body = body.replace("{{REVIEWS}}", reviews_block())
    body = body.replace("{{NEWSLETTER}}", NEWSLETTER).replace("{{REVIEW}}", REVIEW)
    body = re.sub(r"\{\{CRUMBS\}\}", lambda _: crumbs_html(meta), body)
    body = re.sub(r"\{\{QUOTE_FORM(?::([^}]*))?\}\}", lambda mm: quote_form(mm.group(1) or ""), body)
    body = re.sub(r"\{\{CTA(?::([^|}]*)\|([^|}]*)(?:\|([^}]*))?)?\}\}",
                  lambda mm: cta(mm.group(1), mm.group(2), mm.group(3) or "") if mm.group(1) else cta(), body)

    schemas = [BUSINESS_SCHEMA]
    if path and not meta.get("noindex"):
        schemas.append(breadcrumb_schema(meta))
    if (faq := faq_schema(body)):
        schemas.append(faq)
    if meta.get("article"):
        a = meta["article"]
        schemas.append({
            "@context": "https://schema.org",
            "@type": "BlogPosting",
            "headline": a["headline"],
            "description": meta["description"],
            "image": f"{SITE}/{meta.get('og', 'img/red-door-after.jpg')}",
            "datePublished": a["date"],
            "dateModified": a.get("modified", a["date"]),
            "author": {"@type": "Organization", "name": BIZ["name"]},
            "publisher": {"@id": f"{SITE}/#business"},
            "mainEntityOfPage": url(path),
        })
    if meta.get("service"):
        schemas.append({
            "@context": "https://schema.org",
            "@type": "Service",
            "name": meta["service"],
            "serviceType": meta["service"],
            "provider": {"@id": f"{SITE}/#business"},
            "areaServed": {"@type": "City", "name": "Burton upon Trent"},
        })

    og = meta.get("og", "img/red-door-after.jpg")
    robots = '<meta name="robots" content="noindex">\n' if meta.get("noindex") else ""
    page = f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(meta['title'])}</title>
<meta name="description" content="{html.escape(meta['description'])}">
{robots}<link rel="canonical" href="{url(path)}">
<meta property="og:type" content="{'article' if meta.get('article') else 'website'}">
<meta property="og:site_name" content="Top Gunz Autopaint">
<meta property="og:title" content="{html.escape(meta.get('og_title', meta['title']))}">
<meta property="og:description" content="{html.escape(meta['description'])}">
<meta property="og:url" content="{url(path)}">
<meta property="og:image" content="{SITE}/{og}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#000000">
<link rel="icon" href="img/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="css/site.css">
<script type="application/ld+json">{json.dumps(schemas if len(schemas) > 1 else schemas[0], ensure_ascii=False)}</script>
</head>
<body>
{header(meta.get('nav', path))}
<main id="main">
{body.strip()}
</main>
{footer()}
<script src="js/site.js"></script>
</body>
</html>
"""
    out = DIST / f"{path or 'index'}.html"
    out.write_text(add_image_sizes(page), encoding="utf-8")
    return meta


def main():
    pages = [build_page(f) for f in sorted(SRC.glob("*.html"))]
    today = date.today().isoformat()
    urls = "".join(
        f"  <url><loc>{url(m['path'])}</loc><lastmod>{m.get('article', {}).get('modified', m.get('article', {}).get('date', today))}</lastmod></url>\n"
        for m in sorted(pages, key=lambda m: m["path"]) if not m.get("noindex")
    )
    (DIST / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', encoding="utf-8")
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    # Old Wix URLs -> new pages (301 keeps any Google ranking they had).
    # The old site's only separate page was /top-gunz-vidz; its other menu items were anchors on the home page.
    (DIST / "_redirects").write_text("/top-gunz-vidz   /gallery   301\n", encoding="utf-8")
    print(f"Built {len(pages)} pages into {DIST}")


if __name__ == "__main__":
    main()
