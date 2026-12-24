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
    F['structure'] = [label([[0.768, 0.261, 0.865, 0.0]], (0.985, -0.075), 'bl', 'JSW Magsure ZAM', '25-year design warranty')]
    F['anchor'] = [label([[0.367, 0.785, 0.43, 0.90], [0.633, 0.785, 0.57, 0.90]], (0.5, 0.955), '', 'Fischer chemical', 'Leak-proof seal')]
    c = points('cable')
    F['wire'] = [label([[c['cu'][0] - 0.022, c['cu'][1] + 0.024, 0.47, 0.905]], (0.46, 0.905), 'r', '4 sq mm minimum')]
    return F


def js(F):
    return json.dumps(F, ensure_ascii=False, separators=(',', ':'))
