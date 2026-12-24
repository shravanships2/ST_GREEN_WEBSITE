"""The labels on the pictures of the page: one at most on a picture of the plant.
Points are shares of the picture's width and height. Those of the plant come from the 3D scenes, projected by the same camera
that made the picture; where a label sits is set here."""
import json, os

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src', 'data')


def label(lines, at, side, text, sub=None):
    """lines: [x, y, x, y] from the part to the label. side: which way the label hangs from `at` (l, r, t, b, bl)."""
    d = {'lines': [[round(v, 4) for v in l] for l in lines], 'at': [round(v, 4) for v in at], 's': side, 't': text}
    if sub: d['u'] = sub
    return d


def points(name):
    return {a['id']: a.get('p') for a in json.load(open(os.path.join(DATA, name + '.json')))['ann']}


def build():
    F = {}
    F['panels'] = [label([[0.80, 0.30, 0.865, 0.0]], (0.985, -0.075), 'bl', '600 W+', '30-year output warranty')]
    F['structure'] = [label([[0.768, 0.261, 0.865, 0.0]], (0.985, -0.075), 'bl', 'JSW Magsure', '25-year design warranty')]
    F['anchor'] = [label([[0.367, 0.785, 0.43, 0.90], [0.633, 0.785, 0.57, 0.90]], (0.5, 0.955), '', 'Fischer chemical', 'Leak-proof seal')]
    c = points('cable')
    F['wire'] = [label([[c['cu'][0] - 0.022, c['cu'][1] + 0.024, 0.47, 0.905]], (0.46, 0.905), 'r', '4 sq mm minimum')]
    # the sample roof of the 3D design section (one camera for all its pictures)
    h = points('house')
    t, st, n = h['tank'], h['stair'], h['next']
    F['roof'] = [label([[t[0], t[1], t[0] + 0.02, t[1] - 0.10]], (t[0] + 0.02, t[1] - 0.10), 't', 'Tank'),
                 label([[st[0], st[1], st[0] - 0.02, st[1] + 0.33]], (st[0] - 0.02, st[1] + 0.33), 'b', 'Stair room'),
                 label([[n[0], n[1], n[0] + 0.17, n[1] - 0.03]], (n[0] + 0.17, n[1] - 0.03), 'r', 'House next door')]
    m = json.load(open(os.path.join(DATA, 'sunmap.json'))); p = m['pts']['centre']
    best = label([[p[0], p[1], p[0], p[1] - 0.25]], (p[0], p[1] - 0.25), 't', 'The sunniest spot')
    best['poly'] = [[round(q[0], 4), round(q[1], 4)] for q in m['foot']]
    F['sunmap'] = [best]
    return F


def js(F):
    return json.dumps(F, ensure_ascii=False, separators=(',', ':'))
