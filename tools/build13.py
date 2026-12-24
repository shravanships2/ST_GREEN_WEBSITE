"""Builds the page (site/index.html) from the parts in src/ and the script blocks in src13/.
Since Draft 13 nothing comes from the Draft 10 page any more: every section is in the same look."""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(__file__))
import figs

SITE = '/home/claude/work/site/'
SRC = SITE + 'src/'
JS = SITE + 'src13/'
read = lambda p: open(p, encoding='utf-8').read()

# ---- logo: ST Green's own outlines (from the brand's ID card and visiting card), as one reusable symbol
logo = json.load(open('/home/claude/work/logo/s7.json'))
vb = ' '.join(str(float(x)).rstrip('0').rstrip('.') for x in logo['viewBox'].split())
sym = '<symbol id="s7" viewBox="%s"><circle class="l3" cx="231.35" cy="-118" r="40"/>' % vb
for i, p in enumerate(logo['paths']):
    sym += '<path class="%s" d="%s"%s/>' % ('l1' if i == 0 else 'l2', p['d'], (' transform="%s"' % p['transform']) if p.get('transform') else '')
sym += '</symbol>'
box = '0 0 ' + ' '.join(vb.split()[2:])              # the symbol is drawn from 0,0 into a box of its own size

svg = lambda w, sw, d: '<svg width="%d" height="%d" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="%s"/></svg>' % (w, w, sw, d)
ICON = {
    'ICON_PHONE': svg(18, 2, 'M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2'),
    'ICON_DOWN': svg(16, 2, 'M12 5v14M6 13l6 6 6-6'),
    'ICON_RIGHT': svg(20, 1.8, 'M5 12h14M13 6l6 6-6 6'),
    'ICON_LEFT': svg(20, 1.8, 'M19 12H5M11 6l-6 6 6 6'),
    'ICON_X': svg(20, 1.8, 'M6 6l12 12M18 6L6 18'),
}


def fill(html, more=None):
    for k, v in dict(ICON, LOGO_BOX=box, **(more or {})).items(): html = html.replace('{{%s}}' % k, v)
    assert '{{' not in html, re.findall(r'\{\{\w+\}\}', html)
    return html.rstrip()


top = fill(read(SRC + 'top.html'), {'LOGO_SYMBOL': sym, 'EDGE_SVG': read(SRC + 'edge.svg').rstrip()})
calc_html = fill(read(SRC + 'calc.html'))

# the design software section: the day's frames, and the roof plan drawn from the same sizes as the 3D model
TIMES = ['0900', '0930', '1000', '1030', '1100', '1130', '1200', '1230', '1300', '1330', '1400', '1430', '1500']
frames = '\n'.join('              <img class="fr%s" src="img/sun-%s.webp" width="1000" height="750" alt="%s" loading="lazy" decoding="async">' % (
    ' rest' if t == '1200' else '', t, 'The roof with its panels on 21 December, shadows moving from morning to afternoon' if t == '0900' else '') for t in TIMES)
G = json.load(open('/home/claude/work/render/h2/plan.json'))


def plan_svg(G):
    k = 1 / 40.0; LX, LY, PT = G['LX'], G['LY'], G['PT']
    X = lambda x: round(38 + (x + LX + PT) * k, 1); Y = lambda y: round(40 + (LY + PT - y) * k, 1)
    def rect(cls, x0, y0, x1, y1): return '<rect class="%s" x="%s" y="%s" width="%s" height="%s"/>' % (cls, X(x0), Y(y1), round((x1 - x0) * k, 1), round((y1 - y0) * k, 1))
    o = ['<svg class="plan" viewBox="0 0 400 330" role="img" aria-label="Plan of the sample roof, 12,000 by 9,000 mm, with ten panels in its north-east part">']
    o.append('<rect x="%s" y="%s" width="%s" height="%s" fill="#D6D1C2"/>' % (X(-LX - PT), Y(LY + PT), round(2 * (LX + PT) * k, 1), round(2 * (LY + PT) * k, 1)))
    o.append('<rect x="%s" y="%s" width="%s" height="%s" fill="#F7F4EC"/>' % (X(-LX), Y(LY), round(2 * LX * k, 1), round(2 * LY * k, 1)))
    o.append(rect('wall', -LX - PT, -LY - PT, LX + PT, LY + PT)); o.append(rect('thin', -LX, -LY, LX, LY))
    o.append(rect('room', -LX - PT, -LY - PT, -LX + G['MW'], -LY + G['MD']))
    o.append('<circle class="thin" cx="%s" cy="%s" r="%s"/>' % (X(G['tank'][0]), Y(G['tank'][1]), round(G['tank'][2] * k, 1)))
    for r in G['panels']: o.append(rect('pv', r[0], r[1], r[2], r[3]))
    yb = Y(-LY - PT) + 22; xr = X(LX + PT) + 22
    o.append('<path class="dimn" d="M%s %sH%sM%s %sv8M%s %sv8"/>' % (X(-LX), yb, X(LX), X(-LX), yb - 4, X(LX), yb - 4))
    o.append('<text x="%s" y="%s" text-anchor="middle">12,000</text>' % (X(0), yb + 16))
    o.append('<path class="dimn" d="M%s %sV%sM%s %sh8M%s %sh8"/>' % (xr, Y(LY), Y(-LY), xr - 4, Y(LY), xr - 4, Y(-LY)))
    o.append('<text x="%s" y="%s" text-anchor="middle" transform="rotate(90 %s %s)">9,000</text>' % (xr + 14, Y(0), xr + 14, Y(0)))
    o.append('<path class="dimn" d="M18 62V30M18 30l-5 9M18 30l5 9"/><text x="18" y="24" text-anchor="middle">N</text>')
    o.append('</svg>')
    return ''.join(o)


app_html = fill(read(SRC + 'app.html'), {'FRAMES': frames, 'PLAN_SVG': plan_svg(G)})

# our work: one card per client; the picture is a sample until the site photo replaces it
CLIENTS = [('Spandan Hospital', 'Hospital'), ('Symbiosis School', 'School'), ('RCS College', 'College'), ('KM Public School', 'School'), ('SB Public School', 'School'), ('Royal Public School', 'School')]
N = len(CLIENTS)
cards = '\n'.join(
    '        <li class="gl-card%s" aria-roledescription="slide" aria-label="%d of %d: %s, %s"><figure>'
    '<div class="gl-ph sample"><img src="img/client-%d.webp" width="480" height="480" alt="Sample image for %s; the site photo will replace it" loading="lazy" decoding="async" draggable="false"><span>Sample image</span></div>'
    '<figcaption><span class="n">%02d</span><strong>%s</strong><span class="k">%s</span><i class="ln"><b></b></i></figcaption></figure></li>'
    % (' on' if i == 0 else '', i + 1, N, c[0], c[1].lower(), i, c[0], i + 1, c[0], c[1]) for i, c in enumerate(CLIENTS))
rail = '\n'.join('        <li><i><b></b></i></li>' for _ in CLIENTS)
work_html = fill(read(SRC + 'work.html'), {'CARDS': cards, 'RAIL': rail, 'COUNT': '%02d' % N, 'N': str(N)})

book_html = fill(read(SRC + 'book.html'))
footer_html = fill(read(SRC + 'footer.html'))
pop_html = fill(read(SRC + 'pop.html'), {'DOCK': fill(read(SRC + 'dock.html'))})

# ---- script: the blocks of src13/, in page order
ORDER = ['head', 'fig', 'form', 'popup', 'calc', 'hours', 'gallery', 'chrome', 'safe', 'hot', 'smooth', 'motion', 'enter', 'tail']
js = ''.join(read(JS + '_%s.js' % n) for n in ORDER).rstrip('\n') + '\n})();'
F = figs.build()
assert js.count('{{FIG}}') == 1
js = js.replace('{{FIG}}', figs.js(F))
for gone in ('mbar', 'pillW', 'PH.', 'howto', 'confetti'):
    assert gone not in js, gone

css = read(SRC + 'base.css') + read(SRC + 'new.css').rstrip()

head = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>ST Green Energy | Rooftop solar in Agra and Mathura</title>
<meta name="claude:search" content="Website draft for ST Green Energy, a rooftop solar installer in Agra and Mathura. A visitor scrolls through a measured, part by part story of the solar plant (TOPCon panels, ZAM steel structure, chemical anchoring, copper cable, inverter), sees how the roof is designed in 3D before installation, works out savings from a monthly bill, looks through site photos and books a free site visit. Ivory page in deep green and gold with realistic 3D renders that carry drawing-style dimension lines. A solar company home page or landing page.">
<meta name="description" content="Rooftop solar for homes, schools, hospitals and businesses in Agra and Mathura. See how the plant is built, part by part, and book a free site visit.">
<meta name="theme-color" content="#F4F0E5">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="image" href="img/plant-1200.webp" imagesrcset="img/plant-800.webp 800w, img/plant-1200.webp 1200w, img/plant-1600.webp 1600w" imagesizes="(max-width:1023px) 100vw, 58vw" fetchpriority="high">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Poppins:wght@400;500;600&display=swap" rel="stylesheet">
<style>
"""
libs = """<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/ScrollTrigger.min.js"></script>
<script src="https://unpkg.com/lenis@1.1.13/dist/lenis.min.js"></script>"""

body_html = '\n'.join([top, '', app_html, '', calc_html, '', work_html, '', book_html, '</main>', '', footer_html, '', pop_html])
html = head + css + '\n</style>\n</head>\n<body>\n' + body_html + '\n\n' + libs + '\n<script>\n' + js + '\n</script>\n</body>\n</html>\n'
open(SITE + 'index.html', 'w', encoding='utf-8').write(html)

# ---- checks: every class the markup uses has a rule or a script that reads it; every picture is there
used = set(re.findall(r'[A-Za-z_][\w-]*', ' '.join(re.findall(r'class="([^"]*)"', body_html + js))))
ruled = set(re.findall(r'\.([A-Za-z_][\w-]*)', re.sub(r'\{[^}]*\}', '{}', css))) | set(re.findall(r"['\" .]\.?([a-z][\w-]*)", js))
print('classes in the markup with no style rule:', sorted(c for c in used if c not in ruled and not re.search(r"['\.]%s\b" % re.escape(c), js)))
refs = set(r for r in re.findall(r'img/[\w.-]+', html) if '.' in r)
have = set('img/' + f for f in os.listdir(SITE + 'img'))
print('pictures missing:', sorted(refs - have), '| not used:', sorted(have - refs))
print('index.html %.1f KB (styles %.1f KB, script %.1f KB), %d pictures' % (len(html.encode()) / 1024, len(css.encode()) / 1024, len(js.encode()) / 1024, len(refs)))
