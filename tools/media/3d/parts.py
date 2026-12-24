"""The ST Green plant, part by part, true to size (mm).
ASK 160 ZAM prefabricated kit (columns C 160x60x2 ZAM, rafters lipped C 75x40x15x1.6 ZAM, hat purlins 70 high galvalume,
side bracing angle 32x32x3 hot dip, rear bracing lipped C 75x40x15x1.6 ZAM, base plates 200x200x5, SS 304 bolts),
civil blocks 250x250x140, Adani 625 W panels 2382 x 1134 x 30.
World axes: X across the table, Y from the front (low) edge to the back, Z up."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from lib import *

T = math.atan(600.0 / 2732.0)
U = (math.cos(T), math.sin(T)); N = (-math.sin(T), math.cos(T))
PLATE = 5.0
R0 = (0.0, PLATE + 1800.0 + 15.0)
PL, PW, PT = 2382.0, 1134.0, 30.0
GAP = 25.0
COL_BACK_Y = 2732.0
PURLINS = (100.0, 1500.0, 2500.0, 3900.0)
BLOCK = (125.0, 125.0, 140.0)                  # civil block: half of 250 across, half of 250 along, height
ROWS = (800.0, 3200.0)
TEX = '/home/claude/work/render/tex'


def at(a, m=0.0):
    """Point of the frame, a mm along the rafter from its low end, m mm above the rafter top: (y, z)."""
    return (R0[0] + (a - 600.0) * U[0] + m * N[0], R0[1] + (a - 600.0) * U[1] + m * N[1])


EY = (0.0, U[0], U[1]); EZ = (0.0, N[0], N[1])


# ---------------------------------------------------------------- textures
def cell_texture(path, ppm=4, back=False, far=False):
    """Front (or back) of the laminate: 132 half-cut cells, 6 across x 22 along, 16 busbars a cell."""
    gw, gl = PW - 18.0, PL - 18.0
    W, H = int(gw * ppm), int(gl * ppm)
    gapc = ((58, 66, 78) if not far else (78, 92, 116)) if not back else (74, 82, 92)
    im = Image.new('RGB', (W, H), gapc)
    d = ImageDraw.Draw(im)
    cw, ch = 182.2, 105.0
    gx, gy, mid = (1.6, 1.0, 12.0) if not far else (3.4, 3.0, 14.0)
    mx = (gw - 6 * cw - 5 * gx) / 2
    ch = ch if not far else (gl - 20 * gy - mid - 20.0) / 22
    my = (gl - 22 * ch - 20 * gy - mid) / 2
    rng = np.random.RandomState(7)
    for r in range(22):
        y0 = my + r * ch + (r - (1 if r >= 11 else 0)) * gy + (mid if r >= 11 else 0)
        for c in range(6):
            x0 = mx + c * (cw + gx)
            j = int(rng.randint(-3, 4))
            base = (9 + j, 16 + j, 34 + j) if not back else (30 + j, 36 + j, 48 + j)
            d.rectangle([x0 * ppm, y0 * ppm, (x0 + cw) * ppm - 1, (y0 + ch) * ppm - 1], fill=base)
            if ppm >= 2 and not far:
                bb = (64, 76, 98) if not back else (96, 104, 116)
                for k in range(16):
                    xb = (x0 + cw * (k + 0.5) / 16) * ppm
                    d.line([xb, y0 * ppm, xb, (y0 + ch) * ppm - 1], fill=bb, width=1 if ppm < 6 else 2)
    im.save(path)
    return path


def print_texture(path, text, fg=(236, 236, 230), bg=(18, 18, 18), w=2400, h=292, size=40, vpos=0.86):
    im = Image.new('RGB', (w, h), bg)
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', size)
    tw = d.textlength(text, font=f)
    x = 330
    while x < w:
        d.text((x, h * vpos), text, font=f, fill=fg, anchor='lm'); x += tw + 260
    im = im.transpose(Image.FLIP_TOP_BOTTOM)
    im.save(path)
    return path


# ---------------------------------------------------------------- materials
def materials(ppm=1, far=False):
    os.makedirs(TEX, exist_ok=True)
    M = {}
    M['zam'] = mat_metal('zam', (0.50, 0.52, 0.545), rough=0.47, bump=0.12)
    M['galvalume'] = mat_metal('galvalume', (0.74, 0.75, 0.76), rough=0.36, spangle=0.10, scale=420.0)
    M['hdg'] = mat_metal('hdg', (0.69, 0.70, 0.71), rough=0.40, spangle=0.20, scale=85.0)
    M['ss'] = mat_metal('ss', (0.82, 0.82, 0.81), rough=0.20)
    M['plate'] = mat_metal('plate', (0.66, 0.68, 0.70), rough=0.32)
    M['alu'] = mat_metal('alu', (0.80, 0.81, 0.82), rough=0.30)
    M['grout'] = mat_concrete('grout', (0.40, 0.41, 0.41), scale=55.0, contrast=0.14, bump=0.35)
    M['slabtop'] = mat_concrete('slabtop', (0.50, 0.485, 0.455), scale=6.0, contrast=0.10, bump=0.25)
    M['slabcut'] = mat_concrete('slabcut', (0.44, 0.43, 0.41), scale=40.0, contrast=0.14, bump=0.3, pebbles=0.75)
    f = os.path.join(TEX, 'cells_%d%s.png' % (ppm, 'f' if far else '')); b = os.path.join(TEX, 'cellsback_%d.png' % ppm)
    if not os.path.exists(f): cell_texture(f, ppm, far=far)
    if not os.path.exists(b): cell_texture(b, ppm, back=True)
    M['glass'] = mat_image('glass', f, rough=0.2, coat=float(os.environ.get('COAT', 0.55)), spec=0.3)
    M['fg'] = (0.93, 0.93, 0.90)
    M['glassback'] = mat_image('glassback', b, rough=0.16, coat=0.6)
    M['lam'] = mat_plain('lam', (0.03, 0.04, 0.06), rough=0.2)
    M['jbox'] = mat_plain('jbox', (0.02, 0.02, 0.02), rough=0.45)
    M['rebar'] = mat_metal('rebar', (0.20, 0.17, 0.15), rough=0.62)
    M['resin'] = mat_plain('resin', (0.86, 0.56, 0.12), rough=0.38, coat=0.4)
    M['copper'] = mat_metal('copper', (0.93, 0.56, 0.38), rough=0.26)
    M['white'] = mat_plain('white', (0.90, 0.90, 0.885), rough=0.36, coat=0.25)
    M['dark'] = mat_plain('dark', (0.035, 0.038, 0.042), rough=0.28, coat=0.5)
    M['grey'] = mat_plain('grey', (0.34, 0.35, 0.36), rough=0.5)
    return M


# ---------------------------------------------------------------- panel
def panel(name, O, M, ex=(1, 0, 0), ey=EY, ez=EZ, back=True):
    O = np.array(O, float); ex = unit(ex); ey = unit(ey); ez = unit(ez)
    W_ = lambda x, y, z: O + ex * x + ey * y + ez * z
    obs = []
    prof = [(0, 0), (28, 0), (28, 1.8), (10, 1.8), (10, 30), (0, 30)]
    vs, fs = [], []
    for (w, h) in prof:
        for (x, y) in ((w, w), (PW - w, w), (PW - w, PL - w), (w, PL - w)):
            vs.append(W_(x, y, h))
    n = len(prof)
    for k in range(n):
        k2 = (k + 1) % n
        for j in range(4):
            j2 = (j + 1) % 4
            fs.append([k * 4 + j, k * 4 + j2, k2 * 4 + j2, k2 * 4 + j])
    obs.append(new_obj(name + '_frame', vs, fs, M['alu']))
    # laminate: 2 mm glass, cells, 2 mm glass
    obs.append(box(name + '_lam', (9, 9, 23.6), (PW - 9, PL - 9, 28.4), M['lam'], O, ex, ey, ez))
    q = [W_(9, 9, 28.5), W_(PW - 9, 9, 28.5), W_(PW - 9, PL - 9, 28.5), W_(9, PL - 9, 28.5)]
    obs.append(new_obj(name + '_glass', q, [[0, 1, 2, 3]], M['glass'], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], fix=False))
    if back:
        q = [W_(9, 9, 23.5), W_(PW - 9, 9, 23.5), W_(PW - 9, PL - 9, 23.5), W_(9, PL - 9, 23.5)]
        obs.append(new_obj(name + '_back', q, [[3, 2, 1, 0]], M['glassback'], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], fix=False))
        for i in range(3):
            cx = PW * (1 + 2 * i) / 6
            obs.append(box(name + '_jb%d' % i, (cx - 35, PL / 2 - 26, 3.5), (cx + 35, PL / 2 + 26, 23.5), M['jbox'], O, ex, ey, ez))
    return obs


# ---------------------------------------------------------------- structure
def col_centre(xf, side):
    return xf - side * 30.0


def frame(xf, side, M, blocks=True, tag=''):
    """One frame: front and back column, rafter, side bracing, plates, blocks, bolts. side +1: rafter on +X of the web."""
    obs = []
    sx = (side, 0, 0)
    for nm, yc, hgt in (('F', 0.0, 1800.0), ('B', COL_BACK_Y, 2400.0)):
        obs.append(prism('col%s%s' % (nm, tag), sec_c(160, 60, 2), hgt, (xf, yc, PLATE), (0, 0, 1), (0, 1, 0), (-side, 0, 0), M['zam']))
        cx = col_centre(xf, side)
        obs.append(box('plate%s%s' % (nm, tag), (cx - 100, yc - 100, 0), (cx + 100, yc + 100, PLATE), M['plate']))
        if blocks:
            obs.append(box('block%s%s' % (nm, tag), (cx - BLOCK[0], yc - BLOCK[1], 0), (cx + BLOCK[0], yc + BLOCK[1], BLOCK[2]), M['grout']))
    y0, z0 = at(0, -37.5)
    obs.append(prism('rafter' + tag, sec_c(75, 40, 1.6, lip=15), 4000.0, (xf, y0, z0), EY, EZ, sx, M['zam']))
    for a_col in (600.0, 3400.0):
        for da in (-32.0, 32.0):
            y, z = at(a_col + da, -37.5)
            obs += bolt('rb' + tag, (xf + side * 1.6, y, z), sx, M['ss'], 10, nut_side=True, grip=3.6)
    # side bracing: back column 700 below its top, to the rafter 700 before that column
    A = np.array([COL_BACK_Y, PLATE + 2400.0 - 700.0]); yb, zb = at(3400.0 - 700.0, -37.5); B = np.array([yb, zb])
    L = float(np.linalg.norm(B - A)); d = (B - A) / L; pn = np.array([-d[1], d[0]])
    O = (xf + side * 1.7, A[0] - pn[0] * 16 - d[0] * 30, A[1] - pn[1] * 16 - d[1] * 30)
    obs.append(prism('sbr' + tag, sec_angle(32, 3), L + 60, O, (0, d[0], d[1]), (0, pn[0], pn[1]), sx, M['hdg']))
    for P in (A, B):
        obs += bolt('sb' + tag, (xf + side * 4.8, P[0], P[1]), sx, M['ss'], 10)
    return obs


def structure(M, frames=((-2250.0, 1), (0.0, 1), (2250.0, -1)), line=5950.0, pieces=2, blocks=True):
    obs = []
    for i, (xf, side) in enumerate(frames):
        obs += frame(xf, side, M, blocks, tag=str(i))
    # hat purlins on four lines, two pieces lapped 150 over the middle frame
    hat = sec_hat()
    for li, a in enumerate(PURLINS):
        if pieces == 2:
            segs = [(-line / 2, 75.0, 0.0), (-75.0, line / 2, 0.95)]
        else:
            segs = [(-line / 2, line / 2, 0.0)]
        for si, (x0, x1, lift) in enumerate(segs):
            y, z = at(a, lift)
            obs.append(prism('purlin%d_%d' % (li, si), hat, x1 - x0, (x0, y, z), (1, 0, 0), EY, EZ, M['galvalume']))
        for (xf, side) in frames:
            for du in (-38.0, 38.0):
                y, z = at(a + du, 1.9)
                obs += bolt('pb', (xf + side * 20.0, y, z), EZ, M['ss'], 10, washer=True)
    # rear bracing, one a bay, on the back faces of the back columns
    yb = COL_BACK_Y + 80.0
    for i in range(len(frames) - 1):
        (xa, sa), (xb, sb) = frames[i], frames[i + 1]
        P0 = np.array([col_centre(xa, sa), PLATE + 2400.0 - 80.0 - 1090.0]); P1 = np.array([col_centre(xb, sb), PLATE + 2400.0 - 80.0])
        L = float(np.linalg.norm(P1 - P0)); d = (P1 - P0) / L; pn = np.array([-d[1], d[0]])
        O = (P0[0] - d[0] * 45, yb, P0[1] - d[1] * 45)
        obs.append(prism('rear%d' % i, sec_c(75, 40, 1.6, lip=15), L + 90, O, (d[0], 0, d[1]), (pn[0], 0, pn[1]), (0, 1, 0), M['zam']))
        for P in (P0, P1):
            obs += bolt('rrb', (P[0], yb + 1.6, P[1]), (0, 1, 0), M['ss'], 10)
    return obs


def panels(M, n=5, skip=()):
    obs = []
    for r, c in enumerate(ROWS):
        y, z = at(c - PL / 2, 71.0)
        for i in range(n):
            if (r, i) in skip: continue
            x0 = (i - (n - 1) / 2) * (PW + GAP) - PW / 2
            obs += panel('p%d_%d' % (r, i), (x0, y, z), M)
    return obs


def plinth(M, x=3300.0, y0=-1250.0, y1=3950.0, th=170.0):
    obs = [box('slab', (-x, y0, -th), (x, y1, -14), M['slabcut']),
           box('slabtop', (-x, y0, -14), (x, y1, 0), M['slabtop'])]
    return obs


def table_bounds(n=5, line=5950.0):
    """Corner points that frame the whole table (for the camera)."""
    pts = []
    w = max(line / 2, (n * (PW + GAP) - GAP) / 2)
    for a, m in ((ROWS[0] - PL / 2, 101.0), (ROWS[1] + PL / 2, 101.0)):
        y, z = at(a, m)
        pts += [(-w, y, z), (w, y, z)]
    pts += [(-w, -150, 0), (w, -150, 0), (-w, COL_BACK_Y + 150, 0), (w, COL_BACK_Y + 150, 0)]
    return pts


# ---------------------------------------------------------------- one column foot, chemically anchored
def anchor(M, cut=False, col_h=400.0):
    """Plate centre at the origin, the open side of the column towards +X. cut: the block lifted away and the slab
    sectioned on the plane through two anchors (x = 75)."""
    obs = []
    S = 250.0
    slab = box('aslab', (-S, -S, -150), (S, S, -10), M['slabcut'])
    top = box('atop', (-S, -S, -10), (S, S, 0), M['slabtop'])
    holes = lambda: [cyl('hole', (sx * 75.0, sy * 75.0, -108), (0, 0, 1), 112, 11.0, None, 28) for sx in (-1, 1) for sy in (-1, 1)]
    if cut:
        for ob in (slab, top):
            boolean(ob, holes() + [box('cutter', (75, -S - 5, -160), (S + 20, S + 5, 20), None)])
    for y in (-190.0, 0.0, 190.0):
        obs.append(cyl('rbx', (-S - 0.4, y, -122), (1, 0, 0), (75 if cut else S) + S + 0.8, 5.0, M['rebar'], 18))
    for x in (-190.0, 0.0):
        obs.append(cyl('rby', (x, -S - 0.4, -111), (0, 1, 0), 2 * S + 0.8, 5.0, M['rebar'], 18))
    # anchors: threaded rod M12, washer, nut; epoxy resin round the rod in the drilled hole
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = (sx * 75.0, sy * 75.0)
            obs.append(cyl('rod', (p[0], p[1], -101), (0, 0, 1), 133, 6.0, M['ss'], 22))
            obs.append(cyl('wash', (p[0], p[1], PLATE), (0, 0, 1), 2.5, 12.0, M['ss'], 28))
            obs.append(cyl('nut', (p[0], p[1], PLATE + 2.5), (0, 0, 1), 10.0, 19.0 / math.sqrt(3), M['ss'], 6))
            if cut:
                res = cyl('resin', (p[0], p[1], -107.9), (0, 0, 1), 107.9, 10.95, M['resin'], 28)
                cutters = [cyl('rc', (p[0], p[1], -100.9), (0, 0, 1), 120, 6.05, None, 22)]
                if sx > 0:
                    cutters.append(box('cutter', (75, -S - 5, -160), (S + 20, S + 5, 20), None))
                boolean(res, cutters)
    obs.append(box('aplate', (-100, -100, 0), (100, 100, PLATE), M['plate']))
    obs.append(prism('acol', sec_c(160, 60, 2), col_h, (-30, 0, PLATE), (0, 0, 1), (0, 1, 0), (1, 0, 0), M['zam']))
    if not cut:
        obs.append(box('ablock', (-125, -125, 0), (125, 125, 140), M['grout']))
    return obs


# ---------------------------------------------------------------- cable ends
def cable(name, O, direction, M, colour, text, length=150.0, strip=15.0, od=5.8):
    """A 4 sq mm cable lying along direction, its stripped end at O."""
    O = np.array(O, float); ax = unit(direction)
    ref = np.array([0, 0, 1.0]); eu = unit(np.cross(ax, ref)); ev = np.cross(ax, eu)
    path = os.path.join(TEX, 'print_%s.png' % name)
    print_texture(path, text, bg=tuple(int(c * 255) for c in colour))
    m = mat_image('ins_' + name, path, rough=0.42, coat=0.15)
    obs = [tube_uv(name + '_ins', O + ax * strip, ax, length, od / 2, m, 48, urep=length / 150.0)]
    ins = mat_plain('insend_' + name, tuple(c * 0.8 for c in colour), rough=0.5)
    ring = [(od / 2 * math.cos(2 * math.pi * k / 48), od / 2 * math.sin(2 * math.pi * k / 48)) for k in range(48)]
    obs.append(prism(name + '_face', ring, 0.05, O + ax * (strip - 0.05), ax, eu, ev, ins))
    # 37 strands, laid with a slight twist
    r = 0.165
    pos = [(0.0, 0.0)]
    for ringi, n in ((1, 6), (2, 12), (3, 18)):
        for k in range(n):
            a = 2 * math.pi * k / n + ringi * 0.3
            pos.append((ringi * 2 * r * 1.02 * math.cos(a), ringi * 2 * r * 1.02 * math.sin(a)))
    rng = np.random.RandomState(3)
    for i, (px, py) in enumerate(pos):
        rad = math.hypot(px, py); a0 = math.atan2(py, px)
        pts = []
        for s in np.linspace(0, strip + 3, 9):
            tw = -0.9 * (1 - s / (strip + 3))            # twist, opening a little at the cut end
            fan = 1.0 + 0.16 * (1 - s / (strip + 3)) ** 2
            a = a0 + tw
            q = O + ax * s + eu * (rad * fan * math.cos(a)) + ev * (rad * fan * math.sin(a))
            pts.append(q)
        pts[0] = pts[0] + ax * float(rng.uniform(0, 0.5))
        obs.append(strand(name + '_s%d' % i, pts, r, M['copper']))
    return obs


# ---------------------------------------------------------------- string inverter (representative, no maker's marks)
def inverter(M, W=360.0, H=263.0, D=125.5):
    """Front towards -Y, centred on x = 0, bottom at z = 0, back at y = 0."""
    obs = []
    shell = rounded_rect(W, H, 26, 8)
    obs.append(prism('inv_shell', shell, 78.0, (0, -D, H / 2), (0, 1, 0), (1, 0, 0), (0, 0, 1), M['white']))
    face = rounded_rect(W - 16, H - 16, 20, 8)
    obs.append(prism('inv_face', face, 3.0, (0, -D - 2.2, H / 2), (0, 1, 0), (1, 0, 0), (0, 0, 1), M['white']))
    back = rounded_rect(W - 44, H - 30, 10, 4)
    obs.append(prism('inv_back', back, D - 78.0 - 8, (0, -D + 78.0, H / 2), (0, 1, 0), (1, 0, 0), (0, 0, 1), M['grey']))
    for i in range(22):   # cooling fins
        x = -W / 2 + 30 + i * (W - 60) / 21
        obs.append(box('fin', (x - 1.4, -D + 78.0, 14), (x + 1.4, -6, H - 14), M['grey']))
    obs.append(box('wallplate', (-W / 2 + 40, -6, 30), (W / 2 - 40, 0, H - 30), M['grey']))
    # display window and status light
    win = rounded_rect(86, 26, 8, 5)
    obs.append(prism('inv_win', win, 1.2, (W / 2 - 78, -D - 3.6, 52), (0, 1, 0), (1, 0, 0), (0, 0, 1), M['dark']))
    led = mat_plain('led', (0.2, 0.9, 0.45), rough=0.3)
    obs.append(cyl('inv_led', (W / 2 - 132, -D - 3.7, 52), (0, 1, 0), 1.3, 3.2, led, 20))
    # underside: DC switch, DC connectors, communication, AC connector
    yb = -D + 40
    obs.append(cyl('dcsw_base', (-W / 2 + 62, yb, -3), (0, 0, 1), 3, 21, M['dark'], 32))
    obs.append(cyl('dcsw', (-W / 2 + 62, yb, -22), (0, 0, 1), 19, 15, M['dark'], 32))
    obs.append(box('dcsw_grip', (-W / 2 + 62 - 4, yb - 19, -30), (-W / 2 + 62 + 4, yb + 19, -22), M['dark']))
    for i in range(2):
        obs.append(cyl('dc%d' % i, (-W / 2 + 128 + i * 30, yb, -26), (0, 0, 1), 26, 8.5, M['dark'], 24))
    obs.append(cyl('com', (W / 2 - 150, yb, -40), (0, 0, 1), 40, 10, M['white'], 24))
    obs.append(cyl('ac_base', (W / 2 - 70, yb, -10), (0, 0, 1), 10, 17, M['dark'], 32))
    obs.append(cyl('ac', (W / 2 - 70, yb, -38), (0, 0, 1), 28, 13, M['dark'], 32))
    return obs


# ---------------------------------------------------------------- a cut piece of the column channel, with its bolts
def channel_piece(M, L=330.0):
    """C 160 x 60 x 2 standing on its end at the origin, open side towards -X; an M10 bolt set beside it."""
    obs = [prism('piece', sec_c(160, 60, 2), L, (30, 0, 0), (0, 0, 1), (0, 1, 0), (-1, 0, 0), M['zam'])]
    # M10 x 20 bolt with washer and nut, standing on its head
    bx, by = -95.0, -150.0
    obs.append(cyl('b_head', (bx, by, 0), (0, 0, 1), 6.4, 16 / math.sqrt(3), M['ss'], 6))
    obs.append(cyl('b_wash', (bx, by, 6.4), (0, 0, 1), 2.0, 10.5, M['ss'], 28))
    obs.append(cyl('b_shank', (bx, by, 8.4), (0, 0, 1), 20, 5.0, M['ss'], 20))
    obs.append(cyl('b_nut', (bx, by, 15.5), (0, 0, 1), 8.0, 16 / math.sqrt(3), M['ss'], 6))
    obs.append(cyl('n2', (bx + 40, by + 26, 0), (0, 0, 1), 8.0, 16 / math.sqrt(3), M['ss'], 6))
    obs.append(cyl('n2h', (bx + 40, by + 26, -0.1), (0, 0, 1), 8.3, 4.6, M['dark'], 18))
    return obs
