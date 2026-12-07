"""Company details in the footer and structured data (JSON-LD) for search engines and AI.

Used by build-en.py, which adds both blocks to every Russian and English page.
To change the details (e.g. a new certificate number), edit COMPANY / LEGAL below
and run:  python scripts/build-en.py
"""
import html as htmllib
import json
import re

SITE_URL = "https://matrixlab.pro"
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
    "halal": "РОСС RU.32530.04ХЛЛ0.ОС06.31895",
    "kosher": "РОСС RU.32478.04.КОШ0.ОС02.04324",
    "cert_period": "11.04.2023–10.04.2026",
}
C = COMPANY

LEGAL = {
    "ru": [
        "<b>%s (Matrix Lab)</b>" % C["legal_ru"],
        "ИНН %s · ОГРН %s" % (C["inn"], C["ogrn"]),
        "Адрес: %s, г. %s, %s" % (C["postcode"], C["city_ru"], C["street_ru"]),
        'Эл. почта: <a href="mailto:%s">%s</a>' % (C["email"], C["email"]),
        "Свидетельство о государственной регистрации № %s от %s" % (C["sgr"], C["sgr_date"]),
        "Сертификат «Халяль» № %s, срок действия %s" % (C["halal"], C["cert_period"]),
        "Сертификат кошерности № %s, срок действия %s" % (C["kosher"], C["cert_period"]),
        "БАД. Не является лекарственным средством.",
    ],
    "en": [
        "<b>%s</b>" % C["legal_en"],
        "TIN (INN) %s · PSRN (OGRN) %s" % (C["inn"], C["ogrn"]),
        "Address: %s, %s, Russia, %s" % (C["street_en"], C["city_en"], C["postcode"]),
        'Email: <a href="mailto:%s">%s</a>' % (C["email"], C["email"]),
        "State registration certificate No. %s of %s" % (C["sgr"], C["sgr_date"]),
        "Halal certificate No. %s, valid %s" % (C["halal"].replace("РОСС", "ROSS"), C["cert_period"]),
        "Kosher certificate No. %s, valid %s" % (C["kosher"].replace("РОСС", "ROSS"), C["cert_period"]),
        "Dietary supplement. Not a medicine.",
    ],
}

LEGAL_RE = re.compile(r'<!--ml-legal-->.*?<!--/ml-legal-->', re.S)
LD_RE = re.compile(r'\s*<!--ld-->.*?<!--/ld-->', re.S)
FAQ_RE = re.compile(r'<h5 class="s-faq-type-3__ask[^"]*">(.*?)</h5><div class="s-faq-type-3__answer"><div class="s-faq-type-3__answer-text[^"]*">(.*?)</div></div></div>', re.S)


def strip(html):
    return LD_RE.sub('', LEGAL_RE.sub('', html))


def legal_block(lang):
    rows = ''.join('<p>%s</p>' % r for r in LEGAL[lang])
    return ('<!--ml-legal--><footer class="ml-legal" aria-label="%s"><div class="ml-legal__in">%s</div></footer><!--/ml-legal-->'
            % ('Company details' if lang == 'en' else 'Реквизиты', rows))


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
    return ('\n<!--ld--><link rel="canonical" href="%s"><script type="application/ld+json">\n%s\n</script><!--/ld-->'
            % (page_url, data))


def add(html, lang, path):
    html = strip(html)
    if path in SKIP:
        return html
    html = html.replace('</head>', jsonld(html, lang, path) + '\n</head>', 1)
    if '<template id="popups-stash">' in html:
        html = html.replace('<template id="popups-stash">', legal_block(lang) + '<template id="popups-stash">', 1)
    return html
