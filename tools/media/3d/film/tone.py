"""Linear light to picture, the same curve for the wide picture, the flight and the film; the page's ivory behind it."""
import ctypes, numpy as np, OpenEXR
fx = ctypes.CDLL('/home/claude/work/render/z4/fx.so'); FP = ctypes.POINTER(ctypes.c_float); BP = ctypes.POINTER(ctypes.c_uint8)
EV, CON, SAT = -0.20, 1.42, 1.26; LIFT = np.array([0.018, 0.020, 0.020], np.float32); GAIN = np.array([1.035, 1.012, 0.965], np.float32)
IV = np.array([229, 240, 244], np.float32)
ptr = lambda a: a.ctypes.data_as(FP)
def rd(p):
    ch = OpenEXR.File(p).channels(); a = ch['RGBA'].pixels if 'RGBA' in ch else np.stack([ch[k].pixels for k in 'RGBA'], -1); return a.astype(np.float32)
def film(lin, ev=EV, con=CON, sat=SAT):
    lin = np.ascontiguousarray(lin, np.float32); o = np.empty(lin.shape, np.uint8); fx.film(ptr(lin), o.ctypes.data_as(BP), ctypes.c_long(lin.shape[1]), ctypes.c_long(lin.shape[0]), ctypes.c_float(ev), ctypes.c_float(con), ctypes.c_float(sat), ptr(LIFT), ptr(GAIN)); return o
def cut(lin, al, **k):
    """The things in the picture, tone mapped, on nothing: colour and how much of each point they cover."""
    al = np.clip(al, 0, 1); return film(lin / np.maximum(al, 1e-3)[..., None], **k).astype(np.float32), al
def on_ivory(rgba, **k):
    c, a = cut(rgba[..., :3], rgba[..., 3], **k); a = a[..., None]; return c * a + IV * (1 - a)
def calm(r, s=0.62):
    """Silhouettes against the empty background carry the grain of few samples: a touch of blur right at them, nowhere else."""
    import cv2
    a = np.clip(r[..., 3], 0, 1); e = cv2.dilate(((a > 0.004) & (a < 0.996)).astype(np.uint8), np.ones((3, 3), np.uint8)); e = np.clip(cv2.GaussianBlur(e.astype(np.float32), (0, 0), 0.8) * 1.4, 0, 1)[..., None]
    return r * (1 - e) + cv2.GaussianBlur(r, (0, 0), s) * e
