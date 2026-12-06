#!/usr/bin/env python3
"""Builds the Gaia's Footprint map site (EN at /, DE at /de/) from catalog.py.
Run from repo root:  python3 _build/build.py   (needs _build/world.json from worldmap.mjs)"""
import json, os, html, sys
sys.path.insert(0, os.path.dirname(__file__))
from catalog import C
from offers import OFFERS

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SITE = 'https://gaiasfootprint.com'
WORLD = json.load(open(os.path.join(ROOT, '_build/world.json')))
DIMS = json.load(open(os.path.join(ROOT, '_build/dims.json')))
E = html.escape

# Impressum: § 5 DDG needs a postal address. Fill in before going live.
OWNER = 'Mohd Robiul Alam'
ADDRESS = 'Ortshofstr. 35<br>50354 Hürth'
EMAIL = 'info@gaiasfootprint.com'

WATER = {'rivers'} ; WATER_SLUGS = {'lake-como', 'crater-lake'}
SUB_DE = {'rhine':'Von den Alpen bis zur Nordsee','danube':'Vom Schwarzwald bis zum Schwarzen Meer','elbe':'Vom Riesengebirge bis Hamburg','weser':'Werra, Fulda und Weser','oder':'Von Mähren bis zur Ostsee','loire':'Frankreichs längster Fluss','rhone':'Vom Rhonegletscher bis zum Mittelmeer','po':'Vom Monviso bis zur Adria','colorado-river':'Der amerikanische Südwesten','columbia-river':'Der pazifische Nordwesten','mississippi':'Das Herz Nordamerikas','hudson':'Von den Adirondacks bis New York','aero':'Dänemarks Hochzeitsinsel','aero-folk':'Inselkarte im Linolschnitt-Stil','aero-wedding':'Personalisiert mit euren Namen und Datum','aero-folk-wedding':'Personalisiert mit euren Namen und Datum','koeln':'Altstadt, Deutz und der Rhein','koeln-atlas':'Straßen, Parks und der Dom','london':'City, Westminster und die Themse','london-atlas':'Bezirke, Parks und die Themse','british-isles':'Großbritannien und Irland','mount-fuji':'Fujisan und die fünf Seen, Honshu','lake-como':'Lago di Como, Bellagio, Lombardei','ireland':'Éire · Die Insel Irland'}
DESERT = {'grand-canyon', 'zion', 'bryce-canyon', 'canyonlands'}

COLS = [
 ('mountains', 'Mountains and lakes', 'Berge und Seen',
  'Alpine valleys, volcanoes and lake country, lit low so every ridge throws a shadow.',
  'Alpentäler, Vulkane und Seenlandschaften, flach beleuchtet, damit jeder Grat Schatten wirft.'),
 ('parks', 'US national parks', 'US-Nationalparks',
  'Canyons, granite walls and caldera lakes from USGS elevation data. Printed in the USA.',
  'Canyons, Granitwände und Kraterseen aus USGS-Höhendaten. Gedruckt in den USA.'),
 ('countries', 'Countries', 'Länder',
  'A whole country in relief on a quiet paper ground, with its neighbours left out or faded.',
  'Ein ganzes Land im Relief auf ruhigem Papiergrund, die Nachbarländer weggelassen oder blass.'),
 ('rivers', 'River basins in gold', 'Flusssysteme in Gold',
  'Every stream that drains into one river, drawn in gold on a dark ground.',
  'Jeder Bach, der in einen Fluss mündet, in Gold auf dunklem Grund.'),
 ('cities', 'Cities', 'Städte',
  'Streets, parks and water from OpenStreetMap, as a calm minimal plan or a detailed atlas sheet.',
  'Straßen, Parks und Wasser aus OpenStreetMap, als ruhiger Stadtplan oder als detailliertes Atlasblatt.'),
 ('aero', 'Ærø, the wedding island', 'Ærø, die Hochzeitsinsel',
  'The Danish island where thousands of couples marry each year, as art prints or personalised wedding maps.',
  'Die dänische Insel, auf der jedes Jahr Tausende Paare heiraten, als Kunstdruck oder personalisierte Hochzeitskarte.'),
]
COLMAP = {c[0]: c for c in COLS}
LEAD = {'mountains':'dolomites','parks':'grand-canyon','countries':'iceland','rivers':'rhine','cities':'koeln-atlas','aero':'aero-wedding','printables':'zermatt'}
SERIES = [(k,en,de,den,dde) for k,en,de,den,dde in COLS] + [('printables','Printable files','Druckdateien',
  'Instant downloads of our relief maps, to print at home or at a print shop in any size.',
  'Sofort-Downloads unserer Reliefkarten, zum Selbstdrucken oder für den Copyshop, in jeder Größe.')]
SERMAP = {x[0]: x for x in SERIES}
def members(key):
    return [m for m in MAPS if ('dl' in m['ed'] if key == 'printables' else m['col'] == key)]
def surl(key, lang): return f"/series/{key}/" if lang == 'en' else f"/de/serien/{key}/"


T = {
 'en': dict(lang='en', home='/', maps='Maps', method='How they’re made', other='Deutsch', otherlang='de',
   h1='The shape of the places you love.',
   lede='Shaded-relief map prints made from satellite elevation data and rendered like a plaster model. {n} places, printed in Europe or the USA and sold through our Etsy shop.',
   idx='Every dot is a print. Pick one.', idxr='Equal Earth projection, graticule every 30°',
   prints='prints', print1='print',
   mh='Real terrain, rendered like sculpture.',
   m=[('Real elevation data','Each map starts from satellite and survey elevation models: Copernicus GLO-30 for Europe and Asia, USGS 3DEP for the United States. Rivers, lakes and glaciers come from OpenStreetMap and HydroRIVERS.'),
      ('Lit like a model','The terrain is rendered in Blender with low raking light, so mountains cast real shadows. Colours follow land cover, so forests, rock and snow sit where they are.'),
      ('Printed near you','Orders are printed on demand: European editions by Print Pigeons in Latvia, US editions by a fine-art printer in the USA. You order and pay on Etsy.')],
   flat='These are flat art prints. The 3D look comes from the shading, not from raised paper.',
   crumbs='All maps', buyh='Buy on Etsy', more='More from this series', seeall='See all {n} in this series', series='Series', shipto='Shipping to', eu='Europe', usa='USA',
   away=dict(eu='Ships from Latvia. To the USA it takes 2–3 weeks and costs more to ship.', us='Ships from the USA. To Europe it takes longer and import fees may apply.'),
   foryou='Best for you', wishnav='Wish for a map', contact='Contact', wishcta='Missing the place you love? Tell us and we may map it next.',
   room='On the wall', detail='Up close',
   ed=dict(eu=('Print, made in Europe','Giclée print from Print Pigeons in Latvia, ships within Europe'),
           us=('Print, made in the USA','Fine-art print, printed and shipped in the USA'),
           dl=('Printable file','High-resolution files to print at home or at a print shop'),
           print=('Art print','Order on Etsy')),
   edc=dict(eu=('Personalised print, made in Europe','Add your names and date on Etsy, ships within Europe'),
            us=('Personalised print, made in the USA','Add your names and date on Etsy, ships within the USA')),
   view='View on Etsy', tags=dict(eu='EU print', us='US print', dl='printable', print='print'),
   foot='© 2026 Gaia’s Footprint. Map prints sold through Etsy.', imp='Impressum', dsv='Privacy', ess='Mug & posture trainer', shop='Etsy shop',
   data='Data', title='{t} shaded relief map print'),
 'de': dict(lang='de', home='/de/', maps='Karten', method='So entstehen sie', other='English', otherlang='en',
   h1='Die Form der Orte, die du liebst.',
   lede='Reliefkarten aus Satelliten-Höhendaten, gerendert wie ein Gipsmodell. {n} Orte, gedruckt in Europa oder den USA und verkauft über unseren Etsy-Shop.',
   idx='Jeder Punkt ist ein Druck. Such dir einen aus.', idxr='Equal-Earth-Projektion, Gradnetz alle 30°',
   prints='Drucke', print1='Druck',
   mh='Echtes Gelände, gerendert wie eine Skulptur.',
   m=[('Echte Höhendaten','Jede Karte beginnt mit Höhenmodellen aus Satelliten- und Vermessungsdaten: Copernicus GLO-30 für Europa und Asien, USGS 3DEP für die USA. Flüsse, Seen und Gletscher stammen aus OpenStreetMap und HydroRIVERS.'),
      ('Beleuchtet wie ein Modell','Das Gelände wird in Blender mit flachem Streiflicht gerendert, damit Berge echte Schatten werfen. Die Farben folgen der Landbedeckung: Wald, Fels und Schnee liegen dort, wo sie wirklich sind.'),
      ('Gedruckt in deiner Nähe','Gedruckt wird auf Bestellung: europäische Ausgaben bei Print Pigeons in Lettland, US-Ausgaben bei einer Kunstdruckerei in den USA. Bestellt und bezahlt wird auf Etsy.')],
   flat='Das sind flache Kunstdrucke. Die räumliche Wirkung entsteht durch die Schattierung, nicht durch erhabenes Papier.',
   crumbs='Alle Karten', buyh='Auf Etsy kaufen', more='Mehr aus dieser Serie', seeall='Alle {n} dieser Serie ansehen', series='Serien', shipto='Versand nach', eu='Europa', usa='USA',
   away=dict(eu='Versand aus Lettland. In die USA dauert es 2–3 Wochen und kostet mehr Versand.', us='Versand aus den USA. Nach Europa dauert es länger, und es können Einfuhrabgaben anfallen.'),
   foryou='Passt für dich', wishnav='Karte wünschen', contact='Kontakt', wishcta='Dein Lieblingsort fehlt? Sag es uns, vielleicht kartieren wir ihn als Nächstes.',
   room='An der Wand', detail='Im Detail',
   ed=dict(eu=('Druck aus Europa','Giclée-Druck von Print Pigeons in Lettland, Versand innerhalb Europas'),
           us=('Druck aus den USA','Kunstdruck, gedruckt und versendet in den USA'),
           dl=('Druckdatei','Hochaufgelöste Dateien zum Selbstdrucken oder für den Copyshop'),
           print=('Kunstdruck','Bestellung auf Etsy')),
   edc=dict(eu=('Personalisierter Druck aus Europa','Namen und Datum auf Etsy eintragen, Versand innerhalb Europas'),
            us=('Personalisierter Druck aus den USA','Namen und Datum auf Etsy eintragen, Versand innerhalb der USA')),
   view='Auf Etsy ansehen', tags=dict(eu='Druck EU', us='Druck USA', dl='Datei', print='Druck'),
   foot='© 2026 Gaia’s Footprint. Kartendrucke, verkauft über Etsy.', imp='Impressum', dsv='Datenschutz', ess='Thermobecher & Haltungstrainer', shop='Etsy-Shop',
   data='Daten', title='{t} Reliefkarte als Kunstdruck'),
}

def M(c):
    slug, media, col, t_en, t_de, sub, lat, lon, ed = c
    return dict(slug=slug, col=col, t=dict(en=t_en, de=t_de), sub=sub, lat=lat, lon=lon, ed=ed)
MAPS = [M(c) for c in C]

def wurl(lang): return '/wish/' if lang == 'en' else '/de/wunsch/'
def url(m, lang): return f"/maps/{m['slug']}/" if lang == 'en' else f"/de/karten/{m['slug']}/"
def coord(m):
    la, lo = m['lat'], m['lon']
    return f"{abs(la):.2f}° {'N' if la>=0 else 'S'}, {abs(lo):.2f}° {'E' if lo>=0 else 'W'}"
def wcls(m): return ' class="w"' if (m['col'] in WATER or m['slug'] in WATER_SLUGS) else ''
def img(m, kind, w): return f"/assets/maps/{m['slug']}/{kind}-{w}.webp"

def desc(m, lang):
    t = m['t'][lang]; s, col = m['slug'], m['col']
    if lang == 'en':
        if col == 'mountains': return f"A shaded-relief portrait of {t}, built from 30-metre satellite elevation data and lit like a plaster model, so every ridge and valley reads from across the room."
        if col == 'parks': return f"{t} National Park in shaded relief, built from USGS 3DEP elevation data and lit low from the northwest. Rivers and lakes from OpenStreetMap{'' if s in DESERT else ', land cover from ESA WorldCover'}."
        if col == 'countries': return f"All of {t} in shaded relief on a quiet paper ground, made from Copernicus satellite elevation data."
        if col == 'rivers': return f"Every stream that drains into the {t}, traced in gold from HydroRIVERS data on a dark ground, with the terrain in soft relief beneath."
        if col == 'cities': return f"{m['t']['en'].replace(' city atlas','')} drawn from OpenStreetMap. " + ("A detailed atlas sheet with streets, green space, water and a legend." if 'atlas' in s else "A minimal plan: the street grid, parks and the river, nothing else.")
        if s == 'aero': return "The whole island of Ærø in sculpted relief, with Ærøskøbing, Marstal and Søby, on turquoise water."
        if s == 'aero-folk': return "Ærø as a two-colour folk print, with hand-cut sea rings in the style of a linocut."
        if s == 'aero-wedding': return "The Ærø island relief with your names, wedding date and ceremony place. You add the details when you order on Etsy."
        if s == 'aero-folk-wedding': return "The Ærø folk print in red and blue with your names, wedding date and ceremony place. You add the details when you order on Etsy."
    else:
        if col == 'mountains': return f"{t} als Reliefkarte, aus Satelliten-Höhendaten mit 30 Metern Auflösung und beleuchtet wie ein Gipsmodell, damit jeder Grat und jedes Tal auch aus der Entfernung lesbar ist."
        if col == 'parks': return f"Der {t} National Park als Reliefkarte, aus USGS-3DEP-Höhendaten und flach aus Nordwesten beleuchtet. Flüsse und Seen aus OpenStreetMap{'' if s in DESERT else ', Landbedeckung aus ESA WorldCover'}."
        if col == 'countries': return f"{t} als Ganzes im Relief auf ruhigem Papiergrund, aus Copernicus-Satelliten-Höhendaten."
        if col == 'rivers': return f"{t}: jeder Bach des ganzen Einzugsgebiets, in Gold nachgezeichnet aus HydroRIVERS-Daten auf dunklem Grund, darunter das Gelände in sanftem Relief."
        if col == 'cities': return f"Köln aus OpenStreetMap-Daten. ".replace('Köln', m['t']['de'].replace(' Stadtatlas','')) + ("Ein detailliertes Atlasblatt mit Straßen, Grünflächen, Wasser und Legende." if 'atlas' in s else "Ein reduzierter Stadtplan: Straßennetz, Parks und Fluss, sonst nichts.")
        if s == 'aero': return "Die ganze Insel Ærø im modellierten Relief, mit Ærøskøbing, Marstal und Søby, auf türkisem Wasser."
        if s == 'aero-folk': return "Ærø als zweifarbiger Folk-Druck, mit handgeschnittenen Wasserringen im Stil eines Linolschnitts."
        if s == 'aero-wedding': return "Das Inselrelief von Ærø mit euren Namen, dem Hochzeitsdatum und dem Ort der Trauung. Die Angaben trägst du bei der Bestellung auf Etsy ein."
        if s == 'aero-folk-wedding': return "Der Ærø-Folk-Druck in Rot und Blau mit euren Namen, dem Hochzeitsdatum und dem Ort der Trauung. Die Angaben trägst du bei der Bestellung auf Etsy ein."

def credits(m):
    col, s = m['col'], m['slug']
    if col == 'parks': return 'USGS 3DEP elevation' + ('' if s in DESERT else ', ESA WorldCover') + ', © OpenStreetMap contributors'
    if col == 'rivers': return 'HydroRIVERS / HydroSHEDS, Copernicus GLO-30 (ESA)'
    if col == 'cities': return '© OpenStreetMap contributors'
    return 'Copernicus GLO-30 (ESA), ESA WorldCover, © OpenStreetMap contributors'

def head(lang, title, desc_, path, alt_path, ogimg=None, extra=''):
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
<meta name="theme-color" content="#ECEEE8">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Gaia’s Footprint">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc_)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}{og}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/assets/fonts/spectral-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
<script src="/assets/site.js" defer></script>
{extra}</head>
<body>
<a class="skip" href="#main">{'Skip to content' if lang=='en' else 'Zum Inhalt'}</a>
<div class="offer" hidden><div class="wrap"><a href="https://www.etsy.com/shop/Gaiasfootprint"></a></div></div>
<div class="wrap">
<header class="top">
  <a class="mark" href="{L['home']}"><img src="/assets/logo-ink.png" width="107" height="52" alt="Gaia’s Footprint"><span>{'map prints' if lang=='en' else 'Kartendrucke'}</span></a>
  <nav class="nav" aria-label="{'Main' if lang=='en' else 'Hauptmenü'}">
    <a href="{L['home']}#maps">{L['series']}</a>
    <a href="{L['home']}#method">{L['method']}</a>
    <a href="{wurl(lang)}">{L['wishnav']}</a>
    <a href="https://www.etsy.com/shop/Gaiasfootprint">{L['shop']}</a>
    <a href="{alt_path}" hreflang="{L['otherlang']}" lang="{L['otherlang']}">{L['other']}</a>
  </nav>
  <div class="region" role="group" aria-label="{L['shipto']}"><span>{L['shipto']}</span><button type="button" data-r="eu" aria-pressed="false">{L['eu']}</button><button type="button" data-r="us" aria-pressed="false">{L['usa']}</button></div>
</header>
"""

def foot(lang):
    L = T[lang]
    return f"""<footer class="foot">
  <span>{L['foot']}</span>
  <nav>
    <a href="/impressum/">{L['imp']}</a>
    <a href="/datenschutz/">{L['dsv']}</a>
    <a href="/essentials/">{L['ess']}</a>
    <a href="{wurl(lang)}">{L['contact']}</a>
  </nav>
</footer>
</div>
</body>
</html>
"""

def card(m, lang):
    L = T[lang]; w, h = DIMS[m['slug']]
    th = round(480 * h / w)
    eds = [k for k in ('eu','us','dl','print') if k in m['ed']]
    tags = ''.join(f'<i data-ed="{k}">{L["tags"][k]}</i>' for k in eds)
    aero = 'aero' if m['col'] == 'aero' else ''
    return f"""<a class="card" href="{url(m, lang)}" data-eds="{' '.join(eds)}" data-scope="{aero}">
  <div class="frame"><img src="{img(m,'poster',480)}" srcset="{img(m,'poster',480)} 480w, {img(m,'poster',960)} 960w" sizes="(max-width:520px) 45vw, 15rem" width="480" height="{th}" alt="{E(m['t'][lang])} {'map print' if lang=='en' else 'Kartendruck'}" loading="lazy" decoding="async"></div>
  <h3{wcls(m)}>{E(m['t'][lang])}</h3>
  <div class="meta"><span>{coord(m)}</span><span class="eds">{tags}</span><span class="sale"></span></div>
</a>"""

def worldsvg(lang):
    W, H = WORLD['W'], WORLD['H']
    pts = []
    for p in WORLD['pts']:
        m = next(x for x in MAPS if x['slug'] == p['slug'])
        t = m['t'][lang]
        pts.append(f'<a class="pt" href="{url(m, lang)}" data-t="{E(t)}" data-c="{coord(m)}" aria-label="{E(t)}"><circle cx="{p["x"]}" cy="{p["y"]}" r="4.6"/></a>')
    return f"""<svg viewBox="0 0 {W} {H}" role="group" aria-label="{'Locator map of all prints' if lang=='en' else 'Übersichtskarte aller Drucke'}">
<path class="grat" d="{WORLD['grat']}"/>
<path class="land" d="{WORLD['land']}"/>
{''.join(pts)}
</svg><div class="tip" aria-hidden="true"></div>"""

TIPJS = """<script>
(()=>{const b=document.querySelector('.index');if(!b)return;const tip=b.querySelector('.tip');
function show(a){const r=a.querySelector('circle').getBoundingClientRect(),o=b.getBoundingClientRect();
tip.innerHTML=a.dataset.t+'<small>'+a.dataset.c+'</small>';tip.style.left=(r.left+r.width/2-o.left)+'px';tip.style.top=(r.top-o.top)+'px';tip.classList.add('show');a.classList.add('on')}
function hide(a){tip.classList.remove('show');a.classList.remove('on')}
b.querySelectorAll('.pt').forEach(a=>{a.addEventListener('mouseenter',()=>show(a));a.addEventListener('mouseleave',()=>hide(a));a.addEventListener('focus',()=>show(a));a.addEventListener('blur',()=>hide(a))});})();
</script>"""

def home(lang):
    L = T[lang]; other = T[L['otherlang']]['home']
    n = len(MAPS)
    title = "Gaia’s Footprint · Shaded relief map prints" if lang == 'en' else "Gaia’s Footprint · Reliefkarten als Kunstdruck"
    d = L['lede'].format(n=n)
    out = [head(lang, title, d, L['home'], other)]
    out.append(f"""<main id="main">
<section class="hero">
  <h1>{L['h1']}</h1>
  <p>{d}</p>
  <figure class="index" style="margin-left:0;margin-right:0">{worldsvg(lang)}
    <figcaption class="index-note"><span>{L['idx']}</span><span>{L['idxr']}</span></figcaption>
  </figure>
</section>
<nav class="legend" id="maps" aria-label="{'Collections' if lang=='en' else 'Sammlungen'}">""")
    for key, en, de, _, _ in COLS:
        k = sum(1 for m in MAPS if m['col'] == key)
        out.append(f'<a href="#{key}"><b>{en if lang=="en" else de}</b><span>{k} {L["prints"] if k!=1 else L["print1"]}</span></a>')
    out.append('</nav>')
    for key, en, de, den, dde in COLS:
        out.append(f"""<section class="col" id="{key}" aria-labelledby="h-{key}">
  <div class="col-head"><h2 id="h-{key}">{en if lang=='en' else de}</h2><p>{den if lang=='en' else dde}</p></div>
  <div class="grid">""")
        out += [card(m, lang) for m in MAPS if m['col'] == key]
        out.append('</div></section>')
    out.append(f'<div class="wish-cta"><p>{L["wishcta"]}</p><a href="{wurl(lang)}">{L["wishnav"]}</a></div>')
    out.append(f"""<section class="method" id="method" aria-labelledby="h-method">
  <h2 id="h-method">{L['mh']}</h2>
  <div class="cols">""")
    for h, p in L['m']:
        out.append(f'<div><h3>{h}</h3><p>{p}</p></div>')
    out.append(f"""</div>
  <p class="flat">{L['flat']}</p>
</section>
</main>
{TIPJS}""")
    out.append(foot(lang))
    return ''.join(out)

def mappage(m, lang):
    L = T[lang]; t = m['t'][lang]; s = m['slug']
    colname = COLMAP[m['col']][1 if lang == 'en' else 2]
    d = desc(m, lang)
    title = f"{L['title'].format(t=t)} | Gaia’s Footprint"
    w, h = DIMS[s]
    ld = {"@context": "https://schema.org", "@type": "VisualArtwork", "name": t, "description": d,
          "image": SITE + img(m, 'poster', 1500), "artform": "Print", "artMedium": "Giclée print",
          "creator": {"@type": "Organization", "name": "Gaia’s Footprint", "url": SITE + "/"},
          "url": SITE + url(m, lang)}
    out = [head(lang, title, d, url(m, lang), url(m, L['otherlang']), img(m, 'poster', 960),
                f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n')]
    out.append(f"""<main id="main">
<p class="crumbs"><a href="{surl(m['col'], lang)}">{colname}</a></p>
<div class="sheet">
  <div class="plate"><img src="{img(m,'poster',960)}" srcset="{img(m,'poster',960)} 960w, {img(m,'poster',1500)} 1500w" sizes="(max-width:860px) 92vw, 50vw" width="960" height="{round(960*h/w)}" alt="{E(t)} {'map print' if lang=='en' else 'Kartendruck'}"></div>
  <div class="about">
    <h1{wcls(m)}>{E(t)}</h1>
    <p class="sub">{E(SUB_DE.get(s, m['sub']) if lang=='de' else m['sub'])}</p>
    <p class="coord">{coord(m)}</p>
    <p class="desc">{E(d)}</p>
    <p class="sale-note" data-scope="{'aero' if m['col']=='aero' else ''}"></p>
    <ul class="buy" aria-label="{L['buyh']}">""")
    custom = m['ed'].get('custom')
    for k in ('eu', 'us', 'dl', 'print'):
        if k not in m['ed']: continue
        lab, sm = (L['edc'] if custom and k in ('eu','us') else L['ed'])[k]
        away = f'<em class="away">{L["away"][k]}</em>' if k in ('eu','us') else ''
        out.append(f'<li data-ed="{k}"><a href="https://www.etsy.com/listing/{m["ed"][k]}"><b>{lab}<span class="mine">{L["foryou"]}</span></b><small>{sm}</small><span class="go">{L["view"]}</span></a>{away}</li>')
    out.append(f"""</ul>
    <p class="note">{L['flat']}</p>
    <p class="data">{L['data']}: {credits(m)}</p>
  </div>
</div>
<div class="views">
  <figure><img src="{img(m,'room',1400)}" alt="{E(t)} {'print framed on a wall' if lang=='en' else 'Druck gerahmt an der Wand'}" loading="lazy" decoding="async"><figcaption>{L['room']}</figcaption></figure>
  <figure><img src="{img(m,'detail',1200)}" alt="{E(t)} {'detail' if lang=='en' else 'Ausschnitt'}" loading="lazy" decoding="async"><figcaption>{L['detail']}</figcaption></figure>
</div>
<section class="more"><h2><a href="{surl(m['col'], lang)}">{L['more']}</a></h2><div class="grid">""")
    sib = [x for x in MAPS if x['col'] == m['col'] and x['slug'] != s][:4]
    out += [card(x, lang) for x in sib]
    out.append('</div></section></main>')
    out.append(foot(lang))
    return ''.join(out)

def textpage(lang, path, alt, title, body):
    return head(lang, f"{title} | Gaia’s Footprint", title, path, alt) + f'<main id="main" class="text"><h1>{title}</h1>{body}</main>' + foot(lang)

def impressum():
    addr = ADDRESS or '<!-- ADDRESS MISSING: postal address required by § 5 DDG -->'
    body = f"""<h2>Angaben gemäß § 5 DDG</h2>
<p>{OWNER}<br>Gaia’s Footprint (Einzelunternehmen)<br>{addr}</p>
<h2>Kontakt</h2><p>E-Mail: {EMAIL.replace('@', '&#64;')}<br>Oder über das <a href="/de/wunsch/">Kontaktformular</a>.</p>
<h2>Verkauf</h2><p>Diese Website stellt unsere Kartendrucke vor. Bestellungen, Zahlungen, Versand und Widerruf laufen über Etsy (etsy.com/shop/Gaiasfootprint); dort gelten die Angaben des jeweiligen Angebots. Thermobecher und Haltungstrainer werden über Amazon.de verkauft.</p>
<h2>Kartendaten</h2><p>Enthält modifizierte Copernicus-Daten (ESA), USGS-3DEP-Daten, ESA WorldCover, HydroSHEDS/HydroRIVERS sowie Daten © OpenStreetMap-Mitwirkende (ODbL).</p>"""
    return textpage('de', '/impressum/', '/impressum/', 'Impressum', body)

def datenschutz():
    body = f"""<h2>Verantwortlicher</h2><p>{OWNER}, Gaia’s Footprint, E-Mail: {EMAIL.replace('@', '&#64;')}{(', ' + ADDRESS.replace('<br>', ', ')) if ADDRESS else ''}</p>
<h2>Hosting</h2><p>Diese Website wird über GitHub Pages (GitHub Inc., USA) bereitgestellt. Beim Aufruf verarbeitet GitHub technisch notwendige Daten wie IP-Adresse, Zeitpunkt und angefragte Seite, um die Website auszuliefern und vor Missbrauch zu schützen (Art. 6 Abs. 1 lit. f DSGVO). Details: GitHub Privacy Statement.</p>
<h2>Keine Cookies, kein Tracking</h2><p>Die Kartenseiten setzen keine Cookies und verwenden keine Analyse- oder Werbedienste. Die Schriften werden von dieser Domain geladen, nicht von Drittanbietern.</p>
<h2>Links zu Etsy und Amazon</h2><p>Wenn du einem Link zu Etsy oder Amazon folgst, gelten dort die Datenschutzbestimmungen des jeweiligen Anbieters. Erst ab diesem Klick werden Daten an diese Anbieter übertragen.</p>
<h2>Kontakt- und Wunschformular</h2><p>Das Formular sendet nichts an unseren Server. Es öffnet dein eigenes E-Mail-Programm mit einer vorbereiteten Nachricht an uns; erst wenn du dort auf Senden drückst, erhalten wir deine Angaben. Wir verwenden sie nur, um deine Anfrage oder deinen Kartenwunsch zu bearbeiten, und löschen sie, wenn sie dafür nicht mehr gebraucht werden (Art. 6 Abs. 1 lit. b und f DSGVO).</p>
<h2>Deine Rechte</h2><p>Du hast das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Datenübertragbarkeit und Widerspruch sowie das Recht, dich bei einer Datenschutz-Aufsichtsbehörde zu beschweren.</p>"""
    return textpage('de', '/datenschutz/', '/datenschutz/', 'Datenschutzerklärung', body)

def write(path, s):
    p = os.path.join(ROOT, path.lstrip('/'))
    if p.endswith('/'): p += 'index.html'
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w').write(s)

def main():
    for lang in ('en', 'de'):
        write(T[lang]['home'], home(lang))
        for m in MAPS: write(url(m, lang), mappage(m, lang))
    write('/impressum/', impressum()); write('/datenschutz/', datenschutz())
    urls = ['/', '/de/'] + [url(m, l) for m in MAPS for l in ('en', 'de')] + ['/wish/', '/de/wunsch/', '/essentials/', '/impressum/', '/datenschutz/', '/merchant-tools.html']
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{SITE}{u}</loc></url>\n' for u in urls) + '</urlset>\n'
    write('/sitemap.xml', sm)
    if not ADDRESS: print('WARNING: Impressum has no postal address yet')
    print(f'built {len(MAPS)} maps x 2 languages')

def home(lang):
    L = T[lang]; other = T[L['otherlang']]['home']
    n = len(MAPS)
    title = "Gaia’s Footprint · Shaded relief map prints" if lang == 'en' else "Gaia’s Footprint · Reliefkarten als Kunstdruck"
    d = L['lede'].format(n=n)
    out = [head(lang, title, d, L['home'], other)]
    out.append(f"""<main id="main">
<section class="hero">
  <h1>{L['h1']}</h1>
  <p>{d}</p>
  <figure class="index" style="margin-left:0;margin-right:0">{worldsvg(lang)}
    <figcaption class="index-note"><span>{L['idx']}</span><span>{L['idxr']}</span></figcaption>
  </figure>
</section>
<nav class="legend" id="maps" aria-label="{L['series']}">""")
    for key, en, de, _, _ in SERIES:
        k = len(members(key))
        out.append(f'<a href="#{key}"><b>{en if lang=="en" else de}</b><span>{k} {L["prints"] if k!=1 else L["print1"]}</span></a>')
    out.append('</nav>')
    for i, (key, en, de, den, dde) in enumerate(SERIES):
        ms = members(key); lead = next(x for x in MAPS if x['slug'] == LEAD[key])
        name = en if lang == 'en' else de
        out.append(f"""<section class="series{' flip' if i % 2 else ''}" id="{key}" aria-labelledby="h-{key}">
  <a class="series-plate" href="{surl(key, lang)}">
    <img src="{img(lead,'detail',1200)}" alt="" loading="lazy" decoding="async">
  </a>
  <div class="series-text">
    <h2 id="h-{key}"><a href="{surl(key, lang)}">{name}</a></h2>
    <p>{den if lang=='en' else dde}</p>
    <a class="seeall" href="{surl(key, lang)}">{L['seeall'].format(n=len(ms))}</a>
  </div>
  <div class="grid strip">""")
        out += [card(m, lang) for m in ms[:4]]
        out.append('</div></section>')
    out.append(f'<div class="wish-cta"><p>{L["wishcta"]}</p><a href="{wurl(lang)}">{L["wishnav"]}</a></div>')
    out.append(f"""<section class="method" id="method" aria-labelledby="h-method">
  <h2 id="h-method">{L['mh']}</h2>
  <div class="cols">""")
    for h, p in L['m']:
        out.append(f'<div><h3>{h}</h3><p>{p}</p></div>')
    out.append(f"""</div>
  <p class="flat">{L['flat']}</p>
</section>
</main>""")
    out.append(foot(lang))
    return ''.join(out)

def seriespage(key, lang):
    L = T[lang]; _, en, de, den, dde = SERMAP[key]
    name = en if lang == 'en' else de; d = den if lang == 'en' else dde
    ms = members(key); lead = next(x for x in MAPS if x['slug'] == LEAD[key])
    out = [head(lang, f"{name} | Gaia’s Footprint", d, surl(key, lang), surl(key, L['otherlang']), img(lead, 'poster', 960))]
    out.append(f"""<main id="main">
<p class="crumbs"><a href="{L['home']}#maps">{L['series']}</a></p>
<header class="series-head">
  <div><h1>{name}</h1><p>{d}</p><p class="count">{len(ms)} {L['prints']}</p></div>
  <img src="{img(lead,'room',1400)}" alt="" decoding="async">
</header>
<div class="grid">""")
    out += [card(m, lang) for m in ms]
    out.append('</div></main>')
    out.append(foot(lang))
    return ''.join(out)

WISH = {
 'en': dict(title='Wish for a map', h1='Which place should we map next?',
   lede='Tell us a mountain, island, river, city or park you love. Every wish is read, and the places asked for most often become the next prints. You can also use this form for any other question.',
   kind='What is it about?', kinds=[('wish','A map wish'),('question','A question about an order or a print')],
   place='Place', placeh='e.g. Lofoten, Lake Tahoe, the Elbe', style='Which style?', styles=[('relief','Shaded relief'),('river','Gold river basin'),('country','Whole country'),('city','City plan'),('any','Not sure')],
   ship='Where would it ship to?', ships=[('eu','Europe'),('us','USA'),('other','Somewhere else')],
   msg='Anything else?', msgh='Why this place, a size you have in mind, your order number…', name='Your name (optional)',
   send='Open email to send', note='This opens your email app with the message filled in. Nothing is sent until you press send there.',
   done='Your email app should have opened. If it didn’t, copy the text below into an email to us:', subj='Map wish', subjq='Question'),
 'de': dict(title='Karte wünschen', h1='Welchen Ort sollen wir als Nächstes kartieren?',
   lede='Nenn uns einen Berg, eine Insel, einen Fluss, eine Stadt oder einen Park, den du liebst. Wir lesen jeden Wunsch, und die meistgewünschten Orte werden die nächsten Drucke. Für alle anderen Fragen kannst du dasselbe Formular nutzen.',
   kind='Worum geht es?', kinds=[('wish','Ein Kartenwunsch'),('question','Eine Frage zu einer Bestellung oder einem Druck')],
   place='Ort', placeh='z. B. Lofoten, Bodensee, die Elbe', style='Welcher Stil?', styles=[('relief','Relief'),('river','Flusssystem in Gold'),('country','Ganzes Land'),('city','Stadtplan'),('any','Weiß ich noch nicht')],
   ship='Wohin würde geliefert?', ships=[('eu','Europa'),('us','USA'),('other','Anderswohin')],
   msg='Noch etwas?', msgh='Warum dieser Ort, eine Wunschgröße, deine Bestellnummer …', name='Dein Name (optional)',
   send='E-Mail zum Senden öffnen', note='Das öffnet dein E-Mail-Programm mit der fertigen Nachricht. Gesendet wird erst, wenn du dort auf Senden drückst.',
   done='Dein E-Mail-Programm sollte sich geöffnet haben. Falls nicht, kopiere den Text unten in eine E-Mail an uns:', subj='Kartenwunsch', subjq='Frage'),
}
def wishpage(lang):
    W = WISH[lang]; L = T[lang]
    radios = lambda name, opts, first: ''.join(f'<label class="opt"><input type="radio" name="{name}" value="{v}"{" checked" if i==0 and first else ""}> {t}</label>' for i,(v,t) in enumerate(opts))
    body = f"""<main id="main" class="text wish">
<h1>{W['h1']}</h1><p class="lede">{W['lede']}</p>
<form id="wish" data-subj="{W['subj']}" data-subjq="{W['subjq']}" novalidate>
  <fieldset><legend>{W['kind']}</legend>{radios('kind', W['kinds'], True)}</fieldset>
  <label class="field" data-for="wish">{W['place']}<input name="place" autocomplete="off" placeholder="{W['placeh']}"></label>
  <fieldset data-for="wish"><legend>{W['style']}</legend>{radios('style', W['styles'], False)}</fieldset>
  <fieldset><legend>{W['ship']}</legend>{radios('ship', W['ships'], False)}</fieldset>
  <label class="field">{W['msg']}<textarea name="msg" rows="4" placeholder="{W['msgh']}"></textarea></label>
  <label class="field">{W['name']}<input name="name" autocomplete="name"></label>
  <button type="submit">{W['send']}</button>
  <p class="hint">{W['note']}</p>
  <div class="done" hidden><p>{W['done']}</p><pre></pre></div>
</form>
</main>"""
    return head(lang, f"{W['title']} | Gaia’s Footprint", W['lede'], wurl(lang), wurl(L['otherlang'])) + body + foot(lang)

def sitejs():
    offers = [dict(start=o['start'], end=o['end'], scope=o['scope'], pct=o['pct'], en=o['en'], de=o['de']) for o in OFFERS]
    return """(()=>{
const OFFERS=%s;
const lang=document.documentElement.lang==='de'?'de':'en';
const now=Date.now();
const offer=OFFERS.find(o=>now>=Date.parse(o.start)&&now<Date.parse(o.end));
if(offer){
  const bar=document.querySelector('.offer');
  if(bar){bar.querySelector('a').textContent=offer[lang];bar.hidden=false}
  document.querySelectorAll('.card').forEach(c=>{if(offer.scope==='all'||c.dataset.scope!=='aero'){c.querySelector('.sale').textContent='−'+offer.pct+'%% '+(lang==='de'?'im Angebot':'on sale')}});
  const n=document.querySelector('.sale-note');
  if(n&&(offer.scope==='all'||n.dataset.scope!=='aero')){n.textContent=offer[lang];n.classList.add('on')}
}
/* region: which edition ships close to the visitor */
let region=null;
try{region=localStorage.getItem('gf-region')}catch(e){}
if(!region){const tz=(Intl.DateTimeFormat().resolvedOptions().timeZone||'');region=tz.startsWith('America/')?'us':tz.startsWith('Europe/')?'eu':null}
function apply(r){
  region=r;document.documentElement.dataset.region=r||'';
  document.querySelectorAll('.region button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.r===r)));
  const buy=document.querySelector('.buy');
  if(buy){
    const rows=[...buy.children];
    rows.forEach(li=>li.classList.toggle('is-mine',li.dataset.ed===r));
    rows.forEach(li=>li.classList.toggle('is-away',!!r&&(li.dataset.ed==='eu'||li.dataset.ed==='us')&&li.dataset.ed!==r&&rows.some(x=>x.dataset.ed===r)));
    rows.forEach(li=>li.classList.toggle('is-only',!!r&&(li.dataset.ed==='eu'||li.dataset.ed==='us')&&li.dataset.ed!==r&&!rows.some(x=>x.dataset.ed===r)));
    const mine=rows.find(li=>li.dataset.ed===r); if(mine)buy.prepend(mine);
  }
}
document.querySelectorAll('.region button').forEach(b=>b.addEventListener('click',()=>{try{localStorage.setItem('gf-region',b.dataset.r)}catch(e){};apply(b.dataset.r)}));
apply(region);
/* wish form: opens the visitor's mail app; the address is assembled here, not written in the page */
const f=document.getElementById('wish');
if(f){
  const sync=()=>{const w=f.kind.value==='wish';f.querySelectorAll('[data-for=wish]').forEach(e=>e.hidden=!w)};
  f.querySelectorAll('input[name=kind]').forEach(r=>r.addEventListener('change',sync));sync();
  if(region){const r=f.querySelector('input[name=ship][value='+region+']');if(r)r.checked=true}
  f.addEventListener('submit',e=>{e.preventDefault();
    const val=n=>{const el=f.querySelector('input[name='+n+']:checked');return el?el.parentNode.textContent.trim():''};
    const w=f.kind.value==='wish', place=f.place.value.trim();
    const lines=[w?(place?f.querySelector('[name=place]').closest('label').firstChild.textContent.trim()+': '+place:''):'',w&&val('style')?val('style'):'',val('ship'),'',f.msg.value.trim(),'',f.name.value.trim()].filter((x,i,a)=>x!==''||(i>0&&a[i-1]!==''));
    const subj=(w?f.dataset.subj:f.dataset.subjq)+(w&&place?': '+place:'');
    const to=['info','gaiasfootprint.com'].join(String.fromCharCode(64));
    f.querySelector('.done pre').textContent=subj+'\\n\\n'+lines.join('\\n');f.querySelector('.done').hidden=false;
    location.href='mailto:'+to+'?subject='+encodeURIComponent(subj)+'&body='+encodeURIComponent(lines.join('\\n'));
  });
}
/* locator map tooltips */
const box=document.querySelector('.index');
if(box){const tip=box.querySelector('.tip');
 const show=a=>{const r=a.querySelector('circle').getBoundingClientRect(),o=box.getBoundingClientRect();tip.innerHTML=a.dataset.t+'<small>'+a.dataset.c+'</small>';tip.style.left=(r.left+r.width/2-o.left)+'px';tip.style.top=(r.top-o.top)+'px';tip.classList.add('show');a.classList.add('on')};
 const hide=a=>{tip.classList.remove('show');a.classList.remove('on')};
 box.querySelectorAll('.pt').forEach(a=>{a.addEventListener('mouseenter',()=>show(a));a.addEventListener('mouseleave',()=>hide(a));a.addEventListener('focus',()=>show(a));a.addEventListener('blur',()=>hide(a))});}
})();
""" % json.dumps(offers, ensure_ascii=False)

def main():
    for lang in ('en', 'de'):
        write(T[lang]['home'], home(lang))
        for m in MAPS: write(url(m, lang), mappage(m, lang))
        for key, *_ in SERIES: write(surl(key, lang), seriespage(key, lang))
    write('/impressum/', impressum()); write('/datenschutz/', datenschutz())
    write('/assets/site.js', sitejs())
    for lang in ('en','de'): write(wurl(lang), wishpage(lang))
    urls = ['/', '/de/'] + [surl(k, l) for k, *_ in SERIES for l in ('en', 'de')] + [url(m, l) for m in MAPS for l in ('en', 'de')] + ['/wish/', '/de/wunsch/', '/essentials/', '/impressum/', '/datenschutz/', '/merchant-tools.html']
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{SITE}{u}</loc></url>\n' for u in urls) + '</urlset>\n'
    write('/sitemap.xml', sm)
    if not ADDRESS: print('WARNING: Impressum has no postal address yet')
    print(f'built {len(MAPS)} maps, {len(SERIES)} series x 2 languages')

if __name__ == '__main__': main()
