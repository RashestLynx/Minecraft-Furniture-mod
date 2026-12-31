"""The shape of every piece of furniture, once, for both editions. Boxes are (from, to, texture, {face: other texture}).
Everything faces north: the front is at z = 0. The fridge and the freezer are the ones from Living Seasons."""
import math, random
import numpy as np
from PIL import Image

random.seed(4)
HEX = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def panel(base, edge=None, n=3):
    im = Image.new('RGB', (16, 16)); b = HEX(base)
    for y in range(16):
        for x in range(16):
            d = random.randint(-n, n); im.putpixel((x, y), tuple(max(0, min(255, c + d)) for c in b))
    if edge:
        for i in range(16):
            for p in ((0, i), (15, i)): im.putpixel(p, HEX(edge))
    return im


def flake(im, cx, cy, col):
    for dy, row in enumerate(('...#...', '.#.#.#.', '..###..', '#######', '..###..', '.#.#.#.', '...#...')):
        for dx, c in enumerate(row):
            if c == '#': im.putpixel((cx + dx - 3, cy + dy - 3), HEX(col))


# ---------------------------------------------------------------- textures of our own
FRIDGE_TEX = {'white': panel('e4e8ea'), 'door': panel('eef1f3', 'cfd6da'), 'badge': panel('eef1f3', 'cfd6da'), 'inside': panel('d3e4ee'),
              'shelf': panel('a9cfe3'), 'handle': panel('7d868c', n=5), 'foot': panel('4a5257'), 'blue': panel('cfe3f0'),
              'blue_door': panel('dcebf5', 'b4cfe0'), 'frost': panel('a8d4f5', n=14)}
FRIDGE_TEX['blue_left'] = panel('dcebf5'); FRIDGE_TEX['blue_right'] = panel('dcebf5')
for i in range(16):
    FRIDGE_TEX['blue_left'].putpixel((15, i), HEX('b4cfe0')); FRIDGE_TEX['blue_right'].putpixel((0, i), HEX('b4cfe0'))
flake(FRIDGE_TEX['blue_left'], 7, 9, '3f8fd0'); flake(FRIDGE_TEX['blue_right'], 8, 9, '3f8fd0')
flake(FRIDGE_TEX['badge'], 10, 5, '5aa9dc'); flake(FRIDGE_TEX['blue_door'], 8, 9, '3f8fd0')
OWN = {**{'fridge_' + k: v for k, v in FRIDGE_TEX.items()}, 'shade': panel('d8c9a6', n=4), 'shade_lit': panel('ffe9b0', n=5),
       'candle': panel('efe6d0', n=4), 'flame': panel('ffc83c', n=22)}

F = lambda a, b, t, **k: (a, b, t, k)
whole = lambda bs: [(a, b, t, k, {}) for a, b, t, k in bs]


def split(boxes, axis, lo, tall=False):
    """One block's share of a shape that is two blocks big along an axis."""
    low, high = {0: ('west', 'east'), 1: ('down', 'up')}[axis]; out = []
    for a, b, t, k in boxes:
        p, q = max(a[axis], lo), min(b[axis], lo + 16)
        if q <= p: continue
        a2, b2 = list(a), list(b); a2[axis] = p - lo; b2[axis] = q - lo
        out.append((tuple(a2), tuple(b2), t, k, {high: b[axis] > lo + 16, low: a[axis] < lo}))
    return out


def legs(x0, z0, x1, z1, w, h, t='wood'):
    return [F((x, 0, z), (x + w, h, z + w), t) for x in (x0, x1 - w) for z in (z0, z1 - w)]


# ---------------------------------------------------------------- fridge and freezer
_f = lambda bs: [(a, b, 'fridge_' + t, {f: 'fridge_' + x for f, x in k.items()}) for a, b, t, k in bs]
fridge_shut = _f([F((0,1,3),(16,32,16),'white'),F((1,0,4),(15,1,15),'foot'),F((0,1,1),(16,20,3),'door'),F((0,21,1),(16,32,3),'door',north='badge'),F((0,20,2),(16,21,3),'handle'),F((13,11,0),(14,19,1),'handle'),F((13,22,0),(14,28,1),'handle')])
fridge_open = _f([F((1,0,4),(15,1,15),'foot'),F((0,1,15),(16,32,16),'white',north='inside'),F((0,1,3),(1,32,15),'white',east='inside'),F((15,1,3),(16,32,15),'white',west='inside'),F((1,1,3),(15,2,15),'inside'),F((1,31,3),(15,32,15),'white',down='inside'),
  F((1,8,4),(15,9,15),'shelf'),F((1,14,4),(15,15,15),'shelf'),F((1,20,3),(15,21,15),'white',up='inside',down='inside'),F((1,26,4),(15,27,15),'shelf'),
  F((0,1,-13),(2,20,3),'door',east='inside'),F((0,21,-13),(2,32,3),'door',west='badge',east='inside'),F((2,4,-12),(4,6,2),'shelf'),F((2,12,-12),(4,14,2),'shelf'),F((2,24,-12),(4,26,2),'shelf'),F((-1,11,-11),(0,19,-10),'handle'),F((-1,22,-11),(0,28,-10),'handle')])
freezer_shut = _f([F((1,0,2),(15,1,15),'foot'),F((0,1,1),(16,12,16),'blue',north='blue_door'),F((0,12,1),(16,13,16),'handle'),F((0,13,1),(16,16,16),'blue'),F((5,13,0),(11,14,1),'handle')])
freezer_open = _f([F((1,0,2),(15,1,15),'foot'),F((0,1,1),(16,13,2),'blue',north='blue_door',south='inside'),F((0,1,15),(16,13,16),'blue',north='inside'),F((0,1,2),(1,13,15),'blue',east='inside'),F((15,1,2),(16,13,15),'blue',west='inside'),F((1,1,2),(15,8,15),'frost'),
  F((0,13,13),(16,28,16),'blue',north='inside'),F((5,27,12),(11,28,13),'handle')])
# Two freezers side by side, 32 wide. "left" is Java's word for the low end of x.
big_shut = _f([F((1,0,2),(31,1,15),'foot'),F((0,1,1),(16,12,16),'blue',north='blue_left'),F((16,1,1),(32,12,16),'blue',north='blue_right'),F((0,12,1),(32,13,16),'handle'),F((0,13,1),(32,16,16),'blue'),F((11,13,0),(21,14,1),'handle')])
big_open = _f([F((1,0,2),(31,1,15),'foot'),F((0,1,1),(16,13,2),'blue',north='blue_left',south='inside'),F((16,1,1),(32,13,2),'blue',north='blue_right',south='inside'),F((0,1,15),(32,13,16),'blue',north='inside'),F((0,1,2),(1,13,15),'blue',east='inside'),F((31,1,2),(32,13,15),'blue',west='inside'),F((1,1,2),(31,8,15),'frost'),
  F((0,13,13),(32,28,16),'blue',north='inside'),F((11,27,12),(21,28,13),'handle')])
# The doors on their own, shut, so that they can swing. Fridge: hinge at x 1, z 2. Freezer lid: hinge at y 14.5, z 14.5.
fridge_door = _f([F((0,1,1),(16,20,3),'door',south='inside'),F((0,21,1),(16,32,3),'door',north='badge',south='inside'),F((0,20,2),(16,21,3),'handle'),
  F((1,4,3),(15,6,5),'shelf'),F((1,12,3),(15,14,5),'shelf'),F((1,24,3),(15,26,5),'shelf'),F((13,11,0),(14,19,1),'handle'),F((13,22,0),(14,28,1),'handle')])
freezer_lid = _f([F((0,13,1),(16,16,16),'blue',down='inside'),F((5,13,0),(11,14,1),'handle')])
big_lid = _f([F((0,13,1),(32,16,16),'blue',down='inside'),F((11,13,0),(21,14,1),'handle')])


def half(boxes, side):
    """One block of a large freezer, without the faces nobody sees where the halves touch."""
    return [(a, b, t, k, {**cut, **({'east': True} if side == 0 and b[0] == 16 else {}), **({'west': True} if side and a[0] == 0 else {})}) for a, b, t, k, cut in split(boxes, 0, side)]


# An open one has no door: that is drawn on its own.
COLD = {'fridge_lower': split(fridge_shut, 1, 0), 'fridge_upper': split(fridge_shut, 1, 16), 'fridge_lower_open': split(fridge_open[:10], 1, 0), 'fridge_upper_open': split(fridge_open[:10], 1, 16),
        'freezer': whole(freezer_shut), 'freezer_open': whole(freezer_open[:-2])}
for n, bs in (('', big_shut), ('_open', big_open[:-2])):
    COLD['freezer_left' + n] = half(bs, 0); COLD['freezer_right' + n] = half(bs, 16)
DOORS = {'fridge_door': whole(fridge_door), 'freezer_lid': whole(freezer_lid), 'freezer_left_lid': half(big_lid, 0), 'freezer_right_lid': half(big_lid, 16)}

# ---------------------------------------------------------------- furniture. Parts that come and go are kept apart.
# Left and right are those of somebody sitting on it, so left is the low end of x.
COUCH = {
    'base': [F((1,0,2),(3,2,4),'foot'),F((13,0,2),(15,2,4),'foot'),F((1,0,13),(3,2,15),'foot'),F((13,0,13),(15,2,15),'foot'),
             F((0,2,1),(16,6,16),'wool'),F((0,6,.5),(16,9,12),'wool'),F((0,6,12),(16,17,16),'wool')],
    'arm_left': [F((0,2,0),(3,13,12),'wool')],
    'arm_right': [F((13,2,0),(16,13,12),'wool')],
    'back_left': [F((0,6,0),(4,17,12),'wool')],
    'back_right': [F((12,6,0),(16,17,12),'wool')],
}
CHAIR = legs(2,2,14,14,2,8) + [F((2,8,2),(14,10,14),'wood'),F((2,10,12),(4,21,14),'wood'),F((12,10,12),(14,21,14),'wood'),F((4,12,12.5),(12,15,13.5),'wood'),F((4,17,12.5),(12,20,13.5),'wood')]
TABLE = {'top': [F((0,13,0),(16,16,16),'wood')], 'leg': [F((1,0,1),(4,13,4),'wood')]}
COFFEE_TABLE = {'top': [F((0,6,0),(16,8,16),'wood')], 'leg': [F((1,0,1),(3,6,3),'wood')]}
_stand = legs(1,2,15,15,2,3) + [F((1,3,2),(15,14,15),'wood'),F((0,14,1),(16,16,16),'wood'),F((2,4,1),(14,8,2),'drawer'),F((7,5.5,0),(9,6.5,1),'metal')]
NIGHTSTAND = _stand + [F((2,9,1),(14,13,2),'drawer'),F((7,10.5,0),(9,11.5,1),'metal')]
NIGHTSTAND_OPEN = _stand + [F((2,9,-4),(14,13,-3),'drawer'),F((7,10.5,-5),(9,11.5,-4),'metal'),F((3,9,-3),(13,10,2),'wood'),F((2,10,-3),(3,12,2),'wood'),F((13,10,-3),(14,12,2),'wood')]
LAMP = [F((5,0,5),(11,1,11),'metal'),F((7,1,7),(9,8,9),'metal'),F((3,8,3),(13,16,13),'shade')]
CHANDELIER = [F((6,15,6),(10,16,10),'metal'),F((7.5,9,7.5),(8.5,15,8.5),'metal'),F((6,5,6),(10,9,10),'metal'),F((7,4,7),(9,5,9),'metal'),
              F((1.5,6,7.5),(6,7,8.5),'metal'),F((10,6,7.5),(14.5,7,8.5),'metal'),F((7.5,6,1.5),(8.5,7,6),'metal'),F((7.5,6,10),(8.5,7,14.5),'metal')]
FLAMES = []
for x, z in ((1.5, 8), (14.5, 8), (8, 1.5), (8, 14.5)):
    CHANDELIER += [F((x-1.5,7,z-1.5),(x+1.5,8,z+1.5),'metal'), F((x-.75,8,z-.75),(x+.75,11,z+.75),'candle')]
    FLAMES += [F((x-.5,11,z-.5),(x+.5,13,z+.5),'flame')]


# ---------------------------------------------------------------- writing them out
FACES = {'north': (0, 1), 'south': (0, 1), 'west': (2, 1), 'east': (2, 1), 'up': (0, 2), 'down': (0, 2)}


def uv(a, b, f):
    i, j = FACES[f]; r = []
    for ax in (i, j):
        lo, hi = a[ax], b[ax]
        if ax == 1 or f in ('north', 'east') and ax == i: lo, hi = -hi, -lo   # seen from outside
        w = min(16, hi - lo); s = lo % 16
        if s + w > 16: s = 16 - w
        r.append((s, w))
    (u, w), (v, h) = r
    return u, v, w, h


def used(boxes):
    return sorted({x for a, b, t, k, c in boxes for x in [t, *k.values()]})


def java(boxes):
    els = []
    for a, b, t, k, cut in boxes:
        fs = {}
        for f in FACES:
            if cut.get(f): continue
            u, v, w, h = uv(a, b, f); fs[f] = {'uv': [u, v, u + w, v + h], 'texture': '#' + k.get(f, t)}
        els.append({'from': list(a), 'to': list(b), 'faces': fs})
    return els


def bedrock(name, bones):
    out = []
    for bone, boxes in bones.items():
        cubes = []
        for a, b, t, k, cut in boxes:
            fs = {}
            for f in FACES:
                if cut.get(f): continue
                u, v, w, h = uv(a, b, f); fs[f] = {'uv': [u, v], 'uv_size': [w, h], 'material_instance': k.get(f, t)}
            cubes.append({'origin': [8 - b[0], a[1], a[2] - 8], 'size': [b[i] - a[i] for i in range(3)], 'uv': fs})
        out.append({'name': bone, 'pivot': [0, 0, 0], 'cubes': cubes})
    return {'description': {'identifier': 'geometry.lf.' + name, 'texture_width': 16, 'texture_height': 16, 'visible_bounds_width': 4, 'visible_bounds_height': 4, 'visible_bounds_offset': [0, 1, 0]}, 'bones': out}


def moved(boxes, dx=0, dy=0, dz=0, turn=0):
    """For pictures: turned clockwise by quarter turns, then moved."""
    out = []; names = ['north', 'east', 'south', 'west']
    for a, b, t, k in boxes:
        k = dict(k)
        for _ in range(turn):
            a, b = (16 - b[2], a[1], a[0]), (16 - a[2], b[1], b[0])
            k = {(names[(names.index(f) + 1) % 4] if f in names else f): x for f, x in k.items()}
        out.append(((a[0]+dx, a[1]+dy, a[2]+dz), (b[0]+dx, b[1]+dy, b[2]+dz), t, k))
    return out


def draw(boxes, T, yaw=-32, pitch=22, size=(420, 560), scale=13, mid=(8, 16, 6), sharp=False):
    """Plain z-buffered picture, seen from the front."""
    S = 4 if sharp else 2; W, H = size[0]*S, size[1]*S; img = np.zeros((H, W, 4), np.uint8); zb = np.full((H, W), 1e9); sc = scale*S
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    def P(p):
        x, y, z = (p[i] - mid[i] for i in range(3)); x = -x  # looking south, east is on the left
        X = x*cy + z*sy; Z = -x*sy + z*cy
        return np.array([W/2 + X*sc, H/2 - (y*cp + Z*sp)*sc, Z*cp - y*sp])
    light = {'up': 1, 'down': .5, 'north': .8, 'south': .8, 'west': .6, 'east': .6}
    for a, b, t, k, cut in boxes:
        for f, (i, j) in FACES.items():
            if cut.get(f): continue
            ax = 3 - i - j; c = [0, 0, 0]; c[ax] = (a if f in ('north', 'west', 'down') else b)[ax]; u0, v0, w, h = k.get('uv', {}).get(f) or uv(a, b, f)
            def corner(s, r):
                q = list(c); du = 1 - s if f in ('north', 'east') else s
                q[i] = a[i] + (b[i]-a[i])*du; q[j] = (b[1] - (b[1]-a[1])*r) if j == 1 else a[j] + (b[j]-a[j])*r
                return P(q)
            o, e1, e2 = corner(0, 0), corner(1, 0), corner(0, 1); d1, d2 = e1 - o, e2 - o; det = d1[0]*d2[1] - d1[1]*d2[0]
            if abs(det) < 1e-6: continue
            pts = np.array([o, e1, e2, o+d1+d2]); x0, x1 = int(max(0, pts[:, 0].min())), int(min(W-1, pts[:, 0].max()+1)); y0, y1 = int(max(0, pts[:, 1].min())), int(min(H-1, pts[:, 1].max()+1))
            if x1 < x0 or y1 < y0: continue
            yy, xx = np.mgrid[y0:y1+1, x0:x1+1]; rx, ry = xx+.5-o[0], yy+.5-o[1]
            s = (rx*d2[1] - ry*d2[0])/det; r = (ry*d1[0] - rx*d1[1])/det; z = o[2] + s*d1[2] + r*d2[2]
            ok = (s >= 0) & (s <= 1) & (r >= 0) & (r <= 1) & (z < zb[y0:y1+1, x0:x1+1] - 1e-6)
            full = np.array(T[k.get(f, t)].convert('RGBA')); m = full.shape[0] / 16; tu = np.clip(((u0+s*w)*m).astype(int), 0, full.shape[1]-1); tv = np.clip(((v0+r*h)*m).astype(int), 0, full.shape[0]-1)
            tex = full[..., :3]; ok &= full[tv, tu, 3] > 100
            col = np.concatenate([(tex[tv, tu]*light[f]).astype(np.uint8), np.full(s.shape+(1,), 255, np.uint8)], -1)
            zb[y0:y1+1, x0:x1+1][ok] = z[ok]; img[y0:y1+1, x0:x1+1][ok] = col[ok]
    if not sharp: return Image.fromarray(img).resize(size, Image.LANCZOS)
    # Hard pixels, as in the inventory; what is thinner than a pixel still gets one.
    b = img.reshape(size[1], S, size[0], S, 4).swapaxes(1, 2).reshape(size[1], size[0], S*S, 4); on = b[..., 3] > 0; mid = np.array([5, 6, 9, 10, 1, 2, 4, 7, 8, 11, 13, 14, 0, 3, 12, 15]); first = mid[on[..., mid].argmax(-1)]
    out = np.take_along_axis(b, first[..., None, None], 2)[:, :, 0]; out[on.sum(-1) < 3] = 0; return Image.fromarray(out)
