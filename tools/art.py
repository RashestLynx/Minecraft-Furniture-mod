"""Every texture of our own, drawn the way Minecraft draws: 16 pixels to a block, a few shades of a color in patches, never
smooth. What has a picture on it is drawn pixel for pixel as large as it is in the world. ART: name -> picture, or a list of
pictures that follow each other. Run it to write the older textures and dishes; pieces.py writes those of the decorations."""
import colorsys, math, random
from pathlib import Path
from PIL import Image

HEX = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def shade(base, by):
    """A darker or lighter one. Shadows lean to blue and get richer, light leans to yellow, as in the game."""
    h, s, v = colorsys.rgb_to_hsv(*(c / 255 for c in (HEX(base) if isinstance(base, str) else base)))
    if s > .06:
        to = .66 if by < 0 else .15; d = (to - h + .5) % 1 - .5; h = (h + max(-.035, min(.035, d)) * min(1, abs(by) * 3)) % 1; s = max(0, min(1, s * (1 - by * .45)))
    v = max(0, min(1, v * (1 + by) + (by * .12 if by > 0 else 0))); return tuple(round(c * 255) for c in colorsys.hsv_to_rgb(h, s, v))


def field(rng, sx, sy):
    """Soft patches that go on over the edges: 0 to 1, each sx by sy pixels or so."""
    nx, ny = 16 // sx, 16 // sy; g = [[rng.random() for _ in range(nx)] for _ in range(ny)]; out = []
    for y in range(16):
        for x in range(16):
            fx, fy = x / sx, y / sy; i, j = int(fx), int(fy); a, b = fx - i, fy - j; at = lambda p, q: g[q % ny][p % nx]
            out.append((at(i, j) * (1 - a) + at(i + 1, j) * a) * (1 - b) + (at(i, j + 1) * (1 - a) + at(i + 1, j + 1) * a) * b)
    return out


def ranked(vals, steps):
    """Shares the pixels out among the shades: steps is [(share, shade), ...], darkest first."""
    order = sorted(range(256), key=lambda i: vals[i]); out = [0] * 256; k = 0
    for n, (share, by) in enumerate(steps):
        end = 256 if n == len(steps) - 1 else k + round(share * 256)
        for i in order[k:end]: out[i] = by
        k = end
    return out


def surface(name, base, kind):
    rng = random.Random(name); noise = [rng.random() for _ in range(256)]
    if kind == 'plain': v = [a * .7 + b * .3 for a, b in zip(field(rng, 4, 4), noise)]; steps = [(.12, -.05), (.33, -.025), (.4, 0), (.15, .035)]
    elif kind == 'metal':
        rows = [rng.random() for _ in range(16)]; run = field(rng, 8, 1); v = [rows[i // 16] * .75 + run[i] * .5 for i in range(256)]; steps = [(.14, -.15), (.24, -.07), (.36, 0), (.18, .07), (.08, .14)]
    elif kind == 'grain': v = [a * .45 + b * .55 for a, b in zip(field(rng, 2, 2), noise)]; steps = [(.12, -.3), (.26, -.15), (.36, 0), (.18, .12), (.08, .24)]
    elif kind == 'leaf': v = [a * .75 + b * .25 for a, b in zip(field(rng, 2, 2), noise)]; steps = [(.14, -.52), (.2, -.3), (.3, -.1), (.24, .1), (.12, .32)]
    elif kind == 'cloth':
        v = [((x + (y // 2 % 2) * 2) % 4 < 2) * .5 + (y % 2) * .3 + noise[y * 16 + x] * .45 for y in range(16) for x in range(16)]; steps = [(.16, -.16), (.28, -.07), (.34, 0), (.22, .08)]
    elif kind == 'water': v = [a * .8 + b * .2 for a, b in zip(field(rng, 8, 2), field(rng, 4, 1))]; steps = [(.18, -.14), (.36, -.05), (.28, .04), (.13, .16), (.05, .4)]
    elif kind == 'glow': v = [a * .8 + b * .2 for a, b in zip(field(rng, 4, 4), noise)]; steps = [(.18, -.28), (.27, -.12), (.3, 0), (.17, .16), (.08, .4)]
    elif kind == 'lamp': v = [a * .8 + b * .2 for a, b in zip(field(rng, 4, 4), noise)]; steps = [(.16, -.1), (.34, -.03), (.32, .04), (.18, .3)]
    im = Image.new('RGB', (16, 16)); im.putdata([shade(base, s) for s in ranked(v, steps)]); return im


def px(im, pts, c):
    c = HEX(c) if isinstance(c, str) else c
    for x, y in pts: im.putpixel((x, y), c + (255,) * (len(im.getbands()) - 3) if len(c) == 3 else c)
    return im


box = lambda x0, y0, x1, y1: [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
edge = lambda x0, y0, x1, y1: [(x, y) for x, y in box(x0, y0, x1, y1) if x in (x0, x1) or y in (y0, y1)]


def drawn(text, colors, base=None, size=16):
    """A picture from rows of letters, in the upper left. Dots are see-through, or the base."""
    rows = text.split(); im = Image.new('RGB' if base else 'RGBA', (size, size), HEX(base) if base else (0, 0, 0, 0)); assert len({len(r) for r in rows}) == 1, [(r, len(r)) for r in rows]
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.': px(im, [(x, y)], colors[c])
    return im


ART = {}
# ================================================================ what things are made of
for kind, names in {
    'plain': {'room_white': 'e6e8e8', 'room_black': '24262b', 'room_b_red': 'a0342f', 'room_b_blue': '3a55a0', 'room_b_green': '4c7c38', 'room_b_yellow': 'd0a63a', 'room_b_purple': '754098', 'fridge_white': 'e2e6e8', 'fridge_door': 'eaeef0', 'fridge_blue': 'cadfec',
              'fridge_blue_door': 'd6e7f2', 'fridge_inside': 'cfe0ea', 'fridge_shelf': 'a4cbe0', 'candle': 'eadfc2', 'skin': 'dba47c', 'shade': 'd6c6a0'},
    'metal': {'fridge_handle': '7c848b', 'fridge_foot': '484f55', 'room_steel': 'a6adb2', 'room_grill': '3b3f45'},
    'leaf': {'leaf': '568a34', 'leaf_dark': '336b36', 'pine': '2d5c38'}, 'cloth': {'light_fur': 'c59a6a', 'felt': '1f7a4a'}, 'grain': {'toast': 'c4863f', 'fridge_frost': 'aad6f4', 'foam': 'cfe8f6'},
    'water': {'room_water': '3f76e4'}, 'glow': {'room_hot': 'e8622a', 'flame': 'fcb62e'}, 'lamp': {'shade_lit': 'ffdf8c'}}.items():
    for n, c in names.items(): ART[n] = surface(n, c, kind)
for n, c in (('fridge_door', 'c3ccd1'), ('fridge_blue_door', 'a8c6d9')): px(ART[n], edge(0, 0, 15, 15), c); px(ART[n], box(1, 1, 14, 1), 'ffffff')
for n, x in (('left', 15), ('right', 0)):
    im = ART['fridge_blue_' + n] = ART['fridge_blue'].copy(); px(im, box(0, 0, 15, 0) + box(0, 15, 15, 15) + box(x, 0, x, 15), 'a8c6d9')
FLAKE = [(0, -3), (0, -2), (0, -1), (0, 1), (0, 2), (0, 3), (-3, 0), (-2, 0), (-1, 0), (1, 0), (2, 0), (3, 0), (-2, -2), (2, -2), (-2, 2), (2, 2), (-1, -1), (1, -1), (-1, 1), (1, 1)]
ART['fridge_badge'] = ART['fridge_door'].copy()
for n, cx, cy, c in (('fridge_badge', 10, 5, '5aa9dc'), ('fridge_blue_door', 8, 9, '3f8fd0'), ('fridge_blue_left', 7, 9, '3f8fd0'), ('fridge_blue_right', 8, 9, '3f8fd0')): px(ART[n], [(cx + x, cy + y) for x, y in FLAKE], c); px(ART[n], [(cx, cy)], 'd8f0ff')

im = ART['room_screen'] = Image.new('RGB', (16, 16)); [px(im, box(0, y, 15, y), c) for y, c in enumerate(['6fb1f0'] * 3 + ['86c0f4'] * 3 + ['a4d2f8'] * 3 + ['5b9c3e'] + ['4c8a34'] * 3 + ['3f7a2c'] * 3)]; px(im, [(2, 2), (3, 2), (4, 2), (3, 1), (10, 4), (11, 4), (12, 4), (13, 4), (11, 3), (12, 3)], 'ffffff')
im = ART['room_screen_off'] = surface('off', '161a20', 'plain'); px(im, [(x, 13 - x) for x in range(3, 11)] + [(x, 15 - x) for x in range(5, 11)], '2a323c')
im = ART['mirror'] = Image.new('RGB', (16, 16)); [px(im, [(x, y)], ('d8f0f6' if k in (4, 5) else 'c0e0ea' if k in (6, 9) else 'a9d0de' if y < 9 else '9ac4d4')) for x, y in box(0, 0, 15, 15) for k in [(x + y) % 16]]
im = ART['deep_water'] = surface('deep', '2a6fc0', 'water'); px(im, box(0, 0, 15, 0), '6fb4ec')
im = ART['wicker'] = Image.new('RGB', (16, 16))
for x, y in box(0, 0, 15, 15): over = (x // 2 + y // 2) % 2; px(im, [(x, y)], ('c9a366' if (y if over else x) % 2 == 0 else 'a98249') if over else ('a07a43' if x % 2 == 0 else '7d5c30'))
im = ART['patio_top'] = surface('patio', '8b7a63', 'metal'); px(im, [p for y in (3, 7, 11, 15) for p in box(0, y, 15, y)], '574733'); px(im, [p for y in (0, 4, 8, 12) for p in box(0, y, 15, y)], 'a08d73')
im = ART['leaf_snake'] = surface('snake', '4f7d3a', 'plain'); px(im, [(x, y) for y in (1, 2, 5, 9, 10, 13) for x in range(16) if x not in (0, 7, 8, 15) and (x + y) % 5], '2f5a2e'); px(im, [(x, y) for y in range(16) for x in (0, 7, 8, 15)], 'c2c566')
im = ART['speaker'] = surface('speaker', '4a3a2c', 'plain'); px(im, [(x, y) for y in range(0, 16, 2) for x in range(y // 2 % 2, 16, 2)], '2a1f17'); px(im, [(x, y) for y in range(1, 16, 2) for x in range(y // 2 % 2, 16, 4)], '6b5640')
ART['bulb'] = drawn('gggggg gwWWWg gwWffg gWWfWg gWWfWg gggggg', {'g': '9fb0ae', 'W': 'd2dfdc', 'w': 'f6fbfa', 'f': '7d5a34'}, 'c4d2cf')
ART['bulb_lit'] = drawn('oyyyyo ywwwwy ywWWwy ywWWwy ywwwwy oyyyyo', {'o': 'f2b84a', 'y': 'ffd970', 'w': 'fff1ae', 'W': 'ffffff'}, 'ffe89a')
im = ART['digits'] = Image.new('RGB', (16, 16), HEX('1f3d2a')); px(im, [(x, y) for x in range(4, 12) for y in (6, 7, 8) if x % 3 != 1 and not (y == 7 and x % 3 == 2)], '8dff9a')
im = ART['candy'] = Image.new('RGB', (16, 16)); [px(im, [(x, y)], ('c0262c', 'c0262c', '96181f', '96181f', 'f4f4f4', 'f4f4f4', 'f4f4f4', 'd4d6da')[(x + y) % 8]) for x, y in box(0, 0, 15, 15)]
im = ART['chess'] = Image.new('RGB', (16, 16)); [px(im, [(x, y)], (('e6d2a4', 'd6bf8e') if (x // 2 + y // 2) % 2 else ('7a4f2c', '684022'))[(x + y) % 2 and y % 2]) for x, y in box(0, 0, 15, 15)]
im = ART['globe'] = surface('sea', '3d72c4', 'water'); px(im, [(5, 4), (6, 4), (7, 4), (4, 5), (5, 5), (6, 5), (7, 5), (5, 6), (6, 6), (6, 7), (6, 8), (7, 8), (6, 9), (7, 9), (6, 10), (10, 5), (11, 5), (9, 6), (10, 6), (11, 6), (12, 6), (10, 7), (11, 7), (10, 8), (10, 9), (1, 7), (2, 7), (1, 8), (14, 6), (14, 9), (13, 9)], '5b9a3c'); px(im, [(5, 4), (5, 5), (6, 8), (10, 5), (9, 6), (1, 7)], '79b84e'); px(im, [(10, 8), (11, 7), (6, 10)], 'cdb468'); px(im, box(3, 0, 12, 1), 'eef4f8')

# ================================================================ clocks: 9 pixels wide, the red hand tells the hour
HANDS = [[(0, -1), (0, -2)], [(1, -1), (1, -2)], [(1, -1), (2, -1)], [(1, 0), (2, 0)], [(1, 1), (2, 1)], [(1, 1), (1, 2)], [(0, 1), (0, 2)], [(-1, 1), (-1, 2)], [(-1, 1), (-2, 1)], [(-1, 0), (-2, 0)], [(-1, -1), (-2, -1)], [(-1, -1), (-1, -2)]]
for h, hand in enumerate(HANDS):
    im = ART[f'clock_{h}'] = Image.new('RGB', (16, 16), HEX('f0e6c8')); px(im, edge(0, 0, 8, 8), 'd3c397'); px(im, [(4, 0), (8, 4), (4, 8), (0, 4)], '4a3a28'); px(im, [(4, 3), (4, 2), (4, 1)], '33291f'); px(im, [(4 + x, 4 + y) for x, y in hand], 'b02e26'); px(im, [(4, 4)], '33291f')

# ================================================================ pictures, 12 by 12
PAINT = {'k': '241f1c', 'w': 'f2f0e6', 'W': 'cfd6d8', 'g': '5b9440', 'G': '3d6f30', 'b': '78b4e4', 'B': '3a66ac', 'n': '26457c', 'r': 'b8312b', 'R': '8a2020', 'o': 'e2802c', 'O': 'b95d1c', 'y': 'f6cf4a', 'Y': 'fff0a0', 'p': 'ee9ab8', 'P': 'd0648e', 'm': '7a4c2a', 'M': '553218', 's': 'e2b088', 'S': 'c08a62', 't': '7f8796',
         'T': '5b6272', 'c': 'e6d6ac', 'C': 'c9b37e', 'e': '5d7f78', 'v': 'b44cc8', 'V': '7e2c98', 'd': '4a3024', 'q': 'f0b060', 'a': 'd46a58'}
for k, t in enumerate(('PPPPPPPPPPPP aaaaaaaaaaaa aaaaYYYYaaaa ooooYyyYoooo oooYyyyyYooo qqqyyyyyyqqq BBBByyyyBBBB nnBBYyyYBBnn BBBnyyyyBnBB nnBBByyBBBnn BBnBYyyYBBBB nnnnnyynnnnn',
                       'bbbbbbbbbbbb bbbbbbbbwbbb bbwbbbbwwwbb bwwwbbbwtwbb bwtwbbwtttTb wtttTbtttTTb tttTTttttTTT ttTTTtttTTTT tTTTttttTTTT ggGgggggGggg gggggGgggggG GgggGgggGggg',
                       'cccccccccccc cccrrccrrccc ccrrrrrrrrcc ccrrryyrrrcc cccryYyyrccc ccrryyyyrrcc ccrrRyyRrrcc cccRRccRRccc cccccGgccccc cgGccGcccGgc ccgGgGcgGgcc CCCCCGgCCCCC',
                       'bbbbbbbbbbbb bbbbbmbbbbbb bbbbwmwbbbbb bbbwwmwwbbbb bbbwwmwwwbbb bbwwwmwwwbbb bbwwwmwwwwbb bbbbbmbbbbbb bMmmmmmmmmMb BBMmmmmmmMBB nBBBnBBBBBnB BBnBBBBnBBBB',
                       'eeeeeeeeeeee eeoeeeeeoeee eeooeeeooeee eeoooooooeee eeokoookoeee eeokoookoeee ewwoopoowwee eeowwwwwoeee eeeooooooeee eeoowwoooeoe eeoowwooooOe eeoowwoooOee',
                       'bbbbbbbbbbbb bbbbppppbbbb bbpppwpppPbb bpppppppppPb bppwpppPppPb bPppppPpwPPb bbPPpppPPPbb bbbbPmMPbbbb bbbbbmMbbbbb gggggmMggggg gGggmmMMgggg ggggggggGggg',
                       'rrrrkwwwkBBB rrrrkwwwkBBB rrrrkwwwkBBB rrrrkkkkkkkk rrrrkwwwwwww rrrrkwwwwwww kkkkkwwwwwww wwwwkwwwwwww wwwwkkkkkkkk yyywkwwwkyyy yyywkwwwkyyy yyywkwwwkyyy',
                       'dddddddddddd dddMMMMMMddd ddMMMMMMMMdd ddMMssssMMdd ddMssssssMdd ddMskssksMdd dddssssssddd dddsSssSsddd dddssRRssddd ddddSssSdddd ddGGGssGGGdd dGGGGGGGGGGd')): ART[f'picture_{k}'] = drawn(t, PAINT, 'f0f0f0')
# Shops: bread, bed, sword, potion, fish, book, OPEN and SHUT.
for k, t in enumerate(('............ ............ .......ddd.. .....ddOOOd. ....dOqOooOd ...dOqOooOd. ..dOqOooOOd. .dOqOooOOd.. .dOooOOdd... .ddOOdd..... ...dd....... ............',
                       '............ ............ d........... d........... dwwrrrrrrrr. dwwrrrrrrrRd dWWrrrrrrrRd dMMMMMMMMMMd d.........d. d.........d. ............ ............',
                       '.........kkk ........kWwk .......kWwk. ......kWwk.. .....kWwk... .kk.kWwk.... .kTkWwk..... ..kTkk...... ..kTTk...... .kmkkTk..... kmk..kk..... kk..........',
                       '............ ....dddd.... ....dmmd.... .....WW..... .....Ww..... ....W..w.... ...WvvvvW... ..WvwvvvvW.. ..WvvvvvVW.. ..WvvvvVVW.. ...WVVVVW... ....WWWW....',
                       '............ ............ ....nnnn..n. ..nnbbbbnnBn .nbbbbbbbBBn nbkbbbbbbBn. nbbbbbbbBBn. .nBbbbbBBBBn ..nnBBBBnnBn ....nnnn..n. ............ ............',
                       '............ ............ .BBBBddBBBB. .BwwwddwwwB. .BwkwddwkkB. .BwwwddwwwB. .BwkkddwkwB. .BwwwddwwwB. .BwkwddwkkB. .BBBBddBBBB. .nnnnddnnnn. ............',
                       None, None)):
    if t: ART[f'shop_icon_{k}'] = im = drawn(t, PAINT, 'e2cfa0'); px(im, edge(0, 0, 11, 11), 'c6ae78'); continue
    im = ART[f'shop_icon_{k}'] = Image.new('RGB', (16, 16), HEX('3b7f3c' if k == 6 else 'a23029')); px(im, edge(0, 0, 11, 11), '2c602e' if k == 6 else '7a2020')
    px(im, [(x + 1, y + 1) for y, r in enumerate((('###.##.', '#.#.#.#', '#.#.##.', '###.#..', '.......', '###.#.#', '#...###', '##..###', '#...###', '###.#.#') if k == 6 else ('.##.#.#', '.#..###', '..#.#.#', '##..#.#', '.......', '#.#.###', '#.#..#.', '#.#..#.', '#.#..#.', '###..#.'))) for x, c in enumerate(r, 1) if c == '#'], 'f6f6ee')
# Road signs, 14 by 14: stop, give way, no entry, parking, walkers, this way.
SIGN = {'r': 'b8282a', 'R': '8e1c20', 'w': 'f4f4f0', 'b': '2d5cb4', 'B': '1f4288', 'y': 'f0be32', 'Y': 'c8941c', 'k': '26221f', 'g': '347f46', 'G': '245c32'}
for k, t in enumerate(('....wwwwww.... ...wrrrrrrw... ..wrrrrrrrrw.. .wrrrrrrrrrrw. wrrrrrrrrrrrrw wrrrrrrrrrrrrw wrwwwwwwwwwwrw wrwwwwwwwwwwrw wrrrrrrrrrrrrw wRrrrrrrrrrrRw .wRrrrrrrrrRw. ..wRrrrrrrRw.. ...wRRRRRRw... ....wwwwww....',
                       'rrrrrrrrrrrrrr rrrrrrrrrrrrrr .rrwwwwwwwwrr. .rrwwwwwwwwrr. ..rrwwwwwwrr.. ..rrwwwwwwrr.. ...rrwwwwrr... ...rrwwwwrr... ....rrwwrr.... ....rrwwrr.... .....rrrr..... .....RrrR..... ......RR...... ......RR......',
                       '....rrrrrr.... ..rrrrrrrrrr.. .rrrrrrrrrrrr. .rrrrrrrrrrrr. rrrrrrrrrrrrrr rrwwwwwwwwwwrr rrwwwwwwwwwwrr rrwwwwwwwwwwrr rrrrrrrrrrrrrr rRrrrrrrrrrrRr .RrrrrrrrrrrR. .RRrrrrrrrrRR. ..RRRrrrrRRR.. ....RRRRRR....',
                       'wwwwwwwwwwwwww wbbbbbbbbbbbbw wbbbwwwwwbbbbw wbbbwwwwwwbbbw wbbbwwbbwwbbbw wbbbwwbbwwbbbw wbbbwwbbwwbbbw wbbbwwwwwwbbbw wbbbwwwwwbbbbw wbbbwwbbbbbbbw wbbbwwbbbbbbbw wBbbwwbbbbbbBw wBBBBBBBBBBBBw wwwwwwwwwwwwww',
                       '......kk...... .....kyyk..... ....kykkyk.... ...kyykkyyk... ..kyyyyyyyyk.. .kyyykkkkyyyk. kyyykykkykyyyk kyyyyykkyyyyyk .kyyyykkyyyyk. ..kyykyykyyk.. ...kykyykyk... ....kYyyYk.... .....kYYk..... ......kk......',
                       '.............. .............. .............. wwwwwwwwwwwwww wggggggggwgggw wggggggggwwggw wgwwwwwwwwwwgw wgwwwwwwwwwwgw wggggggggwwggw wGgggggggwggGw wwwwwwwwwwwwww .............. .............. ..............')): ART[f'road_{k}'] = drawn(t, SIGN)
# Pumpkins, 12 by 11.
for n, t in {'happy': '............ ..dd....dd.. .dkkd..dkkd. .dkkd..dkkd. ..dd....dd.. ............ .dd......dd. .dkddddddkd. .ddkkddkkdd. ..ddkkkkdd.. ....dddd....', 'scary': '.d........d. .dd......dd. .dkdd..ddkd. .dkkd..dkkd. ..dd....dd.. .....dd..... .d.d.dd.d.d. .dkdkddkdkd. .dkkkkkkkkd. ..dkdkkdkd.. ...d.dd.d...',
             'cat': '.d........d. .dd......dd. .ddd....ddd. .dkd....dkd. .dkd....dkd. ............ d.d..dd..d.d ............ d.dkdkkdkd.d ...dd..dd... ............'}.items():
    ART['pumpkin_' + n] = drawn(t, {'d': '6e3a0c', 'k': '38190a'}); ART[f'pumpkin_{n}_lit'] = drawn(t, {'d': 'f2a626', 'k': 'fff2a0'})
ART['record'] = drawn('..kkkk.. .kKkkkk. kKkrrkkk kkraarkk kkraarkk kkkrrkKk .kkkkKk. ..kkkk..', {'k': '26262b', 'K': '4c4c55', 'r': 'b8322c', 'a': 'f0d060'}, '26262b')
im = ART['dartboard'] = Image.new('RGBA', (16, 16))
for x, y in box(0, 0, 12, 12):
    dx, dy = x - 6, y - 6; d = max(abs(dx), abs(dy)) + min(abs(dx), abs(dy)) * .42; odd = int((math.degrees(math.atan2(dy, dx)) + 382.5) // 45) % 2
    c = None if d > 7.3 else '26221f' if d > 6 else ('a82a26' if odd else '2f7a3e') if d > 5 else ('26221f' if odd else 'e4d3a2') if d > 3.4 else ('a82a26' if odd else '2f7a3e') if d > 2.5 else ('26221f' if odd else 'e4d3a2') if d > 1 else '2f7a3e' if d else 'd0342c'
    if c: px(im, [(x, y)], c)
# Two octaves, two pixels to a key, seen from above. The low notes are at the high end.
im = ART['piano_keys'] = Image.new('RGB', (32, 32), HEX('f0ede0')); px(im, [(27 - 2 * i - 1, y) for i in range(14) for y in range(32)], 'd2cdbc')
px(im, [(27 - 2 * i - 1, y) for i in range(14) if i % 7 not in (2, 6) for y in range(2, 14)], '24242a')

# ================================================================ what moves
def arcade(k):
    im = Image.new('RGB', (16, 16), HEX('12122a')); px(im, [(x, 0) for x in range(1, 5)], 'f4f4f4')
    for j, c in enumerate(('e0485a', '54c862', '5a94f0')): px(im, [(1 + i * 4 + k % 2 + a, 2 + j * 2) for i in range(3) for a in (0, 1)], c)
    px(im, [(2 + k * 2, 9), (3 + k * 2, 9), (4 + k * 2, 9)], 'f4f4f4'); px(im, [(3 + k * 2, 8 - k)] if k < 2 else [(3 + k * 2, 8)], 'ffe860'); return im
ART['arcade_screen'] = [arcade(k) for k in range(4)]
def washing(k):
    im = Image.new('RGB', (16, 16), HEX('3a68a8')); ring = [(2, 1), (3, 1), (4, 1), (5, 1), (6, 2), (6, 3), (6, 4), (5, 5), (4, 5), (3, 5), (2, 5), (1, 4), (1, 3), (1, 2)]
    for i, (x, y) in enumerate(ring): px(im, [(x, y)], ('c84848', 'c84848', 'f0f0f0', 'f0f0f0', '58a058', 'e8c04a', 'e8c04a')[(i + k * 2) % 7])
    px(im, [(3, 3), (4, 3)], '9cc8ec'); px(im, [(0, 0), (7, 0), (0, 6), (7, 6)], '2c5084'); return im
ART['washing'] = [washing(k) for k in range(4)]
ART['shower_water'] = [px(px(Image.new('RGBA', (16, 16)), [(x, (y0 + d + k * 4) % 16) for x, y0 in ((1, 2), (4, 9), (6, 0), (8, 6), (11, 12), (13, 3), (15, 8)) for d in range(3)], '8fbcf4'), [(x, (y0 + 3 + k * 4) % 16) for x, y0 in ((1, 2), (4, 9), (6, 0), (8, 6), (11, 12), (13, 3), (15, 8))], 'd6eaff') for k in range(4)]
def blades(k):
    im = Image.new('RGBA', (32, 32))
    for i in range(4):
        a = math.radians(i * 90 + k * 22.5); c, s = math.cos(a), math.sin(a)
        for x, y in box(0, 0, 31, 31):
            u, v = (x - 15.5) * c + (y - 15.5) * s, (y - 15.5) * c - (x - 15.5) * s
            if 2 < u < 15.6 and abs(v) < 1.6: px(im, [(x, y)], '8f6a3c' if v < -.5 else '7a5830' if v < .6 else '5d4122')
    return im
ART['fan_blades'] = [blades(k) for k in range(4)]


# ================================================================ dishes: dark around the edge, as all food in the game
def outlined(im):
    im = im.convert('RGBA'); src = im.load(); out = im.copy(); solid = lambda x, y: 0 <= x < im.width and 0 <= y < im.height and src[x, y][3] > 100
    for x, y in box(0, 0, im.width - 1, im.height - 1):
        if not solid(x, y): continue
        if not solid(x - 1, y) and not solid(x + 1, y) or not solid(x, y - 1) and not solid(x, y + 1): continue  # a bone or a stick
        low, high = not solid(x, y + 1) or not solid(x + 1, y), not solid(x, y - 1) or not solid(x - 1, y); c = src[x, y][:3]
        if (low or high) and sum(c) > 200: px(out, [(x, y)], shade(c, -.55 if low else -.4))
    return out


# ================================================================ stand-ins for the game's own, only for our icons and pictures
def planks(name, base):
    im = surface(name, base, 'metal'); rng = random.Random(name + 'p')
    for r in range(4):
        y = r * 4; px(im, box(0, y + 3, 15, y + 3), shade(base, -.3)); px(im, [(x, y + 3) for x in range(16) if rng.random() < .25], shade(base, -.4)); s = (3, 11, 7, 15)[r]; px(im, box(s, y, s, y + 2), shade(base, -.3))
    return im


def flower(color):
    im = Image.new('RGBA', (16, 16)); px(im, [(7, y) for y in range(8, 16)] + [(6, 13), (5, 12), (8, 12), (9, 11)], '4c8a2e'); px(im, [(8, 14), (6, 14)], '37691f'); px(im, box(5, 5, 9, 7) + box(6, 4, 8, 8), color); px(im, box(5, 7, 6, 7) + [(6, 8), (7, 8), (8, 8)], shade(color, -.25)); px(im, [(6, 4), (7, 4), (6, 5)], shade(color, .2)); return px(im, [(7, 6)], 'f6d040' if color != 'f4d33c' else 'd89a20')


def bricks(name, base, mortar):
    im = surface(name, base, 'plain')
    for r in range(4): px(im, box(0, r * 4 + 3, 15, r * 4 + 3) + [(x, r * 4 + i) for i in range(3) for x in ((7, 15) if r % 2 else (3, 11))], mortar)
    return im


def write():
    root = Path(__file__).resolve().parent.parent; a = root/'java/src/main/resources/assets/living_furniture/textures'; b = root/'bedrock/resource/textures'; n = 0
    for name, im in ART.items():
        if isinstance(im, list): continue
        for p in (a/f'block/{name}.png', b/f'blocks/lf_{name}.png', a.parent.parent/f'living_seasons/textures/block/{name}.png', b/f'blocks/ls_{name}.png'):
            if p.exists(): im.save(p); n += 1
    return n


if __name__ == '__main__': print(write(), 'textures')
