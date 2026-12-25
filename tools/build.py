"""Puts the website together: python3 tools/build.py  ->  public/index.html
Every section is a file in src/, every script block a file in src/js/, the styles are src/base.css and src/new.css."""
import glob, hashlib, html as H, json, os, re, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import labels

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, PUB = os.path.join(ROOT, 'src'), os.path.join(ROOT, 'public')
read = lambda *p: open(os.path.join(SRC, *p), encoding='utf-8').read()
data = lambda n: json.loads(read('data', n + '.json'))

SITE = 'https://stgreenenergy.in/'
TITLE = 'Rooftop solar in Agra and Mathura | ST Green Energy'
DESC = 'JSW Magsure steel that heals itself, leak-proof anchoring and 5 years of service by our own Agra team. Book a free site visit.'
HELLO = 'Hello, I want solar on my roof.'
WHATSAPP = 'https://wa.me/919762669501?text=' + HELLO.replace(',', '%2C').replace(' ', '%20')

# ---- the logo: ST Green's own outlines, once, as a symbol that the loader, the header and the footer reuse
logo = data('logo')
vb = ' '.join(str(float(x)).rstrip('0').rstrip('.') for x in logo['viewBox'].split())
sym = '<symbol id="s7" viewBox="%s"><circle class="l3" cx="231.35" cy="-118" r="40"/>' % vb
for i, p in enumerate(logo['paths']):
    sym += '<path class="%s" d="%s"%s/>' % ('l1' if i == 0 else 'l2', p['d'], (' transform="%s"' % p['transform']) if p.get('transform') else '')
sym += '</symbol>'
box = '0 0 ' + ' '.join(vb.split()[2:])

svg = lambda w, sw, d: '<svg width="%d" height="%d" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="%s"/></svg>' % (w, w, sw, d)
ICON = {
    'ICON_PHONE': svg(18, 2, 'M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2'),
    'ICON_DOWN': svg(16, 2, 'M12 5v14M6 13l6 6 6-6'),
    'ICON_RIGHT': svg(20, 1.8, 'M5 12h14M13 6l6 6-6 6'),
    'ICON_LEFT': svg(20, 1.8, 'M19 12H5M11 6l-6 6 6 6'),
    'ICON_TURN': svg(18, 1.8, 'M3 12c0-2.2 4-4 9-4s9 1.800 9 4-4 4-9 4M12 16l3-2.600M12 16l3 2.600'),
    'ICON_X': svg(20, 1.8, 'M6 6l12 12M18 6L6 18'),
    'ICON_TOOL': svg(30, 1.5, 'M20 7.4a5 5 0 0 1-6.7 5.6L6.6 19.7a1.9 1.9 0 0 1-2.7-2.7L10.6 10.300A5 5 0 0 1 16.200 3.600L13.300 6.500L14 9.700L17.100 10.300Z'),
    'ICON_PAPER': svg(30, 1.5, 'M14 3H7a1.500 1.500 0 0 0-1.500 1.500v15A1.500 1.500 0 0 0 7 21h10a1.500 1.500 0 0 0 1.500-1.500V7.500ZM14 3v4.500h4.500M9 14.200l2.200 2.200 4-4.400'),
    'ICON_BANK': svg(30, 1.5, 'M4 9.500L12 4.500L20 9.500ZM6.500 12.500V17M10.200 12.500V17M13.800 12.500V17M17.500 12.500V17M4 20h16'),
    'ICON_SHIELD': svg(30, 1.5, 'M12 3l7.500 2.800v5.400c0 4.700-3.100 8.100-7.500 9.800c-4.400-1.700-7.500-5.100-7.500-9.800V5.800ZM8.800 11.800l2.300 2.300 4.200-4.500'),
    'WHATSAPP': WHATSAPP,
}


def fill(t, more=None):
    for k, v in dict(ICON, LOGO_BOX=box, **(more or {})).items(): t = t.replace('{{%s}}' % k, v)
    assert '{{' not in t, re.findall(r'\{\{\w+\}\}', t)
    return t.rstrip()


# ---- reels: the pictures of src/reels/<name>/ go into one file each, a few over the whole length first, then the ones between them
def order(name, n):
    """the pictures in the order they are packed, and how many of them are enough for a slow line"""
    out = []
    def add(a, b, s): out.extend(i for i in range(a, b, s) if i not in out)
    if name == 'film':                            # its opening flight before the rest
        F = film['fly']; add(F - 1, F + 1, 1); add(n - 1, n, 1); add(0, n, 16); add(0, F, 4); add(0, n, 8); add(0, F, 2); add(0, n, 4); slow = len(out); add(0, F, 1); add(0, n, 2)
    else:
        if name == 'day': add(6, 7, 1)            # the day opens at noon
        add(0, 1, 1)
        if name not in ('spin', 'sky1', 'sky2', 'sky3'): add(n - 1, n, 1)      # those go round: their last picture is followed by the first
        add(0, n, 16); add(0, n, 8); add(0, n, 4); slow = len(out); add(0, n, 2)
    add(0, n, 1); return out, slow


def pack(name):
    d = os.path.join(SRC, 'reels', name); fs = sorted(os.listdir(d)); pics = [open(os.path.join(d, f), 'rb').read() for f in fs]; seq, slow = order(name, len(pics))
    blob = b'REEL' + struct.pack('<HHI', len(pics), slow, sum(map(len, pics))) + b''.join(struct.pack('<HI', i, len(pics[i])) for i in seq) + b''.join(pics[i] for i in seq)
    f = 'reels/%s-%s.bin' % (name, hashlib.sha1(blob).hexdigest()[:8]); out = os.path.join(PUB, f)
    if not os.path.exists(out):
        for old in glob.glob(os.path.join(PUB, 'reels', name + '-*.bin')): os.remove(old)
        open(out, 'wb').write(blob)
    return [f, len(pics)]


film = data('film')
os.makedirs(os.path.join(PUB, 'reels'), exist_ok=True)
PACKS = {n: pack(n) for n in ('film', 'sky1', 'sky2', 'sky3', 'anchor', 'build', 'spin', 'day')}
assert PACKS['film'][1] == len(film['cam']) and all(PACKS['sky%d' % (i + 1)][1] == l[1] for i, l in enumerate(film['loops']))


# ---- 3D design: the plan of the sample roof, drawn from the sizes of its 3D model
def plan_svg(G):
    k = 1 / 40.0; LX, LY, PT = G['LX'], G['LY'], G['PT']
    X = lambda x: round(38 + (x + LX + PT) * k, 1); Y = lambda y: round(40 + (LY + PT - y) * k, 1)
    def rect(cls, x0, y0, x1, y1): return '<rect class="%s" x="%s" y="%s" width="%s" height="%s"/>' % (cls, X(x0), Y(y1), round((x1 - x0) * k, 1), round((y1 - y0) * k, 1))
    o = ['<svg class="plan" viewBox="0 0 400 330" role="img" aria-label="Plan of the sample roof with ten panels in its north-east part">']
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
    o.append('<path class="dimn" d="M18 62V30M18 30l-5 9M18 30l5 9"/><text x="18" y="24" text-anchor="middle">N</text></svg>')
    return ''.join(o)


# ---- our work: one card a client. A picture is a sample until the site photo replaces it: put the photo in img/, name it here
CLIENTS = [('Spandan Hospital', None), ('Symbiosis School', None), ('RCS College', None), ('KM Public School', None), ('SB Public School', None), ('Royal Public School', None)]
N = len(CLIENTS)


def card(i, name, photo):
    pic = '<img src="img/%s" width="1200" height="900" alt="%s, with our solar plant on its roof" loading="lazy" decoding="async" draggable="false">' % (photo, name) if photo else \
        '<img src="img/client-%d.webp" width="480" height="480" alt="Sample image for %s; the site photo will replace it" loading="lazy" decoding="async" draggable="false"><span>Sample image</span>' % (i, name)
    return ('        <li class="gl-card%s" aria-roledescription="slide" aria-label="%d of %d: %s"><figure><div class="gl-ph%s">%s</div><figcaption><span class="n">%02d</span><strong>%s</strong><i class="ln"><b></b></i></figcaption></figure></li>'
            % (' on' if i == 0 else '', i + 1, N, name, '' if photo else ' sample', pic, i + 1, name))


FAQ = data('faq')
faq = '\n'.join('      <details class="qa" name="qa"><summary>%s<i aria-hidden="true"></i></summary><p>%s</p></details>' % (q, a.replace(' kW', '&nbsp;kW')) for q, a in FAQ)

parts = [
    fill(read('top.html'), {'LOGO_SYMBOL': sym, 'TRY': fill(read('try.html'))}),
    fill(read('app.html'), {'PLAN_SVG': plan_svg(data('plan'))}),
    fill(read('calc.html')),
    fill(read('work.html'), {'CARDS': '\n'.join(card(i, *c) for i, c in enumerate(CLIENTS)), 'RAIL': '\n'.join('        <li><i><b></b></i></li>' for _ in CLIENTS), 'COUNT': '%02d' % N, 'N': str(N)}),
    fill(read('faq.html'), {'FAQ': faq}),
    fill(read('book.html')) + '\n</main>',
    fill(read('footer.html')),
    fill(read('pop.html'), {'DOCK': fill(read('dock.html'))}),
]
body = '\n\n'.join(parts)

# ---- script: the blocks of src/js/, in page order
ORDER = ['head', 'lang', 'fig', 'reel', 'rain', 'film', 'strip', 'roof', 'scratch', 'alive', 'form', 'popup', 'calc', 'hours', 'gallery', 'chrome', 'safe', 'hot', 'start', 'smooth', 'motion', 'play', 'enter', 'tail']
js = ''.join(read('js', '_%s.js' % n) for n in ORDER).rstrip('\n') + '\n})();'
hindi = data('hi')
assert js.count('{{FIG}}') == 1 and js.count('{{FILM}}') == 1 and js.count('{{HI}}') == 1 and js.count('{{REELS}}') == 1
js = js.replace('        /* preview */\n', '').replace('{{REELS}}', json.dumps(PACKS, separators=(',', ':'))).replace('{{HI}}', json.dumps(hindi, ensure_ascii=False, separators=(',', ':'))).replace('{{FIG}}', labels.js(labels.build())).replace('{{FILM}}', json.dumps(film, separators=(',', ':')))
assert '{{' not in js, re.findall(r'\{\{\w+\}\}', js)

# ---- what search engines and link previews read
ld = [{'@context': 'https://schema.org', '@type': 'LocalBusiness', 'name': 'ST Green Energy', 'url': SITE, 'image': SITE + 'img/share.jpg', 'telephone': '+91 97626 69501',
       'description': DESC, 'address': {'@type': 'PostalAddress', 'streetAddress': 'HIG/B-175, Shastripuram', 'addressLocality': 'Agra', 'addressRegion': 'Uttar Pradesh', 'addressCountry': 'IN'},
       'areaServed': ['Agra', 'Mathura'], 'openingHours': 'Mo-Sa 10:00-19:00'},
      {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]}]

FONTS = ''
for fam, f, w, ur in [('Poppins', 'poppins-devanagari-%d', w, 'U+0900-097F,U+1CD0-1CF9,U+200C-200D,U+20B9,U+25CC,U+A830-A839,U+A8E0-A8FF') for w in (400, 500, 600)] + \
        [('Poppins', 'poppins-latin-ext-%d', w, 'U+0100-02BA,U+1E00-1E9F,U+20A0-20AB,U+20AD-20C0') for w in (400, 500, 600)] + \
        [('Poppins', 'poppins-latin-%d', w, 'U+0000-00FF,U+2000-206F,U+2122,U+2191,U+2193,U+2212') for w in (400, 500, 600)] + [('IBM Plex Mono', 'plex-mono-%d', w, 'U+0000-00FF,U+2000-206F') for w in (400, 500)]:
    FONTS += "@font-face{font-family:'%s';font-weight:%d;font-style:normal;font-display:swap;src:url(fonts/%s.woff2) format('woff2');unicode-range:%s}\n" % (fam, w, f % w, ur)

css = FONTS + read('base.css') + read('new.css').rstrip()
head = """<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>%(t)s</title>
<meta name="claude:search" content="Website of ST Green Energy, a rooftop solar installer in Agra and Mathura. A visitor scrolls through the five parts of a solar plant, with a film of two steels ageing that the scroll plays, sees how a plant is designed in 3D before the work starts, slides to the savings on a monthly bill, looks through past work, reads common questions and books a free site visit. Ivory page in deep green and gold with realistic 3D renders. A solar company home page or landing page.">
<meta name="description" content="%(d)s">
<link rel="canonical" href="%(s)s">
<meta property="og:type" content="website">
<meta property="og:url" content="%(s)s">
<meta property="og:site_name" content="ST Green Energy">
<meta property="og:title" content="%(t)s">
<meta property="og:description" content="%(d)s">
<meta property="og:image" content="%(s)simg/share.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F4F0E5">
<link rel="icon" href="img/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="img/icon-180.png">
<link rel="preload" as="font" type="font/woff2" href="fonts/poppins-latin-600.woff2" crossorigin>
<link rel="preload" as="font" type="font/woff2" href="fonts/poppins-latin-400.woff2" crossorigin>
<link rel="preload" as="image" href="img/hero-1200.webp" imagesrcset="img/hero-800.webp 800w, img/hero-1200.webp 1200w, img/hero-1600.webp 1600w" imagesizes="(max-width:1023px) 100vw, 58vw" fetchpriority="high">
<script type="application/ld+json">%(ld)s</script>
<style>
""" % {'t': H.escape(TITLE), 'd': H.escape(DESC), 's': SITE, 'ld': json.dumps(ld, ensure_ascii=False, separators=(',', ':'))}
# the scroll scripts stand inside the page: as files of their own they could arrive late or not at all, and the story and its film would stand still
def lib(n):
    s = re.sub(r'\n?//# sourceMappingURL=\S+\s*$', '', read('lib', n + '.min.js').rstrip())
    assert '</script' not in s.lower() and '<!--' not in s
    return '<script>' + s + '</script>'


libs = '\n'.join(lib(n) for n in ('gsap-3.12.5', 'ScrollTrigger-3.12.5', 'lenis-1.1.13'))

page = head + css + '\n</style>\n</head>\n<body>\n' + body + '\n\n' + libs + '\n<script>\n' + js + '\n</script>\n</body>\n</html>\n'
open(os.path.join(PUB, 'index.html'), 'w', encoding='utf-8').write(page)

# ---- python3 tools/build.py --preview <folder>: a copy for the preview inside Claude, which hands out packed files as text only
if '--preview' in sys.argv:
    import base64, shutil
    to = os.path.abspath(sys.argv[sys.argv.index('--preview') + 1]); shutil.rmtree(to, ignore_errors=True)
    shutil.copytree(PUB, to, ignore=shutil.ignore_patterns('_headers', '_redirects', 'robots.txt', 'sitemap.xml', '404.html', '*.bin', 'js')); os.makedirs(os.path.join(to, 'reels'), exist_ok=True)
    pv = page
    for f, _ in PACKS.values():
        json.dump({'reel': base64.b64encode(open(os.path.join(PUB, f), 'rb').read()).decode()}, open(os.path.join(to, f[:-4] + '.json'), 'w')); pv = pv.replace(f, f[:-4] + '.json')
    eat = "var eat = unwrap(take);\n"; assert pv.count(eat) == 1
    pv = pv.replace(eat, eat + "        return r.json().then(function (j) { var t = atob(j.reel), b = new Uint8Array(t.length); for (var i = 0; i < t.length; i++) b[i] = t.charCodeAt(i); eat(b); });      // this copy of the page is the preview: its reels come as text\n")
    open(os.path.join(to, 'index.html'), 'w', encoding='utf-8').write(pv)

# ---- the small pages: terms (the purchase order and its QR code point to /terms), privacy, page not found
# When the owner has approved a text, put its version and date here, for example 'Version 1, 10 January 2027'.
VERSIONS = {'TERMS_VERSION': 'Draft for approval. Not in force yet.', 'PRIVACY_VERSION': 'Draft for approval.'}
SMALL = {}
for name, root in (('terms', ''), ('privacy', ''), ('404', '/')):
    t = read('pages', name + '.html'); meta = {k: re.search(r'<!-- %s: (.*?) -->' % k, t).group(1) for k in ('title', 'desc')}; t = re.sub(r'<!-- (title|desc): .*? -->\n', '', t)
    for k, v in dict(VERSIONS, ROOT=root or './').items(): t = t.replace('{{%s}}' % k, v)
    assert '{{' not in t
    fonts = '\n'.join(f for f in FONTS.split('\n') if 'poppins-latin-' in f and 'latin-ext' not in f or 'plex-mono-500' in f).replace('url(fonts/', 'url(%sfonts/' % root)
    SMALL[name] = ('<!DOCTYPE html>\n<html lang="en-IN">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n<title>%s</title>\n<meta name="description" content="%s">\n%s<meta name="theme-color" content="#F4F0E5">\n<link rel="icon" href="%simg/icon.svg" type="image/svg+xml">\n<style>\n%s\n%s\n</style>\n</head>\n<body>\n'
        '<header class="top"><a href="%s" aria-label="ST Green Energy, home page"><svg viewBox="%s" aria-hidden="true">%s<use href="#s7"/></svg></a><a href="%s">Back to the website</a></header>\n%s\n'
        '<footer class="end"><div><a href="%sterms.html">Terms and warranty</a><a href="%sprivacy.html">Privacy</a><span>© 2026 ST Green Energy</span></div></footer>\n</body>\n</html>\n') % (
        H.escape(meta['title']), H.escape(meta['desc']), '<meta name="robots" content="noindex">\n' if name == '404' or 'Draft' in t else '<link rel="canonical" href="%s%s">\n' % (SITE, name), root, fonts, read('pages.css').strip(), root or './', box, sym, root or './', t.strip(), root, root)
    open(os.path.join(PUB, name + '.html'), 'w', encoding='utf-8').write(SMALL[name])

# ---- the contact card a visitor saves after booking, so our calls come up with our name
import base64, io
from PIL import Image
im = Image.open(os.path.join(PUB, 'img', 'icon-180.png')).convert('RGBA'); bg = Image.new('RGBA', im.size, '#F4F0E5'); bg.alpha_composite(im); buf = io.BytesIO(); bg.convert('RGB').save(buf, 'JPEG', quality=86)
photo = 'PHOTO;ENCODING=b;TYPE=JPEG:' + base64.b64encode(buf.getvalue()).decode()
card_lines = ['BEGIN:VCARD', 'VERSION:3.0', 'N:;ST Green Energy;;;', 'FN:ST Green Energy', 'ORG:ST Green Energy', 'TEL;TYPE=WORK,VOICE:+919762669501', 'URL:' + SITE,
              'ADR;TYPE=WORK:;;HIG/B-175\\, Shastripuram;Agra;Uttar Pradesh;;India', '\r\n '.join(photo[i:i + 74] for i in range(0, len(photo), 74)), 'END:VCARD', '']
open(os.path.join(PUB, 'st-green-energy.vcf'), 'w', encoding='utf-8', newline='').write('\r\n'.join(card_lines))

# ---- checks: every class the markup uses has a rule or a script that reads it; every file is there; words that must not come back
used = set(re.findall(r'[A-Za-z_][\w-]*', ' '.join(re.findall(r'class="([^"]*)"', body + js))))
ruled = set(re.findall(r'\.([A-Za-z_][\w-]*)', re.sub(r'\{[^}]*\}', '{}', css))) | set(re.findall(r"['\" .]\.?([a-z][\w-]*)", js))
print('classes in the markup with no style rule:', sorted(c for c in used if c not in ruled and not re.search(r"['\.]%s\b" % re.escape(c), js)))
refs = {'st-green-energy.vcf', 'terms.html', 'privacy.html', '404.html'} | set(r for r in re.findall(r'(?:img|fonts)/[\w./-]+\.\w+', head + css + body + js)) | {'img/pillar/pre-gi.webp', 'img/pillar/000.webp'}
refs |= {'img/sky/%d-mask.webp' % (i + 1) for i in range(len(film['loops']))} | {v[0] for v in PACKS.values()}
have = {os.path.relpath(os.path.join(d, f), PUB) for d, _, fs in os.walk(PUB) for f in fs} - {'index.html', '_headers', '_redirects', 'robots.txt', 'sitemap.xml'}
print('files missing:', sorted(refs - have)[:12], '| not used:', sorted(have - refs)[:12])
from html.parser import HTMLParser


class Lines(HTMLParser):                          # every text on the page, and every label that is read out
    VOID = {'img', 'input', 'br', 'use', 'path', 'circle', 'rect', 'line', 'polygon', 'meta', 'link'}

    def __init__(self): super().__init__(convert_charrefs=True); self.st, self.out = [], []

    def handle_starttag(self, t, a):
        a = dict(a); own = 'data-own' in a or t in ('script', 'style', 'noscript') or a.get('class') == 'ld' or bool(self.st and self.st[-1][1])
        for k in ('aria-label', 'alt', 'placeholder'):
            if a.get(k) and not own: self.out.append(a[k])
        if a.get('data-t'): self.out.append('@' + a['data-t']); own = True
        if t not in self.VOID: self.st.append((t, own))

    def handle_startendtag(self, t, a):
        self.handle_starttag(t, a)
        if t not in self.VOID: self.st.pop()

    def handle_endtag(self, t):
        if t in self.VOID or not any(x[0] == t for x in self.st): return
        while self.st.pop()[0] != t: pass

    def handle_data(self, d):
        if d.strip() and not (self.st and self.st[-1][1]): self.out.append(d)


lines = Lines(); lines.feed(body)
need = {re.sub(r'[\s\u00a0]+', ' ', x).strip().lstrip('@') for x in lines.out} | {re.sub(r'[\s\u00a0]+', ' ', H.unescape(re.sub('<[^>]+>', '', re.search(r'id="syLine"[^>]*>(.*?)</h2>', body).group(1)))).strip(), H.unescape(TITLE)}
need |= {t for v in labels.build().values() for l in v for t in (l['t'], l.get('u', '')) if t}
need |= {m.group(1) for m in re.finditer(r"\btr\('((?:[^'\\]|\\.)*)'\)", js)} | {t for m in re.finditer(r"\btr\([^')]*\? '((?:[^'\\]|\\.)*)' : '((?:[^'\\]|\\.)*)'\)", js) for t in m.groups()}
need |= {t for m in re.finditer(r"\b(?:msg|group)\((?:'\w+'|k), (?:s\.wa\.length === 10 \? )?'([^']+)'(?: : '([^']+)')?", js) for t in m.groups() if t} | set(re.findall(r"txt = '([^']+)'", js)) | {'Hello, I want solar on my roof.', 'Free site visit', 'Name', 'Monthly bill', 'PIN code', 'House', 'Roof', 'Agra', 'Mathura', '10 AM to 1 PM'} | set(re.findall(r"\bL\('([^']+)'", js))
for name in ('BILLS', 'HOUSES', 'ROOFS', 'ROOFS_SHOWN', 'DOW', 'MON', 'TIMES', 'BIZ'):
    m = re.search(r'var %s = ([\[{].*?[\]}]);' % name, js); need |= set(re.findall(r"'([^']+)'", m.group(1)))
same = lambda t: not re.search(r'[A-Za-z]{3}', re.sub(r'\b(kW|GST|mm|RCS|TOPCon|HJT|Pre-GI|JSW|Magsure|ZAM|Sungrow|Fischer|Havells|Polycab|WhatsApp|ST Green( Energy)?|ICON\w+)\b', '', t))
missing = sorted(t for t in need if t not in hindi and not same(t))
print('lines with no Hindi yet: %d' % len(missing)); 
if missing and '--hindi' in sys.argv: print('\n'.join(missing))
print('Hindi that nothing uses:', sorted(k for k in hindi if k not in need and k != hindi[k])[:20])
words = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', body); words = re.sub(r'<[^>]+>', ' ', words)
words += re.sub(r'<[^>]+>', ' ', ' '.join(re.sub(r'<style>[\s\S]*?</style>', ' ', v) for v in SMALL.values()))
for bad in ('in writing', 'ordinary GI', 'hot dip', '10 years product', 'first wash', '—', '–', 'lorem'):
    if bad.lower() in (words + js).lower(): print('!! found on the page:', bad)
print('index.html %.1f KB (styles %.1f KB, script %.1f KB), %d files used' % (len(page.encode()) / 1024, len(css.encode()) / 1024, len(js.encode()) / 1024, len(refs)))
