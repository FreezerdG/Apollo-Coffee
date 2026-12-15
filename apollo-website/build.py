"""
Apollo Coffee — site builder
============================
Edit the café details in the SETTINGS section below, then run:

    python build.py

It writes everything straight into the HTML pages (header, footer, menu,
opening hours, contact details, FAQ, SEO tags and structured data), and
regenerates sitemap.xml, robots.txt, llms.txt and the social preview image.

Search engines and AI tools read the HTML directly, so nothing important
depends on JavaScript. Only the text between <!-- build:NAME --> and
<!-- /build:NAME --> markers is replaced; edit everything else in the HTML.
"""

import json
import re
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import quote_plus

ROOT = Path(__file__).parent

# ======================= SETTINGS (edit me) =======================

SITE = {
    "url": "https://freezerdg.github.io/Apollo-Coffee/",  # your real domain, no trailing slash
    "name": "Apollo",
    "full_name": "Apollo Coffee",
    "tagline": "Small-batch coffee, made fresh in Penang.",
    "description": "Apollo Coffee is a neighbourhood café in George Town, Penang, "
                   "serving hand-pulled espresso, real hot chocolate and fresh-baked pastries since 2021.",
    "street": "12 Lebuh Armenian",   # sample address
    "locality": "George Town",
    "region": "Penang",
    "postcode": "10200",
    "country": "MY",
    "country_name": "Malaysia",
    "phone": "+60 4-123 4567",       # sample number
    "whatsapp": "60412345678",       # digits only
    "email": "hello@apollocoffee.my",  # sample email
    "price_range": "RM 7–14",
    "founded": "2021",
    "timezone": "Asia/Kuala_Lumpur",
    # Use your real profile links. These also tell Google and AI tools which
    # accounts belong to the café (schema "sameAs").
    "social": {
        "Instagram": "https://www.instagram.com/apollocoffee.pg",
        "Facebook": "https://www.facebook.com/apollocoffee.pg",
        "TikTok": "https://www.tiktok.com/@apollocoffee.pg",
    },
    "google_business": "",  # paste your Google Business Profile link here
}

# 24h clock. None = closed.
HOURS = {
    "Monday": ("08:00", "20:00"),
    "Tuesday": ("08:00", "20:00"),
    "Wednesday": ("08:00", "20:00"),
    "Thursday": ("08:00", "20:00"),
    "Friday": ("08:00", "22:00"),
    "Saturday": ("09:00", "22:00"),
    "Sunday": ("09:00", "22:00"),
}

CURRENCY_LABEL, CURRENCY_CODE = "RM", "MYR"

MENU_SECTIONS = {"coffee": "Coffee", "non-coffee": "Non-coffee", "food": "Bakes & bites"}

MENU = [
    # name, category, price, description, card colour, featured on home, tag
    ("Latte", "coffee", 11, "Smooth double espresso with silky steamed milk and a light layer of foam.", "#c89b6d", True, "Best seller"),
    ("Americano", "coffee", 9, "Double espresso lengthened with hot water. Bold, clean and bright.", "#3b2418", True, ""),
    ("Mocha", "coffee", 13, "Espresso, melted dark chocolate and steamed milk, dusted with cocoa.", "#6b3a24", True, ""),
    ("Cappuccino", "coffee", 11, "Equal parts espresso, steamed milk and thick, velvety foam.", "#a87b54", False, ""),
    ("Flat White", "coffee", 12, "Ristretto shots with a thin layer of micro-foamed milk.", "#b88a5f", False, ""),
    ("Gula Melaka Latte", "coffee", 14, "Our latte sweetened with Malaysian palm sugar. A local favourite.", "#8a5530", False, "House special"),
    ("Hot Chocolate", "non-coffee", 12, "Rich hot chocolate made with real cocoa. No coffee, all comfort.", "#4a2a1c", True, ""),
    ("Matcha Latte", "non-coffee", 13, "Stone-ground Japanese matcha whisked with steamed milk.", "#7a9a4a", False, ""),
    ("Teh Tarik", "non-coffee", 7, "Pulled milk tea, frothy and sweet, the Malaysian way.", "#c08a52", False, ""),
    ("Butter Croissant", "food", 8, "Flaky, golden and baked fresh every morning.", "#d9a55b", False, ""),
    ("Banana Bread", "food", 9, "Moist, house-made and lightly toasted with salted butter.", "#9c6b3f", False, ""),
    ("Kaya Toast Set", "food", 10, "Charcoal toast with kaya and butter, plus two soft-boiled eggs.", "#c7913f", False, "Breakfast"),
]

FAQ = [
    ("What are Apollo Coffee's opening hours?", None),  # answer is built from HOURS
    ("Where is Apollo Coffee?", None),                  # answer is built from the address
    ("Do you have Wi-Fi and power plugs?", "Yes. Free Wi-Fi for all customers and plugs at most tables. Laptops are welcome all day on weekdays."),
    ("Do you offer dairy-free milk?", "Yes, oat milk is available for any drink for an extra RM 2."),
    ("How much does a coffee cost?", None),             # answer is built from MENU
    ("Can I book the café for an event?", "We host small private events of up to 30 guests after hours. Send us a message with your date and we'll share options."),
    ("Are pets allowed?", "Well-behaved dogs are welcome in our outdoor seating area. We'll even bring a bowl of water."),
    ("Do you deliver?", "You can find us on GrabFood and Foodpanda, or order ahead on WhatsApp for pick-up."),
]

PAGES = {
    "index.html": {
        "nav": "Home",
        "title": "Apollo Coffee | Specialty café in George Town, Penang",
        "description": "Apollo Coffee is a neighbourhood café in George Town, Penang. Hand-pulled espresso, Gula Melaka lattes, real hot chocolate and fresh pastries. Open 7 days.",
    },
    "menu.html": {
        "nav": "Menu",
        "title": "Menu & Prices | Apollo Coffee, Penang",
        "description": "Apollo Coffee menu with prices: lattes from RM 11, americano RM 9, Gula Melaka latte, matcha, teh tarik, croissants and kaya toast in George Town, Penang.",
    },
    "about.html": {
        "nav": "About",
        "title": "About Us | Apollo Coffee, George Town Penang",
        "description": "How Apollo Coffee grew from a weekend market cart in 2019 to a George Town shophouse café in 2021. Meet the team and the values behind every cup.",
    },
    "contact.html": {
        "nav": "Visit & Contact",
        "title": "Opening Hours, Location & Contact | Apollo Coffee Penang",
        "description": "Apollo Coffee opening hours, address on Lebuh Armenian in George Town, Penang, map, phone and WhatsApp. Answers to common questions.",
    },
}

# ======================= helpers =======================

DAY_ORDER = list(HOURS)
DAY_INDEX = {"Sunday": 0, "Monday": 1, "Tuesday": 2, "Wednesday": 3, "Thursday": 4, "Friday": 5, "Saturday": 6}


def fmt_time(t):
    h, m = map(int, t.split(":"))
    ap = "pm" if h >= 12 else "am"
    h = h % 12 or 12
    return f"{h}:{m:02d}{ap}" if m else f"{h}{ap}"


def hours_text(day):
    h = HOURS[day]
    return f"{fmt_time(h[0])} – {fmt_time(h[1])}" if h else "Closed"


def hour_groups():
    groups = []
    for d in DAY_ORDER:
        if groups and groups[-1]["hours"] == HOURS[d]:
            groups[-1]["days"].append(d)
        else:
            groups.append({"days": [d], "hours": HOURS[d]})
    return groups


def hours_summary():
    out = []
    for g in hour_groups():
        d = g["days"]
        label = d[0][:3] if len(d) == 1 else f"{d[0][:3]} – {d[-1][:3]}"
        out.append(f"{label}: {hours_text(d[0])}")
    return out


def hours_sentence():
    parts = []
    for g in hour_groups():
        d = g["days"]
        label = d[0] if len(d) == 1 else f"{d[0]} to {d[-1]}"
        parts.append(f"{label} {hours_text(d[0]).replace(' – ', ' to ')}")
    return "Apollo Coffee is open " + ", ".join(parts[:-1]) + (" and " if len(parts) > 1 else "") + parts[-1] + "."


def address_line():
    s = SITE
    return f"{s['street']}, {s['locality']}, {s['postcode']} {s['region']}, {s['country_name']}"


def tel():
    return "tel:" + re.sub(r"[^+\d]", "", SITE["phone"])


def maps_query():
    return quote_plus(f"{SITE['full_name']}, {address_line()}")


def price(p):
    return f"{CURRENCY_LABEL} {p:.2f}"


def faq_items():
    coffees = [m for m in MENU if m[1] == "coffee"]
    lo, hi = min(m[2] for m in coffees), max(m[2] for m in coffees)
    auto = {
        "What are Apollo Coffee's opening hours?": hours_sentence(),
        "Where is Apollo Coffee?": f"We're at {address_line()}, in the heart of George Town and a five-minute walk from the Armenian Street murals.",
        "How much does a coffee cost?": f"Coffees cost {CURRENCY_LABEL} {lo} to {CURRENCY_LABEL} {hi}. An americano is {CURRENCY_LABEL} {next(m[2] for m in MENU if m[0] == 'Americano')} and a latte is {CURRENCY_LABEL} {next(m[2] for m in MENU if m[0] == 'Latte')}. Oat milk or an extra shot is {CURRENCY_LABEL} 2.",
    }
    return [(q, a or auto[q]) for q, a in FAQ]


# ======================= HTML blocks =======================

CUP = ('<svg viewBox="0 0 40 40" aria-hidden="true"><path d="M7 13h22l-3 19a4 4 0 0 1-4 3H14a4 4 0 0 1-4-3z" fill="#f3dfc4"/>'
       '<path d="M28 17c8 0 8 12 0 12" stroke="#f3dfc4" stroke-width="3" fill="none"/>'
       '<path d="M14 9c-2-3 2-4 0-7M20 9c-2-3 2-4 0-7" stroke="#e0702f" stroke-width="2.4" fill="none" stroke-linecap="round"/></svg>')
BURGER = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 6h16M4 12h16M4 18h16"/></svg>'
SOCIAL_ICONS = {
    "Instagram": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor"/></svg>',
    "Facebook": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M14 8h3V4h-3a4 4 0 0 0-4 4v2H7v4h3v8h4v-8h3l1-4h-4V8z"/></svg>',
    "TikTok": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M16 3c.4 2.4 2 4 4.5 4.2v3.3c-1.7 0-3.2-.5-4.5-1.4V16a6 6 0 1 1-6-6v3.4a2.6 2.6 0 1 0 2.6 2.6V3z"/></svg>',
}


def header_html(page):
    links = "\n".join(
        f'        <li><a href="{href}"{" aria-current=\"page\"" if href == page else ""}>{escape(p["nav"])}</a></li>'
        for href, p in PAGES.items())
    return f"""<header class="site-header">
    <div class="wrap">
      <a class="logo" href="index.html" aria-label="{escape(SITE['full_name'])} home">{CUP}{escape(SITE['name'])}</a>
      <button class="nav-toggle" aria-label="Open menu" aria-expanded="false" aria-controls="nav-links">{BURGER}</button>
      <nav aria-label="Main">
      <ul class="nav-links" id="nav-links">
{links}
        <li><a class="btn" href="https://wa.me/{SITE['whatsapp']}" target="_blank" rel="noopener">Order on WhatsApp</a></li>
      </ul>
      </nav>
    </div>
  </header>"""


def footer_html():
    pages = "".join(f'<li><a href="{h}">{escape(p["nav"])}</a></li>' for h, p in PAGES.items())
    hours = "".join(f"<li>{escape(l)}</li>" for l in hours_summary())
    socials = "".join(
        f'<a href="{u}" target="_blank" rel="noopener me" aria-label="{n}">{SOCIAL_ICONS.get(n, "")}</a>'
        for n, u in SITE["social"].items())
    return f"""<footer class="site-footer">
    <div class="wrap">
      <div class="footer-grid">
        <div>
          <a class="logo" href="index.html">{CUP}{escape(SITE['name'])}</a>
          <p style="margin-top:14px">{escape(SITE['tagline'])}</p>
          <div class="socials">{socials}</div>
        </div>
        <div>
          <h2 class="footer-h">Explore</h2>
          <ul>{pages}</ul>
        </div>
        <div>
          <h2 class="footer-h">Opening hours</h2>
          <ul>{hours}</ul>
        </div>
        <div>
          <h2 class="footer-h">Contact</h2>
          <address>
            <ul>
              <li>{escape(address_line())}</li>
              <li><a href="{tel()}">{escape(SITE['phone'])}</a></li>
              <li><a href="mailto:{SITE['email']}">{escape(SITE['email'])}</a></li>
            </ul>
          </address>
        </div>
      </div>
      <div class="footer-bottom">
        <span>© {date.today().year} {escape(SITE['full_name'])}. All rights reserved.</span>
        <span>Made with love and a lot of espresso.</span>
      </div>
    </div>
  </footer>"""


def is_light(hex_):
    n = int(hex_[1:], 16)
    r, g, b = n >> 16, (n >> 8) & 255, n & 255
    return (r * 299 + g * 587 + b * 114) / 1000 > 150


def item_icon(fill, food):
    if food:
        return (f'<svg viewBox="0 0 70 70" aria-hidden="true"><ellipse cx="35" cy="50" rx="28" ry="7" fill="{fill}" opacity=".35"/>'
                f'<path d="M10 44c4-18 46-18 50 0z" fill="{fill}"/></svg>')
    return (f'<svg viewBox="0 0 70 70" aria-hidden="true"><path d="M12 22h40l-5 36a6 6 0 0 1-6 5H23a6 6 0 0 1-6-5z" fill="{fill}"/>'
            f'<path d="M51 30c12 0 12 18 0 18" stroke="{fill}" stroke-width="5" fill="none"/>'
            f'<path d="M26 16c-2-3 2-5 0-9M36 16c-2-3 2-5 0-9" stroke="{fill}" stroke-width="3" fill="none" stroke-linecap="round" opacity=".7"/></svg>')


def item_card(m, heading="h3"):
    name, cat, p, desc, color, _, tag = m
    fill = "#3b2418" if is_light(color) else "#fff8ef"
    tag_html = f'<span class="tag">{escape(tag)}</span>' if tag else ""
    return f"""<article class="card drink reveal" data-category="{cat}">
            <div class="drink-art" style="background:{color}">{item_icon(fill, cat == "food")}</div>
            <{heading}>{escape(name)}</{heading}>
            <p>{escape(desc)}</p>
            <div class="drink-foot"><span class="price">{price(p)}</span>{tag_html}</div>
          </article>"""


def full_menu_html():
    out = []
    for key, label in MENU_SECTIONS.items():
        cards = "\n          ".join(item_card(m) for m in MENU if m[1] == key)
        out.append(f"""<div class="menu-section" data-category="{key}">
        <h2 class="menu-section-title">{escape(label)}</h2>
        <div class="grid">
          {cards}
        </div>
        </div>""")
    return "\n        ".join(out)


def hours_html():
    rows = "\n            ".join(
        f'<div class="hours-row" data-day="{DAY_INDEX[d]}" data-open="{(HOURS[d] or ("", ""))[0]}" data-close="{(HOURS[d] or ("", ""))[1]}">'
        f"<span>{d}</span><span>{hours_text(d)}</span></div>" for d in DAY_ORDER)
    return f"""<div data-hours data-tz="{SITE['timezone']}">
            {rows}
            </div>"""


def faq_html():
    items = []
    for i, (q, a) in enumerate(faq_items()):
        items.append(f"""<details{" open" if i == 0 else ""}>
            <summary><h3 class="faq-q">{escape(q)}</h3></summary>
            <p>{escape(a)}</p>
          </details>""")
    return "\n          ".join(items)


def featured_html():
    return "\n          ".join(item_card(m) for m in MENU if m[5])


# ======================= Structured data =======================

def business_schema(full=True):
    url = SITE["url"]
    ref = {"@type": "CafeOrCoffeeShop", "@id": f"{url}/#cafe"}
    if not full:
        return ref
    specs = []
    for g in hour_groups():
        if g["hours"]:
            specs.append({"@type": "OpeningHoursSpecification", "dayOfWeek": g["days"],
                          "opens": g["hours"][0], "closes": g["hours"][1]})
    same_as = list(SITE["social"].values()) + ([SITE["google_business"]] if SITE["google_business"] else [])
    return {
        **ref,
        "name": SITE["full_name"],
        "alternateName": SITE["name"],
        "description": SITE["description"],
        "url": f"{url}/",
        "image": f"{url}/images/og-image.png",
        "logo": f"{url}/images/og-image.png",
        "telephone": SITE["phone"],
        "email": SITE["email"],
        "priceRange": SITE["price_range"],
        "currenciesAccepted": CURRENCY_CODE,
        "servesCuisine": ["Coffee", "Malaysian", "Bakery"],
        "foundingDate": SITE["founded"],
        "address": {"@type": "PostalAddress", "streetAddress": SITE["street"], "addressLocality": SITE["locality"],
                    "addressRegion": SITE["region"], "postalCode": SITE["postcode"], "addressCountry": SITE["country"]},
        "hasMap": f"https://www.google.com/maps/search/?api=1&query={maps_query()}",
        "openingHoursSpecification": specs,
        "hasMenu": f"{url}/menu.html",
        "acceptsReservations": False,
        "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": n, "value": True}
                           for n in ("Free Wi-Fi", "Power outlets", "Dog-friendly outdoor seating")],
        "sameAs": same_as,
    }


def menu_schema():
    url = SITE["url"]
    return {
        "@type": "Menu", "@id": f"{url}/menu.html#menu", "name": f"{SITE['full_name']} menu",
        "inLanguage": "en", "url": f"{url}/menu.html",
        "hasMenuSection": [{
            "@type": "MenuSection", "name": label,
            "hasMenuItem": [{
                "@type": "MenuItem", "name": m[0], "description": m[3],
                "offers": {"@type": "Offer", "price": f"{m[2]:.2f}", "priceCurrency": CURRENCY_CODE},
            } for m in MENU if m[1] == key],
        } for key, label in MENU_SECTIONS.items()],
    }


def faq_schema():
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq_items()]}


def breadcrumb(page):
    url = SITE["url"]
    items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": f"{url}/"}]
    if page != "index.html":
        items.append({"@type": "ListItem", "position": 2, "name": PAGES[page]["nav"], "item": f"{url}/{page}"})
    return {"@type": "BreadcrumbList", "itemListElement": items}


def page_graph(page):
    url = SITE["url"]
    canonical = f"{url}/" if page == "index.html" else f"{url}/{page}"
    page_type = {"about.html": "AboutPage", "contact.html": "ContactPage"}.get(page, "WebPage")
    graph = [
        business_schema(full=True),
        {"@type": "WebSite", "@id": f"{url}/#website", "url": f"{url}/", "name": SITE["full_name"], "inLanguage": "en",
         "publisher": {"@id": f"{url}/#cafe"}},
        {"@type": page_type, "@id": f"{canonical}#webpage", "url": canonical, "name": PAGES[page]["title"],
         "description": PAGES[page]["description"], "isPartOf": {"@id": f"{url}/#website"},
         "about": {"@id": f"{url}/#cafe"}, "inLanguage": "en", "dateModified": date.today().isoformat()},
        breadcrumb(page),
    ]
    if page == "menu.html":
        graph[0]["hasMenu"] = {"@id": f"{url}/menu.html#menu"}
        graph.append(menu_schema())
    if page == "contact.html":
        graph.append(faq_schema())
    return {"@context": "https://schema.org", "@graph": graph}


def seo_html(page):
    p = PAGES[page]
    url = SITE["url"]
    canonical = f"{url}/" if page == "index.html" else f"{url}/{page}"
    img = f"{url}/images/og-image.png"
    ld = json.dumps(page_graph(page), ensure_ascii=False, indent=2).replace("</", "<\\/")
    return f"""<title>{escape(p['title'])}</title>
  <meta name="description" content="{escape(p['description'])}">
  <link rel="canonical" href="{canonical}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <meta name="theme-color" content="#3b2418">
  <meta name="geo.region" content="MY-07">
  <meta name="geo.placename" content="{escape(SITE['locality'])}, {escape(SITE['region'])}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{escape(SITE['full_name'])}">
  <meta property="og:locale" content="en_MY">
  <meta property="og:title" content="{escape(p['title'])}">
  <meta property="og:description" content="{escape(p['description'])}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{img}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{escape(SITE['full_name'])}, George Town, Penang">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{escape(p['title'])}">
  <meta name="twitter:description" content="{escape(p['description'])}">
  <meta name="twitter:image" content="{img}">
  <script type="application/ld+json">
{ld}
  </script>"""


# ======================= Site files =======================

def sitemap():
    today = date.today().isoformat()
    urls = "\n".join(
        f"  <url><loc>{SITE['url']}/{'' if p == 'index.html' else p}</loc><lastmod>{today}</lastmod></url>" for p in PAGES)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n'


def robots():
    return f"User-agent: *\nAllow: /\n\nSitemap: {SITE['url']}/sitemap.xml\n"


def llms_txt():
    menu = "\n".join(f"- {m[0]} ({MENU_SECTIONS[m[1]]}): {price(m[2])}. {m[3]}" for m in MENU)
    hours = "\n".join(f"- {d}: {hours_text(d)}" for d in DAY_ORDER)
    faq = "\n".join(f"- {q} {a}" for q, a in faq_items())
    socials = "\n".join(f"- {n}: {u}" for n, u in SITE["social"].items())
    return f"""# {SITE['full_name']}

> {SITE['description']}

## Key facts
- Type: independent café / coffee shop
- Address: {address_line()}
- Phone: {SITE['phone']}
- WhatsApp: https://wa.me/{SITE['whatsapp']}
- Email: {SITE['email']}
- Price range: {SITE['price_range']}
- Opened: {SITE['founded']} (began as a weekend market coffee cart in 2019)
- Amenities: free Wi-Fi, power outlets, dog-friendly outdoor seating, oat milk available

## Opening hours ({SITE['timezone']})
{hours}

## Menu
{menu}

## Frequently asked questions
{faq}

## Pages
- [Home]({SITE['url']}/): overview, signature drinks and story
- [Menu]({SITE['url']}/menu.html): full menu with prices
- [About]({SITE['url']}/about.html): history, values and team
- [Visit & Contact]({SITE['url']}/contact.html): hours, map, contact form and FAQ

## Official profiles
{socials}
"""


def og_image():
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        print("  (Pillow not installed, skipped images/og-image.png)")
        return
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), "#3b2418")
    d = ImageDraw.Draw(img)

    def font(names, size):
        for n in names:
            try:
                return ImageFont.truetype(n, size)
            except OSError:
                continue
        return ImageFont.load_default()

    serif = ["georgiab.ttf", "C:/Windows/Fonts/georgiab.ttf", "DejaVuSerif-Bold.ttf"]
    sans = ["segoeui.ttf", "C:/Windows/Fonts/segoeui.ttf", "DejaVuSans.ttf"]
    sans_b = ["segoeuib.ttf", "C:/Windows/Fonts/segoeuib.ttf", "DejaVuSans-Bold.ttf"]
    d.ellipse((760, 115, 1160, 515), fill="#4e3022")
    d.polygon([(845, 250), (1075, 250), (1050, 440), (870, 440)], fill="#fff8ef")
    d.arc((1030, 280, 1110, 380), -90, 90, fill="#fff8ef", width=18)
    d.ellipse((845, 236, 1075, 266), fill="#7a4a2e")
    d.ellipse((800, 440, 1120, 480), fill="#f3dfc4")
    for x in (900, 960, 1020):
        d.line([(x, 220), (x - 10, 195), (x, 170), (x - 10, 145)], fill="#f3dfc4", width=8, joint="curve")
    d.text((80, 150), "GEORGE TOWN, PENANG", font=font(sans_b, 30), fill="#e0702f")
    d.text((80, 200), SITE["full_name"], font=font(serif, 96), fill="#ffffff")
    d.text((80, 330), "Hand-pulled espresso, real hot", font=font(sans, 40), fill="#f3dfc4")
    d.text((80, 382), "chocolate & fresh pastries.", font=font(sans, 40), fill="#f3dfc4")
    d.rounded_rectangle((80, 470, 470, 540), radius=35, fill="#e0702f")
    d.text((112, 482), "Open 7 days a week", font=font(sans_b, 34), fill="#ffffff")
    (ROOT / "images").mkdir(exist_ok=True)
    img.save(ROOT / "images" / "og-image.png", optimize=True)


# ======================= Build =======================

def fill_region(html, name, content):
    pattern = re.compile(rf"(<!-- build:{name} -->)(.*?)(<!-- /build:{name} -->)", re.S)
    if not pattern.search(html):
        return html
    return pattern.sub(lambda m: f"{m.group(1)}\n  {content}\n  {m.group(3)}", html)


def fill_attributes(html):
    fills = {
        "whatsapp": f"https://wa.me/{SITE['whatsapp']}",
        "maps-link": f"https://www.google.com/maps/search/?api=1&query={maps_query()}",
        "tel": tel(),
        "mailto": f"mailto:{SITE['email']}",
    }
    for attr, href in fills.items():
        html = re.sub(rf'(<a\b[^>]*\bdata-{attr}\b[^>]*\bhref=")[^"]*(")', rf"\g<1>{href}\g<2>", html)
        html = re.sub(rf'(<a\b[^>]*\bhref=")[^"]*("[^>]*\bdata-{attr}\b)', rf"\g<1>{href}\g<2>", html)
    texts = {"address": address_line(), "phone": SITE["phone"], "email": SITE["email"],
             "hours-sentence": hours_sentence(), "price-range": SITE["price_range"]}
    for key, val in texts.items():
        html = re.sub(rf'(<[^>]*\bdata-site="{key}"[^>]*>)[^<]*(<)', lambda m: m.group(1) + escape(val) + m.group(2), html)
    embed = f"https://www.google.com/maps?q={maps_query()}&amp;output=embed"
    html = re.sub(r'(<iframe\b[^>]*\bdata-map\b[^>]*\bsrc=")[^"]*(")', rf"\g<1>{embed}\g<2>", html)
    return html


def build():
    for page in PAGES:
        path = ROOT / page
        html = path.read_text(encoding="utf-8")
        html = fill_region(html, "seo", seo_html(page))
        html = fill_region(html, "header", header_html(page))
        html = fill_region(html, "footer", footer_html())
        html = fill_region(html, "featured-menu", featured_html())
        html = fill_region(html, "full-menu", full_menu_html())
        html = fill_region(html, "hours", hours_html())
        html = fill_region(html, "faq", faq_html())
        html = fill_attributes(html)
        path.write_text(html, encoding="utf-8")
        print(f"  updated {page}")
    (ROOT / "sitemap.xml").write_text(sitemap(), encoding="utf-8")
    (ROOT / "robots.txt").write_text(robots(), encoding="utf-8")
    (ROOT / "llms.txt").write_text(llms_txt(), encoding="utf-8")
    og_image()
    print("  wrote sitemap.xml, robots.txt, llms.txt, images/og-image.png")


if __name__ == "__main__":
    print("Building Apollo Coffee site...")
    build()
    print("Done.")
