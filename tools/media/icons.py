"""The tab icon (the letters ST out of ST Green's own logo) and the picture that WhatsApp and Google show with a link.
Needs Chrome through Playwright, like the page tests:  python3 tools/media/icons.py"""
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); IMG = os.path.join(ROOT, 'public', 'img')
logo = json.load(open(os.path.join(ROOT, 'src', 'data', 'logo.json'))); st = logo['paths'][0]; vb = [float(v) for v in logo['viewBox'].split()]
letters = lambda fill: '<path fill="%s" d="%s"%s/>' % (fill, st['d'], (' transform="%s"' % st['transform']) if st.get('transform') else '')
# the letters stand from x 3.2 to about 120 and from y -158 to about -86 in the logo's own units
icon = lambda r: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 180"><rect width="180" height="180" rx="%d" fill="#F4F0E5"/><g transform="translate(90 90) scale(1.12) translate(-61.6 121.8)">%s</g></svg>' % (r, letters('#1B5E20'))
open(os.path.join(IMG, 'icon.svg'), 'w').write(icon(40))
full = '<svg viewBox="%s" style="height:112px;width:auto;display:block"><circle cx="231.35" cy="-118" r="40" fill="#F9B233"/>%s</svg>' % (logo['viewBox'], ''.join('<path fill="%s" d="%s"%s/>' % ('#1B5E20' if i == 0 else '#2E7D32', p['d'], (' transform="%s"' % p['transform']) if p.get('transform') else '') for i, p in enumerate(logo['paths'])))
share = """<!DOCTYPE html><meta charset="utf-8"><style>
@font-face{font-family:P;font-weight:600;src:url(file://%(r)s/public/fonts/poppins-latin-600.woff2)}@font-face{font-family:P;font-weight:400;src:url(file://%(r)s/public/fonts/poppins-latin-400.woff2)}
body{margin:0;width:1200px;height:630px;background:#F4F0E5;color:#17231B;font-family:P;position:relative;overflow:hidden}
h1{position:absolute;left:64px;top:218px;margin:0;font:600 82px/.99 P;letter-spacing:-.04em}p{position:absolute;left:66px;top:486px;margin:0;font:400 27px/1.4 P;color:#465349}
i{position:absolute;right:120px;top:52px;width:210px;height:210px;border-radius:50%%;background:#F9B233}img{position:absolute;right:-34px;top:62px;width:740px}div{position:absolute;left:62px;top:52px}
</style><i></i><img src="file://%(r)s/public/img/plant-1600.webp"><div>%(l)s</div><h1>Solar worth<br>showing off.</h1><p>Rooftop solar in Agra and Mathura</p>""" % {'r': ROOT, 'l': full}
open('/tmp/share.html', 'w').write(share); open('/tmp/icon180.html', 'w').write('<style>body{margin:0}svg{display:block;width:180px}</style>' + icon(0))
js = """const { chromium } = require('/opt/npm-tools/node_modules/playwright');(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--force-color-profile=srgb']});
for(const [s,o,w,h,t] of [['/tmp/share.html','%(i)s/share.jpg',1200,630,'jpeg'],['/tmp/icon180.html','%(i)s/icon-180.png',180,180,'png']]){const p=await b.newPage({viewport:{width:w,height:h}});await p.goto('file://'+s);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.screenshot(t==='jpeg'?{path:o,type:t,quality:86}:{path:o});}await b.close();})();""" % {'i': IMG}
open('/tmp/icons.cjs', 'w').write(js); subprocess.run(['node', '/tmp/icons.cjs'], check=True)
