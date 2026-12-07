"""Company details in the footer and structured data (JSON-LD) for search engines and AI.

Used by build-en.py, which adds both blocks to every Russian and English page.
To change the details (e.g. a new certificate number), edit COMPANY / LEGAL below
and run:  python scripts/build-en.py
"""
import html as htmllib
import json
import re

SITE_URL = "https://matrixlab.pro"
# search engine ownership checks (Google is verified by a DNS TXT record, Bing via Google import)
VERIFY = '<meta name="yandex-verification" content="82e572fdee9aeeeb">'
SKIP = {"landingtusur"}          # pages that are not part of the Matrix Lab site

COMPANY = {
    "name_ru": "Мейтрикс Лаб",
    "name_en": "Matrix Lab",
    "legal_ru": "ООО «Мейтрикс Лаб»",
    "legal_en": "Matrix Lab LLC (OOO «Meitriks Lab»)",
    "inn": "9724084890",
    "ogrn": "1227700327150",
    "postcode": "115211",
    "city_ru": "Москва", "city_en": "Moscow",
    "street_ru": "ул. Борисовские пруды, д. 13, корп. 1",
    "street_en": "13 Borisovskie Prudy St., bldg. 1",
    "email": "matrixlab@bk.ru",
    "logo": SITE_URL + "/assets/img/fc493bfc-c8cc-48fe-84dd-252bdcdd58af-3541324.png",
    "image": SITE_URL + "/assets/img/8c353de7-4010-40ef-8d07-a90b1301a475-5206289.png",
    "same_as": ["https://vk.com/public216438684"],
    "sgr": "RU.77.99.11.003.R.003070.09.22",
    "sgr_date": "05.09.2022",
    "year": "2026",
}
C = COMPANY

LEGAL = {
    "ru": [
        "%s (Matrix Lab). %s" % (C["legal_ru"], C["year"]),
        "ИНН %s · ОГРН %s" % (C["inn"], C["ogrn"]),
        "Адрес: %s, г. %s, %s" % (C["postcode"], C["city_ru"], C["street_ru"]),
        'Эл. почта: <a href="mailto:%s">%s</a>' % (C["email"], C["email"]),
        "Свидетельство о государственной регистрации № %s от %s" % (C["sgr"], C["sgr_date"]),
        "БАД. Не является лекарственным средством.",
    ],
    "en": [
        "%s. %s" % (C["legal_en"], C["year"]),
        "TIN (INN) %s · PSRN (OGRN) %s" % (C["inn"], C["ogrn"]),
        "Address: %s, %s, Russia, %s" % (C["street_en"], C["city_en"], C["postcode"]),
        'Email: <a href="mailto:%s">%s</a>' % (C["email"], C["email"]),
        "State registration certificate No. %s of %s" % (C["sgr"], C["sgr_date"]),
        "Dietary supplement. Not a medicine.",
    ],
}

LEGAL_RE = re.compile(r'<!--ml-legal-->.*?<!--/ml-legal-->', re.S)       # replaced the copyright line
LEGAL_SEC_RE = re.compile(r'<!--ml-legal-sec-->.*?<!--/ml-legal-sec-->', re.S)  # own footer section
SLOT = '<!--ml-legal-slot-->'
DIVIDER = re.compile(r'<div class="s-footer-customer-type-4__divider">.*?</div></div>', re.S)
COPYRIGHT = '<div class="sb-text-opacity sb-font-p3">ООО "Мейтрикс Лаб". 2026</div>'
LD_RE = re.compile(r'\s*<!--ld-->.*?<!--/ld-->', re.S)
FAQ_RE = re.compile(r'<h5 class="s-faq-type-3__ask[^"]*">(.*?)</h5><div class="s-faq-type-3__answer"><div class="s-faq-type-3__answer-text[^"]*">(.*?)</div></div></div>', re.S)


def strip(html):
    html = LEGAL_SEC_RE.sub('', html)
    html = LEGAL_RE.sub(SLOT, html)
    return LD_RE.sub('', html)


def legal_lines(lang):
    """Company details in the same style as the builder's copyright line."""
    return ('<div class="sb-text-opacity sb-font-p3 ml-req">%s</div>'
            % '<br>'.join(LEGAL[lang]))


def put_legal(html, lang):
    block = '<!--ml-legal-->' + legal_lines(lang) + '<!--/ml-legal-->'
    if SLOT in html:
        return html.replace(SLOT, block, 1)
    if COPYRIGHT in html:
        return html.replace(COPYRIGHT, block, 1)
    m = DIVIDER.search(html)          # builder footer without a copyright line: put it under the divider
    if m:
        return html[:m.end()] + block + html[m.end():]
    sec = ('<!--ml-legal-sec--><section class="ml-legal-sec sb-text-dark sb-padding-top_s sb-padding-bottom_s">'
           '<div class="sb-container sb-m-clear-bottom">%s</div></section><!--/ml-legal-sec-->' % legal_lines(lang))
    return html.replace('<template id="popups-stash">', sec + '<template id="popups-stash">', 1)


def text(s):
    s = re.sub(r'<br\s*/?>', ' ', s)
    s = re.sub(r'<[^>]+>', ' ', s)
    return re.sub(r'\s+', ' ', htmllib.unescape(s)).strip()


def org(lang):
    en = lang == 'en'
    return {
        "@type": "Organization",
        "@id": SITE_URL + "/#org",
        "name": C["name_en"] if en else C["name_ru"],
        "alternateName": [C["name_ru"] if en else C["name_en"], C["legal_ru"]],
        "legalName": C["legal_ru"],
        "url": SITE_URL + "/",
        "logo": C["logo"],
        "email": C["email"],
        "taxID": C["inn"],
        "identifier": [
            {"@type": "PropertyValue", "propertyID": "INN", "value": C["inn"]},
            {"@type": "PropertyValue", "propertyID": "OGRN", "value": C["ogrn"]},
        ],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": C["street_en"] if en else C["street_ru"],
            "addressLocality": C["city_en"] if en else C["city_ru"],
            "postalCode": C["postcode"],
            "addressCountry": "RU",
        },
        "sameAs": C["same_as"],
    }


def product(lang):
    en = lang == 'en'
    def offer(name, price):
        return {"@type": "Offer", "name": name, "price": price, "priceCurrency": "RUB",
                "availability": "https://schema.org/InStock", "seller": {"@id": SITE_URL + "/#org"}}
    return {
        "@type": "Product",
        "@id": SITE_URL + "/#product",
        "name": ("Fish Collagen and Elastin with Hyaluronic Acid and Vitamin C" if en else
                 "Морские коллаген и эластин с добавлением гиалуроновой кислоты и витамина С"),
        "alternateName": ("Морские коллаген и эластин с добавлением гиалуроновой кислоты и витамина С" if en else
                          "Fish Collagen and Elastin with Hyaluronic Acid and Vitamin C"),
        "description": ("Dietary supplement with marine elastin and collagen, hyaluronic acid and vitamin C. "
                        "Per capsule: 99 mg elastin, 399 mg collagen, 30 mg hyaluronic acid, 60 mg vitamin C. "
                        "Made in Russia. Not a medicine." if en else
                        "Биологически активная добавка к пище с морскими эластином и коллагеном, гиалуроновой кислотой и витамином С. "
                        "В одной капсуле: 99 мг эластина, 399 мг коллагена, 30 мг гиалуроновой кислоты, 60 мг витамина С. "
                        "Произведено в России. Не является лекарственным средством."),
        "image": C["image"],
        "brand": {"@type": "Brand", "name": "Matrix Lab" if en else "Мейтрикс Лаб (Matrix Lab)"},
        "manufacturer": {"@id": SITE_URL + "/#org"},
        "countryOfOrigin": "RU",
        "category": "Dietary supplement" if en else "Биологически активная добавка к пище",
        "additionalProperty": [
            {"@type": "PropertyValue",
             "name": "State registration certificate" if en else "Свидетельство о государственной регистрации",
             "value": "%s (%s)" % (C["sgr"], C["sgr_date"])},
        ],
        "offers": [
            offer("30 capsules" if en else "30 капсул", "4350"),
            offer("90 capsules" if en else "90 капсул", "11750"),
        ],
    }


def jsonld(html, lang, path):
    """JSON-LD graph for one page, built from the page itself (title, FAQ)."""
    en = lang == 'en'
    home = SITE_URL + ('/en/' if en else '/')
    page_url = home + (path + '/' if path else '')
    m = re.search(r'<title>(.*?)</title>', html, re.S)
    title = text(m.group(1)) if m else ''
    m = re.search(r'<meta name="description" content="([^"]*)"', html)
    desc = htmllib.unescape(m.group(1)) if m else ''
    graph = [
        org(lang),
        {"@type": "WebSite", "@id": SITE_URL + "/#site", "url": SITE_URL + "/",
         "name": "Matrix Lab" if en else "Мейтрикс Лаб (Matrix Lab)",
         "inLanguage": ["ru", "en"], "publisher": {"@id": SITE_URL + "/#org"}},
        {"@type": "WebPage", "@id": page_url + "#page", "url": page_url, "name": title,
         "description": desc, "inLanguage": lang, "isPartOf": {"@id": SITE_URL + "/#site"},
         "about": {"@id": SITE_URL + "/#org"}},
    ]
    if path in ('', 'product', 'sport', 'corporate'):
        graph.append(product(lang))
    if path:
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home" if en else "Главная", "item": home},
            {"@type": "ListItem", "position": 2, "name": title.split(' — ')[0], "item": page_url},
        ]})
    faq = [(text(q), text(a)) for q, a in FAQ_RE.findall(html)]
    if faq:
        graph.append({"@type": "FAQPage", "@id": page_url + "#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)
    data = data.replace('</', '<\\/')
    return ('\n<!--ld-->' + VERIFY + '<link rel="canonical" href="%s"><script type="application/ld+json">\n%s\n</script><!--/ld-->'
            % (page_url, data))


def add(html, lang, path):
    html = strip(html)
    if path in SKIP:
        return html
    html = html.replace('</head>', jsonld(html, lang, path) + '\n</head>', 1)
    if '<template id="popups-stash">' in html:
        html = put_legal(html, lang)
    return html
