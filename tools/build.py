"""Puts the website together: python3 tools/build.py  ->  public/
A page is a file in src/pages/ (or src/blog/), made of the parts in src/parts/ ({{>name}}) and the script blocks it names from src/js/.
Every page carries its own styles and scripts, so nothing on it waits for a second file. The styles are src/base.css, src/new.css, src/more.css."""
import base64, glob, hashlib, html as H, io, json, os, re, shutil, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import labels

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, PUB = os.path.join(ROOT, 'src'), os.path.join(ROOT, 'public')
read = lambda *p: open(os.path.join(SRC, *p), encoding='utf-8').read()
data = lambda n: json.loads(read('data', n + '.json'))

SITE = 'https://stgreenenergy.in/'
HELLO = 'Hello, I want solar on my roof.'
WHATSAPP = 'https://wa.me/919762669501?text=' + HELLO.replace(',', '%2C').replace(' ', '%20')
# When the owner has approved a text, put its version and date here, for example 'Version 1, 10 January 2027'.
VERSIONS = {'TERMS_VERSION': 'Draft for approval. Not in force yet.', 'PRIVACY_VERSION': 'Draft for approval.'}
# where each page lives; the names on the left are what the parts write: {{system}}
URL = {'home': './', 'system': 'system', 'design': '3d-design', 'kavach': 'surya-kavach', 'how': 'how-solar-works', 'blog': 'blog', 'book': 'book', 'terms': 'terms', 'privacy': 'privacy'}

# ---- the logo: ST Green's own outlines, once, as a symbol that the loader, the header, the phone and the footer reuse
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
    'ICON_GO': svg(16, 2, 'M5 12h14M13 6l6 6-6 6'),
    'ICON_RIGHT': svg(20, 1.8, 'M5 12h14M13 6l6 6-6 6'),
    'ICON_LEFT': svg(20, 1.8, 'M19 12H5M11 6l-6 6 6 6'),
    'ICON_TURN': svg(18, 1.8, 'M3 12c0-2.200 4-4 9-4s9 1.800 9 4-4 4-9 4M12 16l3-2.600M12 16l3 2.600'),
    'ICON_X': svg(20, 1.8, 'M6 6l12 12M18 6L6 18'),
    'ICON_TOOL': svg(30, 1.5, 'M20 7.4a5 5 0 0 1-6.7 5.6L6.6 19.7a1.9 1.9 0 0 1-2.7-2.7L10.6 10.300A5 5 0 0 1 16.200 3.600L13.300 6.500L14 9.700L17.100 10.300Z'),
    'ICON_PAPER': svg(30, 1.5, 'M14 3H7a1.500 1.500 0 0 0-1.500 1.500v15A1.500 1.500 0 0 0 7 21h10a1.500 1.500 0 0 0 1.500-1.500V7.500ZM14 3v4.500h4.500M9 14.200l2.200 2.200 4-4.400'),
    'ICON_BANK': svg(30, 1.5, 'M4 9.500L12 4.500L20 9.500ZM6.500 12.500V17M10.200 12.500V17M13.800 12.500V17M17.500 12.500V17M4 20h16'),
    'ICON_SHIELD': svg(30, 1.5, 'M12 3l7.500 2.800v5.400c0 4.700-3.100 8.100-7.500 9.800c-4.400-1.700-7.500-5.100-7.500-9.800V5.800ZM8.800 11.800l2.300 2.300 4.200-4.500'),
    'KV_TOOL': svg(26, 1.6, 'M20 7.4a5 5 0 0 1-6.7 5.6L6.6 19.7a1.9 1.9 0 0 1-2.7-2.7L10.6 10.300A5 5 0 0 1 16.200 3.600L13.300 6.500L14 9.700L17.100 10.300Z'),
    'KV_DROP': svg(26, 1.6, 'M12 3.200c3.400 4 5.700 7 5.700 10.200a5.700 5.700 0 0 1-11.400 0C6.300 10.200 8.600 7.200 12 3.200M9.200 13.800a2.900 2.900 0 0 0 2.300 2.700'),
    'KV_SUN': svg(26, 1.6, 'M12 16.200a4.200 4.200 0 1 0 0-8.400a4.200 4.200 0 0 0 0 8.400M12 2.600v2.200M12 19.200v2.200M2.600 12h2.200M19.200 12h2.200M5.400 5.400l1.500 1.500M17.100 17.100l1.500 1.500M5.400 18.600l1.500-1.500M17.100 6.900l1.500-1.500'),
    'KV_PHONE': svg(26, 1.6, 'M8.500 2.800h7a1.700 1.700 0 0 1 1.700 1.700v15a1.700 1.700 0 0 1-1.700 1.700h-7a1.700 1.700 0 0 1-1.700-1.700v-15a1.700 1.700 0 0 1 1.700-1.700M9.600 14.500V12M12 14.500V9M14.400 14.500v-3.500M11 18.200h2'),
    'WHATSAPP': WHATSAPP, 'LOGO_BOX': box, 'LOGO_SYMBOL': sym,
}


# ---- reels: the pictures of src/reels/<name>/ go into one file each, a few over the whole length first, then the ones between them
def order(name, n):
    """the pictures in the order they are packed, and how many of them are enough for a slow line"""
    out = []
    def add(a, b, s): out.extend(i for i in range(a, b, s) if i not in out)
    if name == 'film':                            # its opening flight before the rest
        F = film['fly']; add(F - 1, F + 1, 1); add(n - 1, n, 1); add(0, n, 16); add(0, F, 4); add(0, n, 8); add(0, F, 2); add(0, n, 4); slow = len(out); add(0, F, 1); add(0, n, 2)
    else:
        if name in ('day', 'popday'): add(6, 7, 1)      # the day opens at noon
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
PACKS = {n: pack(n) for n in sorted(os.listdir(os.path.join(SRC, 'reels'))) if os.listdir(os.path.join(SRC, 'reels', n))}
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
# the units of a year by month: the shares the design software uses for Agra
MONTHS = [367, 478, 667.5, 732.5, 744, 652, 531, 538, 561.5, 561, 430, 387.5]
bars = ''.join('<span><i style="height:%.1f%%"></i><em>%s</em></span>' % (v / max(MONTHS) * 100, m) for v, m in zip(MONTHS, 'JFMAMJJASOND'))
SAMPLE = {'PLAN_SVG': plan_svg(data('plan')), 'FAQ': faq, 'BARS': bars, 'CARDS': '\n'.join(card(i, *c) for i, c in enumerate(CLIENTS)), 'RAIL': '\n'.join('        <li><i><b></b></i></li>' for _ in CLIENTS), 'COUNT': '%02d' % N, 'N': str(N)}


# ---- the blog: src/blog/<name>.html, English then Hindi, each with its own title; "status: draft" keeps it out of search engines and says so on the page
def post(f):
    t = open(f, encoding='utf-8').read(); m = {k: v.strip() for k, v in re.findall(r'<!-- (\w+): (.*?) -->', t)}
    en, hi = re.search(r'<!--en-->(.*?)<!--/en-->', t, re.S).group(1), re.search(r'<!--hi-->(.*?)<!--/hi-->', t, re.S).group(1)
    return dict(m, name=os.path.basename(f)[:-5], en=en.strip(), hi=hi.strip(), words=len(re.sub('<[^>]+>', ' ', en).split()))


POSTS = sorted((post(f) for f in glob.glob(os.path.join(SRC, 'blog', '*.html'))), key=lambda p: int(p.get('order', 9)))
two = lambda en, hi, tag='span', cls='': '<%s class="is-en%s">%s</%s><%s class="is-hi%s" lang="hi">%s</%s>' % (tag, cls, en, tag, tag, cls, hi, tag)      # both languages stand on the page and one shows


crop = lambda p: ' style="object-position:%s"' % p['crop'] if p.get('crop') else ''      # which part of the picture must stay in view


def post_card(p, up=''):
    return ('      <a class="bl-card" href="{{blog}}/%s" data-up data-own><figure><img src="img/%s"%s width="1000" height="750" alt="" loading="lazy" decoding="async"></figure><p class="bl-tag">%s%s</p><h2>%s</h2><p class="bl-sum">%s</p></a>'
            % (p['name'], p['pic'], crop(p), two(p['tag'], p['tag_hi']), '<b>%s</b>' % two('Draft', 'ड्राफ़्ट') if p.get('status') == 'draft' else '', two(p['title'], p['title_hi']), two(p['desc'], p['desc_hi'])))


SAMPLE['POSTS'] = '\n'.join(post_card(p) for p in POSTS)

# ---- fonts, styles and scripts
FONT_LIST = [('Poppins', 'poppins-devanagari-%d', w, 'U+0900-097F,U+1CD0-1CF9,U+200C-200D,U+20B9,U+25CC,U+A830-A839,U+A8E0-A8FF') for w in (400, 500, 600)] + \
    [('Poppins', 'poppins-latin-ext-%d', w, 'U+0100-02BA,U+1E00-1E9F,U+20A0-20AB,U+20AD-20C0') for w in (400, 500, 600)] + \
    [('Poppins', 'poppins-latin-%d', w, 'U+0000-00FF,U+2000-206F,U+2122,U+2191,U+2193,U+2212') for w in (400, 500, 600)] + [('IBM Plex Mono', 'plex-mono-%d', w, 'U+0000-00FF,U+2000-206F') for w in (400, 500)]
FONTS = ''.join("@font-face{font-family:'%s';font-weight:%d;font-style:normal;font-display:swap;src:url(fonts/%s.woff2) format('woff2');unicode-range:%s}\n" % (fam, w, f % w if '%' in f else f, ur) for fam, f, w, ur in FONT_LIST)
DESIGN_FONT = "@font-face{font-family:'Marcellus';font-weight:400;font-style:normal;font-display:swap;src:url(fonts/marcellus.woff2) format('woff2')}\n"      # the headings of the design page, seen on the phone
css_main = read('base.css') + read('new.css').rstrip() + '\n' + read('more.css').rstrip()


# the scroll scripts stand inside the page: as files of their own they could arrive late or not at all, and the story and its film would stand still
def lib(n):
    s = re.sub(r'\n?//# sourceMappingURL=\S+\s*$', '', read('lib', n + '.min.js').rstrip())
    assert '</script' not in s.lower() and '<!--' not in s
    return '<script>' + s + '</script>'


LIBS = '\n'.join(lib(n) for n in ('gsap-3.12.5', 'ScrollTrigger-3.12.5', 'lenis-1.1.13'))
ORDER = ['head', 'lang', 'fig', 'reel', 'rain', 'film', 'strip', 'roof', 'scratch', 'alive', 'form', 'popup', 'calc', 'hours', 'gallery', 'chrome', 'notice', 'visit', 'why', 'kavach', 'safe', 'go', 'speak', 'calm', 'start', 'reveal', 'motion', 'phone', 'shield', 'wash', 'play', 'tail']
ALWAYS = {'head', 'lang', 'form', 'popup', 'hours', 'chrome', 'go', 'speak'}
HINDI = data('hi')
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


flat = lambda x: re.sub(r'[\s\u00a0]+', ' ', x).strip()
TERMS = r'\b(kW|kWp|GST|mm|RCS|TOPCon|HJT|Pre-GI|JSW|Magsure|ZAM|Sungrow|Fischer|Havells|Polycab|WhatsApp|ST Green( Energy)?|AM|PM|ICON\w+)\b'
same = lambda t: not re.search(r'[A-Za-z]{3}', re.sub(TERMS, '', t))


def spoken(body, js, title):
    """every English line this page can show: in its markup and out of its scripts"""
    l = Lines(); l.feed(body); need = {flat(x).lstrip('@') for x in l.out} | {title}
    m = re.search(r'id="syLine"[^>]*>(.*?)</h[12]>', body)
    if m: need.add(flat(H.unescape(re.sub('<[^>]+>', '', m.group(1)))))
    if 'data-fig=' in body: need |= {t for v in labels.build().values() for x in v for t in (x['t'], x.get('u', '')) if t}
    need |= {m.group(1) for m in re.finditer(r"\btr\('((?:[^'\\]|\\.)*)'\)", js)} | {t for m in re.finditer(r"\btr\([^')]*\? '((?:[^'\\]|\\.)*)' : '((?:[^'\\]|\\.)*)'\)", js) for t in m.groups()}
    need |= {t for m in re.finditer(r"\b(?:msg|group)\((?:'\w+'|k), (?:s\.wa\.length === 10 \? )?'([^']+)'(?: : '([^']+)')?", js) for t in m.groups() if t} | set(re.findall(r"txt = '([^']+)'", js)) | set(re.findall(r"\bL\('([^']+)'", js))
    need |= {'Hello, I want solar on my roof.', 'Free site visit', 'Name', 'Monthly bill', 'PIN code', 'House', 'Roof', 'Agra', 'Mathura', '10 AM to 1 PM'}
    for name in ('BILLS', 'HOUSES', 'ROOFS', 'ROOFS_SHOWN', 'DOW', 'MON', 'TIMES', 'BIZ'):
        m = re.search(r'var %s = ([\[{].*?[\]}]);' % name, js); need |= set(re.findall(r"'([^']+)'", m.group(1))) if m else set()
    return need


SKY = ['sky1', 'sky2', 'sky3']


def script(blocks, body, title):
    js = ''.join(read('js', '_%s.js' % n) for n in ORDER if n in blocks).rstrip('\n') + '\n})();'
    used = set(re.findall(r'data-strip="(\w+)"', body)); names = set()
    if 'film' in blocks: names |= {'film', *SKY}
    if 'reel' in blocks: names |= {n for n in used if n in PACKS} | ({'spin'} if 'build' in used else set()) | ({'popday'} if 'pop' in used else set())
    need = spoken(body, js, title); tongue = {k: v for k, v in HINDI.items() if k in need}
    js = js.replace('{{REELS}}', json.dumps({n: PACKS[n] for n in PACKS if n in names}, separators=(',', ':'))).replace('{{HI}}', json.dumps(tongue, ensure_ascii=False, separators=(',', ':')))
    js = js.replace('{{FIG}}', labels.js(labels.build())).replace('{{FILM}}', json.dumps(film, separators=(',', ':'))); assert '{{' not in js, re.findall(r'\{\{\w+\}\}', js)
    return js, need, names


# ---- one page
def include(t, deep=0):
    assert deep < 6; return re.sub(r'\{\{>(\w+)\}\}', lambda m: include(read('parts', m.group(1) + '.html').rstrip(), deep + 1), t)


HOLD = """<script>
/* These pictures wait until the first screen has loaded; the main script then fetches them one by one, well before they are needed. */
Array.prototype.forEach.call(document.querySelectorAll('#story img, #tour img, #gallery img'), function (im) {
  if (im.getAttribute('srcset')) im.setAttribute('data-srcset', im.getAttribute('srcset'));
  im.setAttribute('data-src', im.getAttribute('src')); im.removeAttribute('srcset'); im.removeAttribute('src');
});
</script>"""
OPEN = '<script>document.documentElement.classList.add("js");requestAnimationFrame(function(){document.documentElement.classList.add("is-in")})</script>'      # pages without the loader
BASE = '<style>.tr,.nv-lang,.ft-lang,.nv-menu{display:none}.ld{display:none}</style>'


def ld_json(name, title, desc, extra):
    biz = {'@context': 'https://schema.org', '@type': 'LocalBusiness', '@id': SITE + '#company', 'name': 'ST Green Energy', 'url': SITE, 'image': SITE + 'img/share.jpg', 'telephone': '+91 97626 69501',
           'address': {'@type': 'PostalAddress', 'streetAddress': 'HIG/B-175, Shastripuram', 'addressLocality': 'Agra', 'addressRegion': 'Uttar Pradesh', 'addressCountry': 'IN'}, 'areaServed': ['Agra', 'Mathura'], 'openingHours': 'Mo-Sa 10:00-19:00'}
    out = [dict(biz, description=desc)] if name == 'index' else []
    if name == 'index': out.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]})
    else: out.append({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate([('ST Green Energy', SITE)] + extra)]})
    return '<script type="application/ld+json">%s</script>' % json.dumps(out, ensure_ascii=False, separators=(',', ':'))


SEARCH = 'Website of ST Green Energy, a rooftop solar installer in Agra and Mathura: a front page with quick booking, a short scroll story of the five parts of a solar plant with a film of two steels ageing, a phone from which a 3D roof design stands out, the Surya Kavach service plan with a golden solar shield, a savings slider beside the booking form, past work and questions; inner pages for the system, the 3D design, the plan, how solar works, and a blog. Ivory pages in deep green and gold with realistic 3D renders.'
made, warn = {}, []


def page(name, src=None, up='', draft=False, crumbs=None, more=None):
    """name: its address without .html. up: the way back to the front page's folder"""
    t = src or read('pages', name + '.html'); meta = {k: re.search(r'<!-- %s: (.*?) -->' % k, t) for k in ('title', 'desc', 'js', 'look')}; meta = {k: v.group(1) if v else '' for k, v in meta.items()}
    body = include(re.sub(r'<!-- (title|desc|js|look): .*? -->\n', '', t)); blocks = ALWAYS | set(meta['js'].split()); front = name == 'index'
    here = {k: (up + v if v != './' else up or './') for k, v in URL.items()}; here['home'] = './' if up == '' else up
    var = dict(ICON, **SAMPLE, SHORT=' data-brief' if front else '', PHONE_H='Your rooftop system, designed in&nbsp;3D.' if front else 'All of it opens on your&nbsp;phone.', TOUR='' if name == '3d-design' else '<a class="bt-link" href="{{design}}">Take the full 3D tour {{ICON_GO}}</a>', **here); var.update(more or {})
    for _ in range(3):
        for k, v in var.items(): body = body.replace('{{%s}}' % k, v)
    assert '{{' not in body, (name, re.findall(r'\{\{[>\w]+\}\}', body))
    for k, v in here.items():                     # the menu knows which page is open
        if name == v.replace(up, '') or (k == 'blog' and name.startswith('blog/')): body = re.sub(r'(<nav (?:class="nv-links" )?aria-label="(?:Main|Menu)">.*?</nav>)', lambda m: m.group(1).replace('href="%s"' % v, 'href="%s" aria-current="page"' % v), body, flags=re.S)
    if '{{>loader}}' not in t: body = '<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">%s</svg>\n<a class="skip" href="#%s">Skip to the page</a>\n%s\n<noscript>%s</noscript>\n' % (sym, re.search(r'<section[^>]*id="(\w+)"', body).group(1), OPEN, BASE) + body
    foot = include('{{>footer}}\n\n{{>pop}}').replace('{{DOCK}}', include('{{>dock}}'))
    for _ in range(2):
        for k, v in var.items(): foot = foot.replace('{{%s}}' % k, v)
    hold = HOLD if re.search(r'id="(story|tour|gallery)"', body) else ''; body = body.rstrip() + '\n' + hold + '\n\n' + foot; assert '{{' not in body, (name, re.findall(r'\{\{[>\w]+\}\}', body))
    title = H.unescape(meta['title']); js, need, names = script(blocks, body, title); addr = SITE + ('' if front else name)
    lost = sorted(x for x in need if x not in HINDI and not same(x)); warn.extend((name, x) for x in lost)
    lead = {'index': '<link rel="preload" as="image" href="img/hero-1200.webp" imagesrcset="img/hero-800.webp 800w, img/hero-1200.webp 1200w, img/hero-1600.webp 1600w" imagesizes="(max-width:1023px) 100vw, 58vw" fetchpriority="high">\n'}.get(name, '')
    css = FONTS + (DESIGN_FONT if 'phone' in blocks else '') + css_main
    head = '\n'.join(['<!DOCTYPE html>', '<html lang="en-IN"%s>' % (' data-root="%s"' % up if up else ''), '<head>', '<meta charset="utf-8">', '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
        '<title>%s</title>' % H.escape(title), '<meta name="claude:search" content="%s">\n' % SEARCH if front else '', '<meta name="description" content="%s">' % H.escape(H.unescape(meta['desc'])),
        '<meta name="robots" content="noindex">' if draft else '<link rel="canonical" href="%s">' % addr,
        '<meta property="og:type" content="website">', '<meta property="og:url" content="%s">' % addr, '<meta property="og:site_name" content="ST Green Energy">', '<meta property="og:title" content="%s">' % H.escape(title),
        '<meta property="og:description" content="%s">' % H.escape(H.unescape(meta['desc'])), '<meta property="og:image" content="%simg/share.jpg">' % SITE, '<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">',
        '<meta name="twitter:card" content="summary_large_image">', '<meta name="theme-color" content="#F4F0E5">', '<link rel="icon" href="img/icon.svg" type="image/svg+xml">', '<link rel="apple-touch-icon" href="img/icon-180.png">',
        '<link rel="preload" as="font" type="font/woff2" href="fonts/poppins-latin-600.woff2" crossorigin>', '<link rel="preload" as="font" type="font/woff2" href="fonts/poppins-latin-400.woff2" crossorigin>', lead + ld_json(name, title, H.unescape(meta['desc']), crumbs or [(title.split(' | ')[0], addr)]),
        # the next page is fetched when a finger or the mouse is on its link, so it opens at once
        '<script type="speculationrules">{"prefetch":[{"source":"document","where":{"and":[{"href_matches":"/*"},{"not":{"selector_matches":"[target=_blank]"}}]},"eagerness":"moderate"}]}</script>',
        '<script src="settings.js"></script>', '<style>'])
    libs = LIBS + '\n' if 'start' in blocks else ''
    html = head + '\n' + css + '\n</style>\n</head>\n<body%s>\n' % (' class="%s"' % meta['look'] if meta['look'] else '') + body + '\n\n' + libs + '<script>\n' + js + '\n</script>\n</body>\n</html>\n'
    if up: html = re.sub(r'(["\'(, ])(img|fonts|reels)/(?=[\w.-]+)', lambda m: m.group(1) + up + m.group(2) + '/', html).replace('src="settings.js"', 'src="%ssettings.js"' % up)
    out = os.path.join(PUB, name + '.html'); os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'w', encoding='utf-8').write(html)
    made[name] = {'html': html, 'body': body, 'js': js, 'css': css, 'reels': names, 'draft': draft, 'up': up}
    return html


for n in ('index', 'system', '3d-design', 'surya-kavach', 'how-solar-works', 'blog', 'book'): page(n)
shutil.rmtree(os.path.join(PUB, 'blog'), ignore_errors=True)
for i, p in enumerate(POSTS):
    next_ = '\n'.join(post_card(q) for q in (POSTS[i + 1:] + POSTS[:i])[:2]); draft = p.get('status') == 'draft'
    body = ('<!-- title: %s | ST Green Energy -->\n<!-- desc: %s -->\n<!-- js: visit calm -->\n{{>header}}\n<main>\n<article class="ar" id="top" data-own>\n  <header class="ar-head">\n    <p class="eb"><a href="{{blog}}">%s</a></p>\n    <h1>%s</h1>\n    <p class="ar-by">%s%s</p>\n  </header>\n  <figure class="ar-pic"><img src="img/%s"%s width="1000" height="750" alt="" decoding="async"></figure>\n  <div class="ar-text is-en">\n%s\n  </div>\n  <div class="ar-text is-hi" lang="hi">\n%s\n  </div>\n</article>\n<section class="jn jn-next" aria-label="More to read"><div class="bl-in"><h2 class="h2n">More to read</h2><div class="bl-list">\n%s\n</div></div></section>\n{{>visit}}\n</main>\n'
            % (p['title'], p['desc'], two('Blog', 'ब्लॉग'), two(p['title'], p['title_hi']), '<b>%s</b>' % two('Draft for approval', 'मंज़ूरी के लिए ड्राफ़्ट') if draft else '', two('ST Green Energy, ' + p['date'] + ' · %d min read' % max(1, round(p['words'] / 200)), 'ST Green Energy, ' + p['date_hi'] + ' · %d मिनट' % max(1, round(p['words'] / 200))), p['pic'], crop(p), p['en'], p['hi'], next_))
    page('blog/' + p['name'], body, '../', draft, [('Blog', SITE + 'blog'), (p['title'], SITE + 'blog/' + p['name'])])

# ---- the small pages: terms (the purchase order and its QR code point to /terms), privacy, page not found
SMALL = {}
for name, root in (('terms', ''), ('privacy', ''), ('404', '/')):
    t = read('pages', name + '.html'); meta = {k: re.search(r'<!-- %s: (.*?) -->' % k, t).group(1) for k in ('title', 'desc')}; t = re.sub(r'<!-- (title|desc): .*? -->\n', '', t)
    for k, v in dict(VERSIONS, ROOT=root or './').items(): t = t.replace('{{%s}}' % k, v)
    assert '{{' not in t
    fonts = '\n'.join(f for f in FONTS.split('\n') if 'poppins-latin-' in f and 'latin-ext' not in f or 'plex-mono-500' in f).replace('url(fonts/', 'url(%sfonts/' % root)
    SMALL[name] = ('<!DOCTYPE html>\n<html lang="en-IN">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n<title>%s</title>\n<meta name="description" content="%s">\n%s<meta name="theme-color" content="#F4F0E5">\n<link rel="icon" href="%simg/icon.svg" type="image/svg+xml">\n<style>\n%s\n%s\n</style>\n</head>\n<body>\n'
        '<header class="top"><a href="%s" aria-label="ST Green Energy, home page"><svg viewBox="%s" aria-hidden="true">%s<use href="#s7"/></svg></a><a href="%s">Back to the website</a></header>\n%s\n'
        '<footer class="end"><div><a href="%sterms">Terms and warranty</a><a href="%sprivacy">Privacy</a><span>© 2026 ST Green Energy</span></div></footer>\n</body>\n</html>\n') % (
        H.escape(meta['title']), H.escape(meta['desc']), '<meta name="robots" content="noindex">\n' if name == '404' or 'Draft' in t else '<link rel="canonical" href="%s%s">\n' % (SITE, name), root, fonts, read('pages.css').strip(), root or './', box, sym, root or './', t.strip(), root, root)
    open(os.path.join(PUB, name + '.html'), 'w', encoding='utf-8').write(SMALL[name])

# ---- for search engines: every page that is not a draft
urls = [''] + [n for n in made if n != 'index' and not made[n]['draft']] + [n for n in ('terms', 'privacy') if 'noindex' not in SMALL[n]]
open(os.path.join(PUB, 'sitemap.xml'), 'w', encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join('  <url><loc>%s%s</loc></url>\n' % (SITE, u) for u in urls) + '</urlset>\n')

# ---- the contact card a visitor saves after booking, so our calls come up with our name
from PIL import Image
im = Image.open(os.path.join(PUB, 'img', 'icon-180.png')).convert('RGBA'); bg = Image.new('RGBA', im.size, '#F4F0E5'); bg.alpha_composite(im); buf = io.BytesIO(); bg.convert('RGB').save(buf, 'JPEG', quality=86)
photo = 'PHOTO;ENCODING=b;TYPE=JPEG:' + base64.b64encode(buf.getvalue()).decode()
card_lines = ['BEGIN:VCARD', 'VERSION:3.0', 'N:;ST Green Energy;;;', 'FN:ST Green Energy', 'ORG:ST Green Energy', 'TEL;TYPE=WORK,VOICE:+919762669501', 'URL:' + SITE,
              'ADR;TYPE=WORK:;;HIG/B-175\\, Shastripuram;Agra;Uttar Pradesh;;India', '\r\n '.join(photo[i:i + 74] for i in range(0, len(photo), 74)), 'END:VCARD', '']
open(os.path.join(PUB, 'st-green-energy.vcf'), 'w', encoding='utf-8', newline='').write('\r\n'.join(card_lines))

# ---- python3 tools/build.py --preview <folder>: a copy for the preview inside Claude, which hands out packed files as text only and knows its files by their full names
if '--preview' in sys.argv:
    to = os.path.abspath(sys.argv[sys.argv.index('--preview') + 1]); shutil.rmtree(to, ignore_errors=True)
    shutil.copytree(PUB, to, ignore=shutil.ignore_patterns('_headers', '_redirects', 'robots.txt', 'sitemap.xml', '404.html', '*.bin', '*.html')); os.makedirs(os.path.join(to, 'reels'), exist_ok=True)
    for f, _ in PACKS.values():
        if any(f.split('/')[1].split('-')[0] in m['reels'] for m in made.values()): json.dump({'reel': base64.b64encode(open(os.path.join(PUB, f), 'rb').read()).decode()}, open(os.path.join(to, f[:-4] + '.json'), 'w'))
    eat = "var eat = unwrap(take);\n"; names = [v for k, v in URL.items() if v != './']
    def shown(t):
        for f, _ in PACKS.values(): t = t.replace(f, f[:-4] + '.json')
        t = t.replace(eat, eat + "        return r.json().then(function (j) { var t = atob(j.reel), b = new Uint8Array(t.length); for (var i = 0; i < t.length; i++) b[i] = t.charCodeAt(i); eat(b); });      // this copy of the page is the preview: its reels come as text\n")
        t = re.sub(r'href="((?:\.\./)?(?:%s)(?:/[\w-]+)?)(#[\w-]+)?"' % '|'.join(names), lambda m: 'href="%s.html%s"' % (m.group(1), m.group(2) or ''), t)
        return re.sub(r'<script type="speculationrules">.*?</script>\n', '', t).replace('href="../"', 'href="../index.html"').replace('href="../#', 'href="../index.html#')
    for n, m in made.items():
        os.makedirs(os.path.dirname(os.path.join(to, n)), exist_ok=True); t = shown(m['html'])
        if 'id="phone"' in t: t = t.rstrip()[:-len('</body>\n</html>')] + '<script>\n' + read('js', '_preview.js').strip() + '\n</script>\n</body>\n</html>\n'
        open(os.path.join(to, n + '.html'), 'w', encoding='utf-8').write(t)
    for n in ('terms', 'privacy'): open(os.path.join(to, n + '.html'), 'w', encoding='utf-8').write(shown(SMALL[n]))

# ---- checks: every class the markup uses has a rule or a script that reads it; every file is there; words that must not come back
bodies, scripts = ' '.join(m['body'] for m in made.values()), ' '.join(m['js'] for m in made.values())
used = set(re.findall(r'[A-Za-z_][\w-]*', ' '.join(re.findall(r'class="([^"]*)"', bodies + scripts))))
ruled = set(re.findall(r'\.([A-Za-z_][\w-]*)', re.sub(r'\{[^}]*\}', '{}', css_main))) | set(re.findall(r"['\" .]\.?([a-z][\w-]*)", scripts))
print('classes in the markup with no style rule:', sorted(c for c in used if c not in ruled and not re.search(r"['\.]%s\b" % re.escape(c), scripts)))
refs = {'st-green-energy.vcf', 'terms.html', 'privacy.html', '404.html', 'settings.js'} | {n + '.html' for n in made} | set(re.sub(r'^\.\./', '', r) for m in made.values() for r in re.findall(r'(?:img|fonts)/[\w./-]+\.\w+', m['html'])) | {'img/pillar/pre-gi.webp', 'img/pillar/000.webp'}
refs |= {'img/sky/%d-mask.webp' % (i + 1) for i in range(len(film['loops']))} | {PACKS[n][0] for m in made.values() for n in m['reels']}
have = {os.path.relpath(os.path.join(d, f), PUB) for d, _, fs in os.walk(PUB) for f in fs} - {'_headers', '_redirects', 'robots.txt', 'sitemap.xml'}
print('files missing:', sorted(refs - have)[:20], '| not used:', sorted(have - refs)[:20])
print('lines with no Hindi yet: %d' % len({x for _, x in warn}))
if warn and '--hindi' in sys.argv: print('\n'.join(sorted({x for _, x in warn})))
need = set().union(*(spoken(m['body'], m['js'], '') for m in made.values())) | {H.unescape(re.search('<title>(.*?)</title>', m['html']).group(1)) for m in made.values()}
print('Hindi that nothing uses:', sorted(k for k in HINDI if k not in need and k != HINDI[k])[:60])
words = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', bodies) + ' '.join(re.sub(r'<style>[\s\S]*?</style>', ' ', v) for v in SMALL.values()); words = re.sub(r'<[^>]+>', ' ', words)
for bad in ('in writing', 'ordinary GI', 'hot dip', '10 years product', 'first wash', '—', '–', 'lorem', 'middlemen'):
    if bad.lower() in (words + scripts + open(os.path.join(PUB, 'settings.js'), encoding='utf-8').read()).lower(): print('!! found on a page:', bad)
print(' | '.join('%s %d KB' % (n, len(m['html'].encode()) / 1024) for n, m in made.items()), '| %d files used' % len(refs))
