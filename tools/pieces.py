"""Decorations for both editions. A set (tools/sets/*.py) says once what a piece looks like and does; this writes all the
files. Run: python3 tools/pieces.py. It writes only the pieces' own files and adds to the shared lists.

A piece: P(kind, variants, parts, tex, recipe, ...). Parts are (when, boxes): boxes that show only in some states, as in
({'open': True}, [...]). Boxes are those of shapes.py, facing north, and may reach over several blocks: see cells."""
import importlib, json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
import art
from shapes import F, FACES, HEX, draw, uv

ROOT = Path(__file__).resolve().parent.parent; ID = 'living_furniture'
RES = ROOT/'java/src/main/resources'; A = RES/'assets'/ID; D = RES/'data'/ID; MC = RES/'data/minecraft'
B = ROOT/'bedrock/behavior'; R = ROOT/'bedrock/resource'
WOODS = {'oak': 'b8945f', 'spruce': '735531', 'birch': 'c0af79', 'jungle': 'a07351', 'acacia': 'a85a32', 'dark_oak': '432b14', 'mangrove': '763631', 'cherry': 'e3b3ad', 'pale_oak': 'e4dad8', 'bamboo': 'c2ad50', 'crimson': '653147', 'warped': '2b6963'}
COLORS = {'white': 'e9ecec', 'light_gray': '8e8e86', 'gray': '3e4447', 'black': '15151a', 'brown': '724728', 'red': 'a12722', 'orange': 'f07613', 'yellow': 'f8c627', 'lime': '70b919',
          'green': '546d1b', 'cyan': '158991', 'light_blue': '3aafd9', 'blue': '35399d', 'purple': '792aac', 'magenta': 'bd44b3', 'pink': 'ed8dac'}
YES, NO = True, False
title = lambda s: s.replace('_', ' ').title()
load = lambda p: json.loads(LATER.get(p) or p.read_text(encoding='utf-8'))

LATER = {}


def w(p, o):
    LATER[p] = json.dumps(o, indent=2) + '\n'


def finish():
    """Writes what has changed, many files at a time."""
    for d in {p.parent for p in LATER}: d.mkdir(parents=True, exist_ok=True)
    def one(it):
        p, s = it
        if not p.exists() or p.read_bytes() != s.encode(): p.write_bytes(s.encode())
    with ThreadPoolExecutor(16) as pool: list(pool.map(one, LATER.items()))


def png(im, *ps):
    for p in ps: p.parent.mkdir(parents=True, exist_ok=True); im.save(p)


# ---------------------------------------------------------------- textures: name -> (Java, name on Bedrock, file there, picture)
TEX = {}; CUT = {'fire'}


FLIP = {}


def own(name, wait=2):
    """A picture of ours out of art.py, or several that follow each other, each for so many ticks."""
    im = art.ART[name]; j, b = A/f'textures/block/{name}.png', R/f'textures/blocks/lf_{name}.png'
    if isinstance(im, list):
        n = im[0].width; strip = Image.new(im[0].mode, (n, n * len(im))); [strip.paste(x, (0, n * i)) for i, x in enumerate(im)]; png(strip, j, b); FLIP['lf_' + name] = wait; w(A/f'textures/block/{name}.png.mcmeta', {'animation': {'frametime': wait}}); im = im[0]
    else: png(im, j, b)
    if im.mode == 'RGBA': CUT.add(name)
    TEX[name] = (f'{ID}:block/{name}', 'lf_' + name, 'lf_' + name, im); return name


def old(name):
    """One that the mod has already."""
    TEX[name] = (f'{ID}:block/{name}', 'lf_' + name, None, art.ART[name]); return name


KIND = {'gold_block': 'metal', 'dirt': 'grain', 'oak_log': 'grain', 'sand': 'grain'}


def van(name, bedrock, color, cut=False):
    """One of the game's own: its name on Java and its file on Bedrock."""
    im = art.bricks(name, color, '8f867e' if name == 'bricks' else art.shade(color, -.3)) if 'bricks' in name else art.surface(name, color, KIND.get(name, 'plain'))
    if name == 'glass': im = Image.new('RGBA', (16, 16)); [im.putpixel((a, b), (220, 240, 246, 255)) for i in range(16) for a, b in ((i, 0), (i, 15), (0, i), (15, i), (i, 15 - i))]
    elif cut: im = art.flower(color)
    TEX[name] = (f'minecraft:block/{name}', 'lfv_' + name, bedrock, im); return name


for k in ('fridge_handle', 'shade', 'shade_lit', 'candle', 'flame', 'room_white', 'room_black', 'room_grill', 'room_hot', 'room_steel', 'room_water', 'room_b_red', 'room_b_blue', 'room_b_green', 'room_b_yellow', 'room_b_purple', 'room_screen_off', 'room_screen', 'wicker'): old(k)
for k, c in WOODS.items(): TEX['wood_' + k] = (f'minecraft:block/{k}_planks', 'lf_wood_' + k, None, art.planks(k, c))
SILVER = lambda c: 'silver' if c == 'light_gray' else c
for k, c in COLORS.items():
    TEX['wool_' + k] = (f'minecraft:block/{k}_wool', 'lf_wool_' + k, None, art.surface(k, c, 'cloth'))
    TEX['concrete_' + k] = (f'minecraft:block/{k}_concrete', 'lfv_concrete_' + k, 'concrete_' + SILVER(k), art.surface(k, c, 'plain'))
TEX['fire'] = ('minecraft:block/campfire_fire', 'campfire_fire', None, art.ART['flame'])

PIECES = []


def P(kind, variants, parts, tex, recipe, *, name=None, count=1, cells=((0, 0, 0),), mount='free', toggle=None, on=False, light=0, joins=None, pick=0, first=0, clock=False, seat=0, sits=None, sleep=None, store=False, hits=None, solid=True,
      sound='wood', tool='axe', hard=1.0, burn=True, dye=False, play=None, face=True, need=None, click=None, turn=(24, 215)):
    """variants: {id: {texture key: texture}} on top of tex. recipe: (pattern, {letter: item, {v} is the variant}).
    mount: free, wall, floor or ceiling. toggle: open or lit, on a click. joins: row, sheet (row and upward) or flat."""
    p = dict(locals()); n = len(cells)
    if seat: sits = {i: (seat, 0) for i, c in enumerate(cells) if c[1] == 0}
    p['sits'] = [list(sits[i]) if i in sits else None for i in range(n)] if sits else None; p['sleep'] = [sleep.get(i, -1) for i in range(n)] if sleep else None; p['recipes'] = {}
    PIECES.append(p)


woods = lambda kind, **t: {f'{wd}_{kind}': (wd, {k: v.replace('*', wd) for k, v in t.items()}) for wd in WOODS}
colors = lambda kind, **t: {f'{c}_{kind}': (c, {k: v(c) if callable(v) else v.replace('*', c) for k, v in t.items()}) for c in COLORS}
one = lambda name: {name: (name, {})}


# ---------------------------------------------------------------- boxes
def shares(boxes, cells):
    """Cuts boxes where two blocks of the piece meet. What reaches out of the piece stays with the nearest block."""
    out = {c: [] for c in cells}
    for a, b, t, k in boxes:
        rest = [(tuple(a), tuple(b), {})]
        for ax, (low, high) in enumerate((('west', 'east'), ('down', 'up'), ('north', 'south'))):
            marks = sorted({c[ax] * 16 for c in cells})[1:]; new = []
            for p, q, cut in rest:
                for m in marks:
                    if p[ax] < m < q[ax]:
                        q2 = list(q); q2[ax] = m; new.append((p, tuple(q2), {**cut, high: True})); p2 = list(p); p2[ax] = m; p = tuple(p2); cut = {**cut, low: True}
                new.append((p, q, cut))
            rest = new
        for p, q, cut in rest:
            mid = [(p[i] + q[i]) / 32 for i in range(3)]
            c = min(cells, key=lambda c: sum(max(c[i] - mid[i], mid[i] - c[i] - 1, 0) ** 2 for i in range(3)))
            out[c].append((tuple(p[i] - 16 * c[i] for i in range(3)), tuple(q[i] - 16 * c[i] for i in range(3)), t, k, cut))
    return out


def faces(box):
    a, b, t, k, cut = box; own_uv = k.get('uv', {})
    for f in FACES:
        i, j = FACES[f]
        if cut.get(f) or a[i] == b[i] or a[j] == b[j]: continue
        yield f, own_uv.get(f) or uv(a, b, f), k.get(f, t)


def used(boxes): return sorted({x for bx in boxes for f, u, x in faces(bx)})
r3 = lambda v: round(v, 3)


def java(boxes, scale=1, at=(8, 0, 8), to=(8, 0, 8)):
    s = lambda p: [r3(to[i] + (p[i] - at[i]) * scale) for i in range(3)]
    return [{'from': s(bx[0]), 'to': s(bx[1]), 'faces': {f: {'uv': [r3(u), r3(v), r3(u + ww), r3(v + h)], 'texture': '#' + x} for f, (u, v, ww, h), x in faces(bx)}} for bx in boxes]


def bedrock(name, bones):
    return {'description': {'identifier': 'geometry.lf.' + name, 'texture_width': 16, 'texture_height': 16, 'visible_bounds_width': 4, 'visible_bounds_height': 4, 'visible_bounds_offset': [0, 1, 0]},
            'bones': [{'name': n, 'pivot': [0, 0, 0], 'cubes': [{'origin': [r3(8 - b[0]), r3(a[1]), r3(a[2] - 8)], 'size': [r3(b[i] - a[i]) for i in range(3)], 'uv': {f: {'uv': [r3(u), r3(v)], 'uv_size': [r3(ww), r3(h)], 'material_instance': x} for f, (u, v, ww, h), x in faces((a, b, t, k, cut))}}
                        for a, b, t, k, cut in boxes]} for n, boxes in bones.items()]}


def states(p):
    """All states but the way it faces and its part: what they can be, first the one it is placed with."""
    s = {}
    if p['toggle']: s[p['toggle']] = [p['on'], not p['on']]
    for k in {'row': ('left', 'right'), 'sheet': ('left', 'right', 'up'), 'flat': ('north', 'east', 'south', 'west')}.get(p['joins'], ()): s[k] = [False, True]
    if p['pick']: s['pick'] = [p['first']] + [i for i in range(p['pick']) if i != p['first']]
    return s


def shown(p, **more):
    st = {k: v[0] for k, v in states(p).items()} | more
    return [b for when, bs in p['parts'] for b in bs if all(st[k] == v for k, v in when.items())]


def bounds(p, c, bs):
    """The box people click on: around everything in this block."""
    mine = [b for b in shares(bs, p['cells'])[c]]
    if not mine: return [0, 0, 0, 16, 16, 16]
    lo = [max(0, min(b[0][i] for b in mine)) for i in range(3)]; hi = [min(16, max(b[1][i] for b in mine)) for i in range(3)]
    for i in range(3):
        if hi[i] - lo[i] < 1: lo[i], hi[i] = (hi[i] - 1, hi[i]) if hi[i] >= 1 else (0, 1)
    return [r3(v) for v in lo + hi]


# ---------------------------------------------------------------- writing
Y = {'north': 0, 'east': 90, 'south': 180, 'west': 270}
TURN = {'north': 0, 'west': 90, 'south': 180, 'east': -90}
SPAN = lambda p: max(max(c[i] for c in p['cells']) - min(c[i] for c in p['cells']) + 1 for i in range(3))


# What the other edition calls differently.
BED = {'bricks': 'brick_block', 'note_block': 'noteblock', 'terracotta': 'hardened_clay'}
bed = lambda i: 'minecraft:' + BED.get(i[10:], i[10:])
stored = lambda p, a, b: a if p['store'] else b


def write_all():
    specs, lang, bed_lang, sounds, geo, data = [], {}, {}, {}, [], {}; icons = load(R/'textures/item_texture.json'); terrain = load(R/'textures/terrain_texture.json'); mine = {'axe': [], 'pickaxe': []}
    for p in PIECES:
        kind, cells, st = p['kind'], [tuple(c) for c in p['cells']], states(p); p['cells'] = cells; multi = len(cells) > 1; parts = [(when, shares(bs, cells)) for when, bs in p['parts']]
        keys = used([b for _, sh in parts for bs in sh.values() for b in bs]); hits = [p['hits'][i] if p['hits'] else bounds(p, c, shown(p)) for i, c in enumerate(cells)]
        for pi, (_, sh) in enumerate(parts):
            for ci, c in enumerate(cells):
                if sh[c]: w(A/f'models/block/template/pieces/{kind}_{pi}_{ci}.json', {'parent': 'minecraft:block/block', 'elements': java(sh[c])})
        whole_ = shares(shown(p), [(0, 0, 0)])[(0, 0, 0)]; span = SPAN(p); mid = [8 + 8 * (max(c[i] for c in cells) + min(c[i] for c in cells)) for i in range(3)]
        w(A/f'models/block/template/pieces/{kind}_item.json', {'parent': 'minecraft:block/block', 'elements': java(whole_, 1 / span, (mid[0], 0, mid[2]), (8, 0, 8))})
        # Bedrock: one shape for each block of it, with everything in it that ever shows.
        cube = lambda pi: 'p%d' % pi
        for ci, c in enumerate(cells): geo.append(bedrock(f'{kind}_{ci}', {cube(pi): sh[c] for pi, (_, sh) in enumerate(parts) if sh[c]} or {'none': []}))
        q = lambda k: "q.block_state('lf:%s')" % k
        val = lambda v: str(v).lower() if isinstance(v, bool) else v

        def geometry(ci):
            vis = {cube(pi): ' && '.join(f'{q(k)} == {val(v)}' for k, v in when.items()) for pi, (when, sh) in enumerate(parts) if when and sh[cells[ci]]}
            return {'identifier': f'geometry.lf.{kind}_{ci}', 'bone_visibility': vis} if vis else f'geometry.lf.{kind}_{ci}'
        hit = lambda h: {'origin': [r3(8 - h[3]), h[1], r3(h[2] - 8)], 'size': [r3(h[i + 3] - h[i]) for i in range(3)]}
        info = {k: v for k, v in dict(cells=[list(c) for c in cells] if multi else None, mount=p['mount'] if p['mount'] != 'free' else None, toggle=p['toggle'], joins=p['joins'], pick=p['pick'], clock=p['clock'], dye=p['dye'], sits=p['sits'], sleep=p['sleep'], store=p['store'], play=p['play'], click=p['click'] and p['click'][1]).items() if v}
        data[kind] = {**info, 'ids': []}
        for name, (v, tex) in p['variants'].items():
            t = {**p['tex'], **tex}; look = {k: TEX[t[k]] for k in keys}; cut = any(t[k] in CUT for k in keys); data[kind]['ids'].append(name); label = p['name'] or title(name); lang[f'block.{ID}.{name}'] = label; mine[p['tool']].append(name)
            for k in keys:
                if look[k][2] or look[k][1].startswith('lfv_'): terrain['texture_data'][look[k][1]] = {'textures': 'textures/blocks/' + look[k][2]}
            # Java
            jt = lambda ks: {'particle': look[keys[0] if p['tex'].get('main') is None else p['tex']['main']][0], **{k: look[k][0] for k in ks}}
            multipart = []
            for pi, (when, sh) in enumerate(parts):
                for ci, c in enumerate(cells):
                    if not sh[c]: continue
                    m = f'pieces/{name}_{pi}_{ci}'; w(A/f'models/block/{m}.json', {'parent': f'{ID}:block/template/pieces/{kind}_{pi}_{ci}', 'textures': jt(used(sh[c]))})
                    for f, y in Y.items() if p['face'] else (('', 0),):
                        cond = {k: str(val(x)) for k, x in when.items()} | ({'facing': f} if f else {}) | ({'part': str(ci)} if multi else {})
                        multipart.append({**({'when': cond} if cond else {}), 'apply': {'model': f'{ID}:block/{m}', **({'y': y} if y else {})}})
            w(A/f'blockstates/{name}.json', {'multipart': multipart}); w(A/f'models/item/{name}.json', {'parent': f'{ID}:block/template/pieces/{kind}_item', 'textures': jt(used(whole_))})
            w(A/f'items/{name}.json', {'model': {'type': 'minecraft:model', 'model': f'{ID}:item/{name}'}})
            w(D/f'loot_table/blocks/{name}.json', {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': f'{ID}:{name}'}], 'conditions': [{'condition': 'minecraft:survives_explosion'},
                *([{'condition': 'minecraft:block_state_property', 'block': f'{ID}:{name}', 'properties': {'part': '0'}}] if multi else [])]}]})
            pattern, key = p['recipes'].get(name, p['recipe']); full = lambda i: 'minecraft:' + i.replace('{v}', v); key = {k: full(i) for k, i in key.items()}; need = full(p['need']) if p['need'] else next(iter(key.values()))
            w(D/f'recipe/{name}.json', {'type': 'minecraft:crafting_shaped', 'category': 'misc', 'group': kind, 'key': key, 'pattern': pattern, 'result': {'count': p['count'], 'id': f'{ID}:{name}'}})
            w(D/f'advancement/recipes/{name}.json', {'parent': 'minecraft:recipes/root', 'criteria': {'has_material': {'conditions': {'items': [{'items': need}]}, 'trigger': 'minecraft:inventory_changed'},
                'has_the_recipe': {'conditions': {'recipe': f'{ID}:{name}'}, 'trigger': 'minecraft:recipe_unlocked'}}, 'requirements': [['has_the_recipe', 'has_material']], 'rewards': {'recipes': [f'{ID}:{name}']}})
            w(B/f'recipes/pieces/{name}.json', {'format_version': '1.21.0', 'minecraft:recipe_shaped': {'description': {'identifier': f'lf:{name}'}, 'tags': ['crafting_table'], 'unlock': [{'item': bed(need)}], 'pattern': pattern,
                'key': {k: {'item': bed(i)} for k, i in key.items()}, 'result': {'item': f'lf:{name}', 'count': p['count']}}})
            burn = p['burn'] and v not in ('crimson', 'warped')
            specs.append({k: x for k, x in dict(id=name, kind=kind, cells=info.get('cells'), face=p['face'], mount=p['mount'], toggle=p['toggle'], on=p['on'], light=p['light'], joins=p['joins'], pick=p['pick'], first=p['first'], clock=p['clock'], sits=p['sits'], sleep=p['sleep'], store=p['store'], solid=p['solid'],
                hits=hits, sound=p['sound'], hard=p['hard'], burn=burn, dye=p['dye'], play=p['play'], click=p['click'] and p['click'][0], cut=cut, color=v if v in COLORS else None).items() if x not in (None, 0, False, [], 'free')})
            # Bedrock
            method = 'alpha_test_single_sided' if cut else 'opaque'
            mat = lambda k: {'texture': look[k][1], 'render_method': method, **({'ambient_occlusion': False, 'face_dimming': False} if t[k] in CUT else {})}
            comps = {'minecraft:geometry': geometry(0), 'minecraft:material_instances': {'*': mat(p['tex'].get('main') or keys[0]), **{k: mat(k) for k in keys}}, 'minecraft:light_dampening': 0, 'minecraft:collision_box': hit(hits[0]) if p['solid'] else False, 'minecraft:selection_box': hit(hits[0]),
                     'minecraft:destructible_by_mining': {'seconds_to_destroy': p['hard']}, 'minecraft:destructible_by_explosion': False if multi else {'explosion_resistance': 3}, **({'minecraft:flammable': {'catch_chance_modifier': 5, 'destroy_chance_modifier': 20}} if burn else {}),
                     **({'minecraft:tick': {'interval_range': [100, 100], 'looping': True}, 'lf:clock': {}} if p['clock'] else {}), **({'minecraft:light_emission': p['light']} if p['light'] and not p['toggle'] else {}), 'lf:piece': {}, **({'lf:storage': {}, 'minecraft:tick': {'interval_range': [20, 20], 'looping': True}, 'minecraft:loot': 'loot_tables/blocks/lf_none.json', 'minecraft:destructible_by_explosion': False} if p['store'] else {})}
            perms = [{'condition': f'{q("part")} == {ci}', 'components': {'minecraft:geometry': geometry(ci), 'minecraft:selection_box': hit(hits[ci]), **({'minecraft:collision_box': hit(hits[ci])} if p['solid'] else {})}} for ci in range(1, len(cells))]
            if p['light'] and p['toggle']: perms.append({'condition': f'{q(p["toggle"])} == true', 'components': {'minecraft:light_emission': p['light']}})
            if p['face']: perms += [{'condition': f"q.block_state('minecraft:cardinal_direction') == '{f}'", 'components': {'minecraft:transformation': {'rotation': [0, r, 0]}}} for f, r in TURN.items()]
            bst = {'lf:' + k: x for k, x in st.items()} | ({'lf:part': list(range(len(cells)))} if multi else {})
            w(B/f'blocks/pieces/{name}.json', {'format_version': '1.21.120', 'minecraft:block': {'description': {'identifier': f'lf:{name}', 'menu_category': {'category': 'none' if multi else 'items'},
                **({'traits': {'minecraft:placement_direction': {'enabled_states': ['minecraft:cardinal_direction'], 'y_rotation_offset': 180}}} if p['face'] else {}), **({'states': bst} if bst else {})}, 'components': comps, **({'permutations': perms} if perms else {})}})
            bed_lang[f'tile.lf:{name}.name'] = label; sounds['lf:' + name] = {'sound': {'glass': 'glass'}.get(p['sound'], p['sound'])}
            if multi:
                w(B/f'items/pieces/{name}.json', {'format_version': '1.21.120', 'minecraft:item': {'description': {'identifier': 'lf:' + name, 'menu_category': {'category': 'items'}}, 'components': {'minecraft:icon': 'lf_' + name, 'minecraft:display_name': {'value': f'tile.lf:{name}.name'},
                    'minecraft:max_stack_size': 64, 'minecraft:block_placer': {'block': 'lf:' + name, 'replace_block_item': True}}}})
                png(picture(p, name, 64), R/f'textures/items/lf_{name}.png'); icons['texture_data']['lf_' + name] = {'textures': 'textures/items/lf_' + name}
        if p['store']:
            tall = SPAN(p); e = load(B/'entities/furniture/dresser_store.json'); m = e['minecraft:entity']; m['description']['identifier'] = f'lf:{kind}_store'; m['components']['minecraft:custom_hit_test'] = {'hitboxes': [{'width': 1.02, 'height': tall + .02, 'pivot': [0, tall / 2, 0]}]}; w(B/f'entities/pieces/{kind}_store.json', e)
            e = load(R/'entity/furniture/dresser_store.entity.json'); e['minecraft:client_entity']['description']['identifier'] = f'lf:{kind}_store'; w(R/f'entity/pieces/{kind}_store.entity.json', e); bed_lang[f'entity.lf:{kind}_store.name'] = title(kind)
    w(R/'textures/flipbook_textures.json', [{'flipbook_texture': 'textures/blocks/' + n, 'atlas_tile': n, 'ticks_per_frame': t} for n, t in FLIP.items()])
    w(RES/'living_furniture_pieces.json', specs); w(R/'models/blocks/lf_pieces.geo.json', {'format_version': '1.21.0', 'minecraft:geometry': geo}); w(R/'textures/terrain_texture.json', terrain); w(R/'textures/item_texture.json', icons)
    for n, im in ((t[2], t) for t in TEX.values() if t[1].startswith('lf_') and t[2]): terrain['texture_data'][n] = {'textures': 'textures/blocks/' + n}
    w(R/'textures/terrain_texture.json', terrain)
    (B/'scripts/pieces_data.js').write_text('/** What each kind of decoration does. Written by tools/pieces.py. */\nexport const KINDS = {\n' + ''.join(f'  {json.dumps(k)}: {json.dumps(v)},\n' for k, v in data.items()) + '};\n', encoding='utf-8', newline='\n')
    for tool, bs in mine.items(): f = MC/f'tags/block/mineable/{tool}.json'; j = load(f); have = set(j['values']); j['values'] += [x for x in (f'{ID}:{b}' for b in bs) if x not in have]; w(f, j)
    f = A/'lang/en_us.json'; j = load(f); j.update({**lang, f'itemGroup.{ID}.decorations': 'Living Furniture: Decorations'}); w(f, j); f = R/'blocks.json'; j = load(f); j.update(sounds); w(f, j)
    f = R/'texts/en_US.lang'; text = f.read_text(encoding='utf-8'); have = {l.split('=')[0] for l in text.splitlines()}
    f.write_text(text.rstrip('\n') + '\n' + ''.join(f'{k}={v}\n' for k, v in bed_lang.items() if k not in have), encoding='utf-8', newline='\n')
    finish(); print(len(specs), 'blocks of', len(PIECES), 'kinds')


def picture(p, name, size=160, **more):
    t = {**p['tex'], **p['variants'][name][1]}; bs = shares(shown(p, **more), [(0, 0, 0)])[(0, 0, 0)]
    lo, hi = [min(b[0][i] for b in bs) for i in range(3)], [max(b[1][i] for b in bs) for i in range(3)]; big = max(sum((hi[i] - lo[i]) ** 2 for i in range(3)) ** .5, 6)
    return draw(bs, {k: TEX[t[k]][3] for k in used(bs)}, yaw=-45, pitch=30, size=(size, size), sharp=True, scale=size / big * .95, mid=tuple((lo[i] + hi[i]) / 2 for i in range(3)))


def sheet(out, extra=()):
    """All kinds on one picture, to look at before going into the game."""
    shots = [(p, list(p['variants'])[i * 5 % len(p['variants'])]) for i, p in enumerate(PIECES)]; ims = []
    for p, n in shots:
        ims.append(picture(p, n))
        if p['toggle']: ims.append(picture(p, n, **{p['toggle']: not p['on']}))
    s = Image.new('RGB', (8 * 164, (len(ims) + 7) // 8 * 164), (96, 104, 112))
    for i, im in enumerate(ims): s.paste(im, (i % 8 * 164, i // 8 * 164), im)
    s.save(out)


if __name__ == '__main__':
    import pieces
    for f in sorted((ROOT/'tools/sets').glob('[a-z]*.py')): importlib.import_module('sets.' + f.stem)
    if len(sys.argv) > 1: pieces.sheet(sys.argv[1])
    else: pieces.write_all()
