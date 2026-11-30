#!/usr/bin/env python3
"""The atlas design layer. Imports data and helpers from build.py and replaces its page renderers.
Run from repo root:  python3 _build/site.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import build as B
from build import E, T, MAPS, SERIES, SERMAP, LEAD, members, surl, url, wurl, img, coord, wcls, desc, credits, DIMS, SITE, COLMAP

SER_ERA = {'mountains': 'topo', 'parks': 'quad', 'countries': 'atlas', 'rivers': 'gilt', 'aero': 'portolan', 'cities': 'plan', 'printables': 'topo'}
ERANAME = {
 'topo': ('Topographic sheet', 'Topografische Karte'), 'quad': ('Survey quadrangle', 'Vermessungsblatt'),
 'atlas': ('Engraved atlas', 'Kupferstich-Atlas'), 'gilt': ('Gilt river chart', 'Vergoldete Flusskarte'),
 'portolan': ('Sea chart, 1539', 'Seekarte, 1539'), 'plan': ('Engraved city plan', 'Gestochener Stadtplan'),
 'fantasy': ('Uncharted', 'Unkartiert'),
}
MANNER = {
 'topo': ('Set like a Swiss topographic sheet', 'Gesetzt wie eine Schweizer Landeskarte'),
 'quad': ('Set like the USGS Grand Canyon sheet, 1923', 'Gesetzt wie das USGS-Blatt Grand Canyon, 1923'),
 'atlas': ('Set like the Homann Heirs atlas, Nuremberg 1752', 'Gesetzt wie der Atlas der Homännischen Erben, Nürnberg 1752'),
 'gilt': ('Set like Blaeu’s Rhine map, Amsterdam 1645, in gold', 'Gesetzt wie Blaeus Rheinkarte, Amsterdam 1645, in Gold'),
 'portolan': ('Set like the Carta Marina of Olaus Magnus, 1539', 'Gesetzt wie die Carta Marina des Olaus Magnus, 1539'),
 'plan': ('Set like the Köln city plan of 1752', 'Gesetzt wie der Kölner Stadtplan von 1752'),
}
# real old maps (public domain, Wikimedia Commons), cropped and zoomed
OLD = {
 'parks': ('quad-canyon', 'François E. Matthes and Richard T. Evans, Topographic map of the Grand Canyon National Park, USGS 1923',
           'https://commons.wikimedia.org/wiki/File:Topographic_map_of_the_Grand_Canyon_National_Park,_Arizona..._-_Topography_by_Fran%C3%A7ois_E._Matthes_;_and_Richard_T._Evans,_Surveyed_in_1902-1923._.._-_btv1b532133130_(1_of_2).jpg'),
 'countries': ('atlas-cartouche', 'Tobias Mayer, Homann Heirs, Helvetia, Nuremberg 1751',
           'https://commons.wikimedia.org/wiki/File:1752_Homann_Heirs_Map_of_Switzerland_-_Geographicus_-_Helvetia-hmhr-1753.jpg'),
 'rivers': ('gilt-rhenus', 'Willem Blaeu, Rhenus fluviorum Europae celeberrimus, Amsterdam 1645',
           'https://commons.wikimedia.org/wiki/File:Blaeu_1645_-_Rhenus_fluviorum_Europ%C3%A6_celeberrimus_cum_Mosa_Mosella_et_reliquis_in_illum_se_exonerantibus_fluminibus.jpg'),
 'cities': ('plan-koeln', 'Plan of Köln and Deutz, 1752',
           'https://commons.wikimedia.org/wiki/File:K%C3%B6ln_1752,_Ausschnitt_Deutzs.jpg'),
 'aero': ('marina-dania', 'Olaus Magnus, Carta Marina, 1539: the Danish isles',
           'https://commons.wikimedia.org/wiki/File:Carta_Marina.jpeg'),
 'wish': ('marina-monsters', 'Olaus Magnus, Carta Marina, 1539: the sea monsters of the North Atlantic',
           'https://commons.wikimedia.org/wiki/File:Carta_Marina.jpeg'),
}
def oldplate(key, lang, cls='oldplate'):
    if key not in OLD: return ''
    f, cap, src = OLD[key]
    pre = 'Detail: ' if lang == 'en' else 'Ausschnitt: '
    post = 'Public domain, via Wikimedia Commons' if lang == 'en' else 'Gemeinfrei, über Wikimedia Commons'
    pos = {'countries': '35% 8%', 'aero': '30% 40%'}.get(key, '50% 50%')
    return f'<figure class="{cls}"><img src="/assets/old/{f}.webp" style="object-position:{pos}" alt="" loading="lazy" decoding="async"><figcaption>{pre}<a href="{src}">{E(cap)}</a>. {post}.</figcaption></figure>'
ALT = {'hero': (1608, 'Zermatt, Valais'), 'mountains': (4634, 'Dufourspitze'), 'parks': (4392, 'Mount Rainier'),
       'countries': (2110, 'Hvannadalshnúkur, Iceland'), 'rivers': (0, 'Rhine mouth, North Sea'), 'aero': (68, 'Ærø, Denmark'),
       'cities': (53, 'Köln, Rhine'), 'printables': (4478, 'Matterhorn'), 'wish': (None, 'Terra incognita')}
ALT_DE = {'rivers': 'Rheinmündung, Nordsee', 'countries': 'Hvannadalshnúkur, Island', 'aero': 'Ærø, Dänemark', 'cities': 'Köln, Rhein', 'wish': 'Terra incognita'}
STR = {
 'en': dict(alt='metres', unknown='height unknown', sheets='Seven sheets, seven ways of drawing the world',
            sheetsp='Every series is printed here in the manner of a different mapmaking tradition. Pick a sheet.',
            browse='Browse the {n} maps', etsy='Shop on Etsy', key1='Contour, 200 m', key2='Glacier contour', key3='Summit, metres',
            card='Zermatt, the print', cards='Relief map from 30 m elevation data', wish_h='Where the map runs out.',
            wish_p='Every map here started as a place someone loved. Tell us yours, and the places wished for most become the next prints.',
            sheet='Sheet'),
 'de': dict(alt='Meter', unknown='Höhe unbekannt', sheets='Sieben Blätter, sieben Arten, die Welt zu zeichnen',
            sheetsp='Jede Serie ist hier im Stil einer anderen Kartentradition gesetzt. Such dir ein Blatt aus.',
            browse='Alle {n} Karten ansehen', etsy='Zum Etsy-Shop', key1='Höhenlinie, 200 m', key2='Gletscher-Höhenlinie', key3='Gipfel, Meter',
            card='Zermatt als Druck', cards='Reliefkarte aus 30-m-Höhendaten', wish_h='Wo die Karte endet.',
            wish_p='Jede Karte hier begann mit einem Ort, den jemand liebt. Nenn uns deinen, und die meistgewünschten Orte werden die nächsten Drucke.',
            sheet='Blatt'),
}
TRI = '<svg viewBox="0 0 10 10" aria-hidden="true"><path d="M5 0l5 9H0z" fill="currentColor"/></svg>'

def place(key, lang):
    a, p = ALT[key]
    return ALT_DE.get(key, p) if lang == 'de' else p

def instr(lang, era, key):
    a, _ = ALT[key]; S = STR[lang]
    top = 100 - (a or 0) / 5000 * 100
    ticks = ''.join(f'<i style="top:{100 - k / 5000 * 100:.0f}%"></i>' for k in range(0, 5001, 1000))
    return f"""<aside class="instr" aria-hidden="true">
  <span class="era">{ERANAME[era][0 if lang=='en' else 1]}</span>
  <div class="scale">{ticks}<em style="top:{top:.0f}%"></em></div>
  <div class="alt"><b>{'?' if a is None else f'{a:,}'.replace(',', ' ')}</b><small>{S['alt'] if a is not None else S['unknown']}</small></div>
  <span class="place">{E(place(key, lang))}</span>
</aside>"""

def sec_attrs(lang, era, key):
    a, _ = ALT[key]
    return f'data-era="{era}" data-alt="{"" if a is None else a}" data-place="{E(place(key, lang))}" data-eraname="{ERANAME[era][0 if lang=="en" else 1]}"'

def head(lang, title, desc_, path, alt_path, ogimg=None, extra='', era='topo', key='hero'):
    L = T[lang]
    en, de = (path, alt_path) if lang == 'en' else (alt_path, path)
    og = ogimg or img(MAPS[0], 'poster', 960)
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc_)}">
<link rel="canonical" href="{SITE}{path}">
<link rel="alternate" hreflang="en" href="{SITE}{en}">
<link rel="alternate" hreflang="de" href="{SITE}{de}">
<link rel="alternate" hreflang="x-default" href="{SITE}{en}">
<link rel="icon" href="/gaias-logo.png">
<meta name="theme-color" content="#FAFAF6">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Gaia’s Footprint">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc_)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}{og}">
<meta property="og:locale" content="{'en_US' if lang=='en' else 'de_DE'}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/assets/fonts/archivo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
<script src="/assets/site.js" defer></script>
{extra}</head>
<body data-era="{era}">
<a class="skip" href="#main">{'Skip to content' if lang=='en' else 'Zum Inhalt'}</a>
{instr(lang, era, key)}
<div class="offer" hidden><div class="wrap"><a href="https://www.etsy.com/shop/Gaiasfootprint"></a></div></div>
<div class="wrap">
<header class="collar">
  <a class="mark" href="{L['home']}"><img src="/assets/logo-ink.png" width="104" height="50" alt="Gaia’s Footprint"><span>{'Map prints' if lang=='en' else 'Kartendrucke'}</span></a>
  <nav class="nav" aria-label="{'Main' if lang=='en' else 'Hauptmenü'}">
    <a href="{L['home']}#maps">{L['series']}</a>
    <a href="{L['home']}#method">{L['method']}</a>
    <a href="{wurl(lang)}">{L['wishnav']}</a>
    <a href="https://www.etsy.com/shop/Gaiasfootprint">{L['shop']}</a>
    <a href="{alt_path}" hreflang="{L['otherlang']}" lang="{L['otherlang']}">{L['other']}</a>
  </nav>
  <div class="region" role="group" aria-label="{L['shipto']}"><span>{L['shipto']}</span><button type="button" data-r="eu" aria-pressed="false">{L['eu']}</button><button type="button" data-r="us" aria-pressed="false">{L['usa']}</button></div>
</header>
</div>
"""

def foot(lang):
    L = T[lang]
    return f"""<div class="wrap"><footer class="foot">
  <span>{L['foot']}</span>
  <nav>
    <a href="/impressum/">{L['imp']}</a>
    <a href="/datenschutz/">{L['dsv']}</a>
    <a href="/essentials/">{L['ess']}</a>
    <a href="{wurl(lang)}">{L['contact']}</a>
  </nav>
</footer></div>
</body>
</html>
"""

def card(m, lang):
    L = T[lang]; w, h = DIMS[m['slug']]
    eds = [k for k in ('eu', 'us', 'dl', 'print') if k in m['ed']]
    tags = ''.join(f'<i data-ed="{k}">{L["tags"][k]}</i>' for k in eds)
    aero = 'aero' if m['col'] == 'aero' else ''
    return f"""<a class="card" href="{url(m, lang)}" data-eds="{' '.join(eds)}" data-scope="{aero}">
  <div class="frame"><img src="{img(m,'poster',480)}" srcset="{img(m,'poster',480)} 480w, {img(m,'poster',960)} 960w" sizes="(max-width:520px) 45vw, 15rem" width="480" height="{round(480*h/w)}" alt="{E(m['t'][lang])} {'shaded relief map print' if lang=='en' else 'Reliefkarte als Kunstdruck'}" loading="lazy" decoding="async"></div>
  <h3{wcls(m)}>{E(m['t'][lang])}</h3>
  <div class="meta"><span>{coord(m)}</span><span class="eds">{tags}</span><span class="sale"></span></div>
</a>"""

def hero(lang):
    L = T[lang]; S = STR[lang]; z = next(x for x in MAPS if x['slug'] == 'zermatt')
    ticks = '<span class="t" style="left:0">7°35′ E</span><span class="t" style="left:38%">7°45′ E</span><span class="t" style="left:76%">7°55′ E</span><span class="l" style="top:18%">46°05′ N</span><span class="l" style="top:62%">45°55′ N</span>'
    h1 = 'The shape<br>of the places<br><b>you love.</b>' if lang == 'en' else 'Die Form<br>der Orte,<br><b>die du liebst.</b>'
    return f"""<section class="hero wrap" {sec_attrs(lang,'topo','hero')}>
  <div class="neat">
    <object class="plate" data="/assets/hero-zermatt.svg" type="image/svg+xml" aria-hidden="true" tabindex="-1"></object>
    <div class="ticks" aria-hidden="true">{ticks}</div>
    <h1>{h1}</h1>
    <div class="legend">
      <p>{L['lede'].format(n=len(MAPS))}</p>
      <div class="acts"><a class="btn" href="#maps">{S['browse'].format(n=len(MAPS))}</a><a class="btn ghost" href="https://www.etsy.com/shop/Gaiasfootprint">{S['etsy']}</a></div>
      <div class="key" aria-hidden="true"><span><i></i>{S['key1']}</span><span><i class="g"></i>{S['key2']}</span><span>{TRI}{S['key3']}</span></div>
    </div>
    <a class="sheetcard" href="{url(z, lang)}"><img src="{img(z,'poster',480)}" width="480" height="720" alt="{'Zermatt shaded relief map print' if lang=='en' else 'Zermatt Reliefkarte als Kunstdruck'}"><b>{S['card']}</b><small>{S['cards']}</small><div class="bar" aria-hidden="true"><i></i><i></i><i></i><i></i></div></a>
  </div>
</section>"""

def band(key, lang, i):
    L = T[lang]; _, en, de, den, dde = SERMAP[key]; era = SER_ERA[key]
    ms = members(key); name = en if lang == 'en' else de
    return f"""<section class="band" id="{key}" {sec_attrs(lang, era, key)} aria-labelledby="h-{key}">{oldplate(key, lang)}
<div class="wrap">
  <div class="band-head">
    <div><p class="manner">{MANNER[era][0 if lang=='en' else 1]}</p><h2 id="h-{key}"><a href="{surl(key, lang)}">{name}</a></h2></div>
    <div><p>{den if lang=='en' else dde}</p><a class="seeall" href="{surl(key, lang)}">{L['seeall'].format(n=len(ms))}</a></div>
  </div>
  <div class="grid strip">{''.join(card(m, lang) for m in ms[:4])}</div>
</div></section>"""

def home(lang):
    L = T[lang]; S = STR[lang]; other = T[L['otherlang']]['home']
    title = "Gaia’s Footprint · Shaded relief map prints and topographic posters" if lang == 'en' else "Gaia’s Footprint · Reliefkarten und topografische Poster"
    d = L['lede'].format(n=len(MAPS))
    org = {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": SITE + "/#org", "name": "Gaia’s Footprint", "url": SITE + "/", "logo": SITE + "/gaias-logo.png",
         "sameAs": ["https://www.etsy.com/shop/Gaiasfootprint"]},
        {"@type": "WebSite", "name": "Gaia’s Footprint", "url": SITE + "/", "inLanguage": lang, "publisher": {"@id": SITE + "/#org"}},
        {"@type": "ItemList", "name": "Map series", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": (s[1] if lang == 'en' else s[2]), "url": SITE + surl(s[0], lang)} for i, s in enumerate(SERIES)]}]}
    out = [head(lang, title, d, L['home'], other, extra=f'<script type="application/ld+json">{json.dumps(org, ensure_ascii=False)}</script>\n')]
    out.append('<main id="main">')
    out.append(hero(lang))
    out.append(f'<nav class="sheets wrap" id="maps" aria-labelledby="h-sheets"><h2 id="h-sheets">{S["sheets"]}</h2><p>{S["sheetsp"]}</p><div class="sheet-grid">')
    for i, (key, en, de, _, _) in enumerate(SERIES):
        k = len(members(key))
        out.append(f'<a href="#{key}" data-era="{SER_ERA[key]}"><span class="no">{S["sheet"]} {i+1}</span><b>{en if lang=="en" else de}</b><small>{k} {L["prints"]}, {ERANAME[SER_ERA[key]][0 if lang=="en" else 1].lower()}</small></a>')
    out.append('</div></nav>')
    for i, (key, *_r) in enumerate(SERIES):
        out.append(band(key, lang, i))
    out.append(f"""<section class="uncharted" {sec_attrs(lang,'fantasy','wish')} aria-labelledby="h-wish">
  {oldplate('wish', lang, 'chart')}
  <div class="wrap"><div class="note"><h2 id="h-wish">{S['wish_h']}</h2><p>{S['wish_p']}</p><a class="btn" href="{wurl(lang)}">{L['wishnav']}</a></div></div>
</section>""")
    out.append(f"""<section class="method wrap" id="method" {sec_attrs(lang,'topo','hero')} aria-labelledby="h-method">
  <h2 id="h-method">{L['mh']}</h2><div class="cols">""")
    for h, p in L['m']:
        out.append(f'<div><h3>{h}</h3><p>{p}</p></div>')
    out.append(f'</div><p class="flat">{L["flat"]}</p></section></main>')
    out.append(foot(lang))
    return ''.join(out)

def seriespage(key, lang):
    L = T[lang]; _, en, de, den, dde = SERMAP[key]; era = SER_ERA[key]
    name = en if lang == 'en' else de; d = den if lang == 'en' else dde
    ms = members(key); lead = next(x for x in MAPS if x['slug'] == LEAD[key])
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": name, "description": d, "url": SITE + surl(key, lang), "inLanguage": lang},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Gaia’s Footprint", "item": SITE + L['home']},
            {"@type": "ListItem", "position": 2, "name": name, "item": SITE + surl(key, lang)}]},
        {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": SITE + url(m, lang), "name": m['t'][lang]} for i, m in enumerate(ms)]}]}
    seo_title = f"{name}: shaded relief map prints | Gaia’s Footprint" if lang == 'en' else f"{name}: Reliefkarten als Kunstdruck | Gaia’s Footprint"
    out = [head(lang, seo_title, d, surl(key, lang), surl(key, L['otherlang']), img(lead, 'poster', 960),
                f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n', era=era, key=key)]
    out.append(f"""<main id="main" class="wrap">
<p class="crumbs"><a href="{L['home']}#maps">{L['series']}</a></p>
<header class="series-head">
  <div><p class="manner">{MANNER[era][0 if lang=='en' else 1]}</p><h1>{name}</h1><p>{d}</p><p class="count">{len(ms)} {L['prints']}</p></div>
  {oldplate(key, lang, 'headplate') or f'<img src="{img(lead,"detail",1200)}" alt="" decoding="async">'}
</header>
<div class="grid">{''.join(card(m, lang) for m in ms)}</div></main>""")
    out.append(foot(lang))
    return ''.join(out)

def mappage(m, lang):
    L = T[lang]; t = m['t'][lang]; s = m['slug']; era = SER_ERA[m['col']]
    colname = COLMAP[m['col']][1 if lang == 'en' else 2]
    d = desc(m, lang)
    title = f"{L['title'].format(t=t)} | Gaia’s Footprint"
    w, h = DIMS[s]
    eds = [k for k in ('eu', 'us', 'dl', 'print') if k in m['ed']]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "VisualArtwork", "name": t, "description": d, "image": [SITE + img(m, 'poster', 1500), SITE + img(m, 'room', 1400), SITE + img(m, 'detail', 1200)],
         "artform": "Print", "artMedium": "Giclée print", "artworkSurface": "Paper", "url": SITE + url(m, lang),
         "contentLocation": {"@type": "Place", "name": t, "geo": {"@type": "GeoCoordinates", "latitude": m['lat'], "longitude": m['lon']}},
         "creator": {"@type": "Organization", "name": "Gaia’s Footprint", "url": SITE + "/"},
         "sameAs": [f"https://www.etsy.com/listing/{m['ed'][k]}" for k in eds]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Gaia’s Footprint", "item": SITE + L['home']},
            {"@type": "ListItem", "position": 2, "name": colname, "item": SITE + surl(m['col'], lang)},
            {"@type": "ListItem", "position": 3, "name": t, "item": SITE + url(m, lang)}]}]}
    out = [head(lang, title, d, url(m, lang), url(m, L['otherlang']), img(m, 'poster', 960),
                f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n', era=era, key=m['col'])]
    sub = B.SUB_DE.get(s, m['sub']) if lang == 'de' else m['sub']
    out.append(f"""<main id="main" class="wrap">
<p class="crumbs"><a href="{surl(m['col'], lang)}">{colname}</a></p>
<div class="sheet">
  <div class="plate"><img src="{img(m,'poster',960)}" srcset="{img(m,'poster',960)} 960w, {img(m,'poster',1500)} 1500w" sizes="(max-width:860px) 92vw, 50vw" width="960" height="{round(960*h/w)}" alt="{E(t)} {'shaded relief map print' if lang=='en' else 'Reliefkarte als Kunstdruck'}" fetchpriority="high"></div>
  <div class="about">
    <p class="manner">{MANNER[era][0 if lang=='en' else 1]}</p>
    <h1{wcls(m)}>{E(t)}</h1>
    <p class="sub">{E(sub)}</p>
    <p class="coord">{coord(m)}</p>
    <p class="desc">{E(d)}</p>
    <p class="sale-note" data-scope="{'aero' if m['col']=='aero' else ''}"></p>
    <ul class="buy" aria-label="{L['buyh']}">""")
    custom = m['ed'].get('custom')
    for k in eds:
        lab, sm = (L['edc'] if custom and k in ('eu', 'us') else L['ed'])[k]
        away = f'<em class="away">{L["away"][k]}</em>' if k in ('eu', 'us') else ''
        out.append(f'<li data-ed="{k}"><a href="https://www.etsy.com/listing/{m["ed"][k]}"><b>{lab}<span class="mine">{L["foryou"]}</span></b><small>{sm}</small><span class="go">{L["view"]}</span></a>{away}</li>')
    out.append(f"""</ul>
    <p class="note">{L['flat']}</p>
    <p class="data">{L['data']}: {credits(m)}</p>
  </div>
</div>
<div class="views">
  <figure><img src="{img(m,'room',1400)}" alt="{E(t)} {'print framed on a wall' if lang=='en' else 'Druck gerahmt an der Wand'}" loading="lazy" decoding="async"><figcaption>{L['room']}</figcaption></figure>
  <figure><img src="{img(m,'detail',1200)}" alt="{E(t)} {'relief detail' if lang=='en' else 'Relief im Detail'}" loading="lazy" decoding="async"><figcaption>{L['detail']}</figcaption></figure>
</div>
<section class="more"><h2><a href="{surl(m['col'], lang)}">{L['more']}</a></h2><div class="grid">""")
    sib = [x for x in MAPS if x['col'] == m['col'] and x['slug'] != s][:4]
    out += [card(x, lang) for x in sib]
    out.append('</div></section></main>')
    out.append(foot(lang))
    return ''.join(out)

_orig_wish = B.wishpage
def wishpage(lang):
    html = _orig_wish(lang)
    html = html.replace('<body data-era="topo">', '<body data-era="fantasy">', 1)
    html = html.replace('<main id="main" class="text wish">', '<main id="main" class="wrap"><div class="text wish">'+oldplate('wish', lang, 'wishmap')+'', 1)
    html = html.replace('</form>\n</main>', '</form>\n</div></main>', 1)
    return html

def wish_head(lang, title, desc_, path, alt_path, ogimg=None, extra=''):
    return head(lang, title, desc_, path, alt_path, ogimg, extra, era='fantasy', key='wish')

INSTR_JS = r"""
/* margin instrument: era, altitude and place follow the section in view */
const rail=document.querySelector('.instr');
if(rail&&'IntersectionObserver' in window){
  const eraEl=rail.querySelector('.era'),num=rail.querySelector('.alt b'),unit=rail.querySelector('.alt small'),plc=rail.querySelector('.place'),mk=rail.querySelector('.scale em');
  const unitTxt=unit.textContent, reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  let cur=parseFloat(num.textContent.replace(/\s/g,''))||0, raf=0;
  const fmt=v=>Math.round(v).toLocaleString('fr-FR').replace(/ | /g,' ');
  function tween(to){cancelAnimationFrame(raf);const from=cur,t0=performance.now(),d=reduce?0:1100;
    const step=t=>{const k=d?Math.min(1,(t-t0)/d):1,e=1-Math.pow(2,-10*k);cur=from+(to-from)*(k>=1?1:e);num.textContent=fmt(cur);if(k<1)raf=requestAnimationFrame(step)};raf=requestAnimationFrame(step)}
  const secs=[...document.querySelectorAll('[data-eraname]')];
  const io=new IntersectionObserver(es=>{es.forEach(en=>{if(!en.isIntersecting)return;const s=en.target;
    document.body.dataset.era=s.dataset.era;eraEl.textContent=s.dataset.eraname;plc.textContent=s.dataset.place;
    if(s.dataset.alt===''){num.textContent='?';unit.textContent=document.documentElement.lang==='de'?'Höhe unbekannt':'height unknown';mk.style.top='50%'}
    else{const a=+s.dataset.alt;unit.textContent=unitTxt;tween(a);mk.style.top=(100-a/5000*100)+'%'}})},{rootMargin:'-45% 0px -45% 0px'});
  secs.forEach(s=>io.observe(s));
}
"""

_orig_js = B.sitejs
def sitejs():
    js = _orig_js()
    return js.replace('/* locator map tooltips */', INSTR_JS + '\n/* locator map tooltips */')

_orig_imp = B.impressum
def impressum():
    items = ''.join(f'<li><a href="{src}">{E(cap)}</a></li>' for _, (f, cap, src) in OLD.items() if _ != 'wish')
    return _orig_imp().replace('</main>', f'<h2>Historische Karten</h2><p>Die Kartenausschnitte auf dieser Website stammen aus gemeinfreien historischen Karten über Wikimedia Commons:</p><ul>{items}</ul></main>', 1)
B.impressum = impressum
# install the new renderers into build.py's namespace so every page uses them
B.head = head; B.foot = foot; B.card = card; B.home = home; B.seriespage = seriespage; B.mappage = mappage; B.sitejs = sitejs
def _wishpage(lang):
    B.head = wish_head
    try: return wishpage(lang)
    finally: B.head = head
B.wishpage = _wishpage

if __name__ == '__main__':
    B.main()
