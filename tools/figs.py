"""Figure data for the page: where each measurement line and label sits on its render.
Points come from the 3D scenes (render/ann/*.json, projected by the same camera that made the picture);
the label wording and label positions are set here."""
import json

ANN = '/home/claude/work/render/ann/'


def load(shot):
    j = json.load(open(ANN + shot + '.json'))
    return {a['id']: a for a in j['ann']}, j['w'], j['h']


def dim(src, pid, text, ext=True, lp=None, ls=None):
    """lp, ls: where the label sits and which side of that point it hangs on, for lines too short to carry it."""
    a = src[pid]
    d = {'a': a['a'], 'b': a['b'], 't': text}
    if ext: d['pa'] = a['pa']; d['pb'] = a['pb']
    if lp: d['lp'] = list(lp); d['ls'] = ls
    return d


def spot(p, text, dx, dy, side, sub=None):
    """p: the point on the picture; (dx, dy): how far away the label sits, as a share of the picture."""
    d = {'p': [round(p[0], 4), round(p[1], 4)], 'to': [round(p[0] + dx, 4), round(p[1] + dy, 4)], 's': side, 't': text}
    if sub: d['u'] = sub
    return d


def build():
    F = {}
    s, w, h = load('plant_full')
    F['hero'] = {'k': h / w, 'items': [dim(s, 'width', '5,950 mm', ext=False)]}

    s, w, h = load('panel')
    F['panel'] = {'k': h / w, 'items': [
        dim(s, 'len', '2,382 mm'), dim(s, 'wid', '1,134 mm'),
        spot(s['cells']['p'], '132 half-cut cells', 0.0, -0.2, 't')]}

    s, w, h = load('panel_corner')
    F['corner'] = {'k': h / w, 'items': [
        spot(s['frame']['p'], 'Aluminium frame', -0.23, -0.055, 'l', '30 mm deep'),
        spot(s['glass']['p'], 'Glass on both faces', -0.16, 0.25, 'b'),
        spot(s['cell']['p'], 'N-type TOPCon cell', -0.25, 0.17, 'b')]}

    s, w, h = load('plant_bare')
    F['frame'] = {'k': h / w, 'items': [
        dim(s, 'colB', '2,400 mm'), dim(s, 'colF', '1,800 mm'), dim(s, 'width', '5,950 mm', ext=False), dim(s, 'rafter', '4,000 mm')]}

    s, w, h = load('joint')
    F['joint'] = {'k': h / w, 'items': [
        dim(s, 'web', '160 mm', ext=False, lp=(0.145, 0.555), ls='l'), dim(s, 'flange', '60 mm', ext=False, lp=(0.338, 0.598), ls='r'),
        spot(s['nut']['p'], 'SS 304 bolts', 0.2, -0.13, 'r'),
        spot(s['rafter']['p'], 'JSW Magsure ZAM', 0.14, -0.13, 'r', 'column and rafter'),
        spot(s['pbolt']['p'], 'SS 304 bolt', 0.0, 0.2, 'b')]}

    F['edge'] = {'k': 0.75, 'items': [
        spot([0.30, 0.50], 'Steel', 0.0, 0.3, 'b'),
        spot([0.26, 0.378], 'Coating', 0.0, -0.18, 't', 'zinc, aluminium, magnesium'),
        spot([0.625, 0.56], 'Cut edge', 0.115, 0.24, 'b', 'bare steel'),
        spot([0.634, 0.41], 'Protective film', 0.106, -0.21, 't', 'forms over the cut')]}

    s, w, h = load('anchor_ext')
    F['anchor'] = {'k': h / w, 'items': [
        dim(s, 'bw', '250 mm'), dim(s, 'bd', '250 mm'), dim(s, 'bh', '140 mm'),
        spot(s['block']['p'], 'Non-shrink grout', 0.14, -0.27, 't')]}

    s, w, h = load('anchor_cut')
    F['anchorCut'] = {'k': h / w, 'items': [
        spot(s['plateS']['p'], 'Base plate', 0.18, -0.2, 't', '200 × 200 mm'),
        spot(s['rod']['p'], 'Threaded rod', -0.2, 0.0, 'l'),
        spot(s['resin']['p'], 'Epoxy resin', 0.07, 0.17, 'b', 'holds the rod in the slab'),
        spot(s['slab']['p'], 'Roof slab', 0.1, -0.12, 't')]}

    s, w, h = load('cable')
    F['cable'] = {'k': h / w, 'items': [
        spot(s['cu']['p'], 'Stranded copper', 0.17, 0.085, 'r', '4 sq mm'),
        spot(s['ins']['p'], 'Make and size', 0.03, 0.2, 'b', 'printed along the cable')]}

    s, w, h = load('inverter')
    F['inverter'] = {'k': h / w, 'items': [
        spot(s['display']['p'], 'LED display', 0.0, -0.22, 't'),
        spot(s['dcsw']['p'], 'DC switch', 0.0, 0.14, 'b'),
        spot(s['ac']['p'], 'AC output', 0.0, 0.1, 'b')]}
    # the sample roof of the design software section (one camera for all its pictures)
    s, w, h = load('house')
    F['roof'] = {'k': h / w, 'items': [
        dim(s, 'lenX', '12,000 mm', ext=False), dim(s, 'lenY', '9,000 mm', ext=False),
        dim(s, 'mum', '2,700 mm'), dim(s, 'par', '900 mm', lp=(0.632, 0.853), ls='r'),
        spot(s['tank']['p'], 'Water tank', 0.03, -0.115, 't'),
        spot(s['next']['p'], 'House next door', 0.17, -0.03, 'r')]}
    # the year's sunlight on that roof, worked out for the same model (render/sunmap.py), and the place found for the table
    m = json.load(open('/home/claude/work/render/h2/map.json'))
    c = m['pts']['centre']
    best = spot(c, 'Best position', 0.0, -0.27, 't', 'most sun over the year')
    best['poly'] = [[round(q[0], 4), round(q[1], 4)] for q in m['foot']]
    F['sunmap'] = {'k': h / w, 'items': [
        spot(m['pts']['less'], 'Less sunlight', -0.046, -0.36, 't'),
        best]}
    F['layout'] = {'k': h / w, 'items': [
        spot(s['table']['p'], '10 panels, 6.25 kW', -0.01, -0.21, 't'),
        spot(s['low']['p'], 'Low edge', -0.1, 0.13, 'b', '1,700 mm above the roof'),
        spot(s['gapN']['p'], '300 mm', -0.04, 0.2, 'b', 'from the parapet')]}
    F['sun'] = {'k': h / w, 'items': [
        spot(s['table']['p'], 'No panel in shade', -0.01, -0.16, 't', '9 AM to 3 PM')]}
    return F


def js(F):
    return json.dumps(F, ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    F = build()
    print(json.dumps(F, ensure_ascii=False, indent=1)[:1500])
