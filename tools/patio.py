"""The patio furniture and the grills, for both editions: models, recipes, drops, names, pictures of dishes. Run it from
anywhere: python3 tools/patio.py. It writes its own files and adds to the shared lists; everything else stays as it is."""
import json
from pathlib import Path
from PIL import Image
from shapes import F, whole, java, bedrock, used, draw, panel, legs, HEX

ROOT = Path(__file__).resolve().parent.parent; ID = 'living_furniture'
RES = ROOT/'java/src/main/resources'; A = RES/'assets'/ID; D = RES/'data'/ID; MC = RES/'data/minecraft'
B = ROOT/'bedrock/behavior'; R = ROOT/'bedrock/resource'
WOODS = ['oak', 'spruce', 'birch', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry', 'pale_oak', 'bamboo', 'crimson', 'warped']
COLORS = {'white': 'e9ecec', 'light_gray': '8e8e86', 'gray': '3e4447', 'black': '15151a', 'brown': '724728', 'red': 'a12722', 'orange': 'f07613', 'yellow': 'f8c627', 'lime': '70b919',
          'green': '546d1b', 'cyan': '158991', 'light_blue': '3aafd9', 'blue': '35399d', 'purple': '792aac', 'magenta': 'bd44b3', 'pink': 'ed8dac'}
title = lambda s: s.replace('_', ' ').title()
load = lambda p: json.loads(p.read_text(encoding='utf-8'))


def w(p, o):
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(o, indent=2) + '\n', encoding='utf-8', newline='\n')


def png(im, *ps):
    for p in ps: p.parent.mkdir(parents=True, exist_ok=True); im.save(p)


# ================================================================ pictures
wicker = panel('b08a55', n=5)
for y in range(16):
    for x in range(16):
        over = (x // 2 + y // 2) % 2
        c = HEX('c39c63' if over else '94703f'); n = (x * 7 + y * 5) % 9 - 4
        if (x if over else y) % 2 == 1: c = tuple(v - 16 for v in c)
        wicker.putpixel((x, y), tuple(max(0, min(255, v + n)) for v in c))
top = panel('8b7a63', n=4)
for y in range(16):
    for x in range(16):
        if y % 4 == 3: top.putpixel((x, y), HEX('5f523f'))
OWN = {'wicker': wicker, 'patio_top': top}
for n, im in OWN.items(): png(im, A/f'textures/block/{n}.png', R/f'textures/blocks/lf_{n}.png')

PAL = {'.': None, 'o': '3a1a10', 'r': '7a2f18', 'R': '9c4322', 'h': 'c8693a', 'b': 'efe6d0', 'B': 'cfc3a6', 's': '8a6a3c', 'S': 'b08d55', 'm': '8b4a2b', 'M': 'a9603a', 'c': '8d1d3c', 'C': 'b03355',
       'g': '4f8f3a', 'p': 'e8794f', 'P': 'f59b73', 'l': 'ffd0b5', 'k': 'a5482b', 'w': 'eef1f3', 'W': 'c7cfd6', 'y': 'd6223a', 'Y': 'ff6b7d'}
DISHES = {'barbecue_ribs': """
................
................
................
..b..b..b..b....
..B..B..B..B....
.oRhoRhoRhoRho..
.oRhoRhoRhoRho..
.orRorRorRorRo..
.oRRoRRoRRoRRo..
.orRorRorRorRo..
.orrorrorrorro..
..o..o..o..o....
..b..b..b..b....
..B..B..B..B....
................
................""", 'kebab': """
................
.............sS.
............sS..
..........MMs...
.........mMMm...
........ggmm....
.......CCgg.....
......cCCc......
.....MMcc.......
....mMMm........
...ggmm.........
..CCgg..........
.cCCc...........
.scc............
sS..............
................""", 'grilled_salmon': """
................
................
................
................
....ppPPPPpp....
...pPkPPkPPkp...
..pPkPPkPPkPPp..
..plllllllllkp..
..pkPPkPPkPPkp.y
.WwppkppkppkwyYy
WwwwwwwwwwgwwyyW
.WwwwwwwggwwwwW.
..WWwwwwwwwwWW..
....WWWWWWWW....
................
................"""}
for n, art in DISHES.items():
    im = Image.new('RGBA', (16, 16))
    for y, row in enumerate(art.strip('\n').split('\n')):
        assert len(row) == 16, (n, y, len(row))
        for x, c in enumerate(row):
            if PAL[c]: im.putpixel((x, y), HEX(PAL[c]) + (255,))
    png(im, A/f'textures/item/{n}.png', R/f'textures/items/lf_{n}.png')

# ================================================================ shapes. Everything faces north, the front is at z = 0.
GARDEN = [F((1,0,2),(3,10,4),'wood'),F((13,0,2),(15,10,4),'wood'),F((1,0,12),(3,10,14),'wood'),F((13,0,12),(15,10,14),'wood'),
          F((3,6,1.5),(13,7,4.5),'wood'),F((3,5.5,5),(13,6.5,8),'wood'),F((3,5,8.5),(13,6,12),'wood'),F((3,4,3),(4,6,12),'wood'),F((12,4,3),(13,6,12),'wood'),
          F((0,10,1),(4,11,14),'wood'),F((12,10,1),(16,11,14),'wood'),F((3,8,13.5),(13,10,14.5),'wood'),F((3,14,13.5),(13,15.5,14.5),'wood')]
GARDEN += [F((x,5,12),(x+1.75,h,13.5),'wood') for x, h in zip((3, 5.05, 7.1, 9.15, 11.25), (18, 20, 21, 20, 18))]
PATIO = [F((x,0,z),(x+2,2,z+2),'metal') for x in (1, 13) for z in (2, 13)] + [F((1,2,2),(15,6,15),'wicker'),F((1,6,2),(3,11,13),'wicker'),F((13,6,2),(15,11,13),'wicker'),F((1,6,13),(15,18,15),'wicker'),
         F((3,6,1.5),(13,8.5,13),'wool'),F((3.5,8.5,11),(12.5,16.5,13),'wool')]
_side = dict(north='wicker', south='wicker', east='wicker', west='wicker', down='wicker')
TABLE_TOP = [F((0,14,0),(16,16,16),'top',**_side)]
TABLE_LEG = [F((1,0,1),(3,14,3),'wicker')]
TABLE_LEGS = [F((x,0,z),(x+2,14,z+2),'wicker') for z in (1, 13) for x in (1, 13)]
PIT = [F((3,0,0),(13,6,3),'stone'),F((3,0,13),(13,6,16),'stone'),F((0,0,3),(3,6,13),'stone'),F((13,0,3),(16,6,13),'stone'),
       *[F((x,0,z),(x+2,5,z+2),'stone') for x in (1, 13) for z in (1, 13)],
       F((3,0,3),(13,2,13),'ember'),F((3.5,2,5),(12.5,4,7),'log'),F((3.5,2,9),(12.5,4,11),'log'),F((5,4,3.5),(7,6,12.5),'log'),F((9,4,3.5),(11,6,12.5),'log')]
_none = lambda *keep: {f: True for f in ('north', 'south', 'east', 'west', 'up', 'down') if f not in keep}
FIRE = [((1,4,8),(15,18,8),'fire',{},_none('north','south')),((8,4,1),(8,18,15),'fire',{},_none('east','west'))]


def walls(x0, z0, x1, z1, y0, y1, t, th=1):
    return [F((x0,y0,z0),(x1,y1,z0+th),t),F((x0,y0,z1-th),(x1,y1,z1),t),F((x0,y0,z0+th),(x0+th,y1,z1-th),t),F((x1-th,y0,z0+th),(x1,y1,z1-th),t)]


_kettle = legs(4,4,12,12,1,7,'metal') + [F((4.5,2.5,4.5),(11.5,3,11.5),'metal'),F((4,6,4),(12,7,12),'red')] + walls(3,3,13,13,7,12,'red') + [F((4,7,4),(12,9,12),'hot'),F((6,8.5,2.8),(10,9.5,3),'hot'),F((1.5,10,6),(3,11,10),'metal'),F((13,10,6),(14.5,11,10),'metal')]
_bars = lambda x0, x1, z0, z1, y: [F((x,y,z0),(x+.75,y+.5,z1),'metal') for x in [x0 + .6 + i * 1.6 for i in range(int((x1 - x0) / 1.6))]]
KETTLE = _kettle + [F((3,12,3),(13,15,13),'red'),F((4,15,4),(12,16,12),'red'),F((6.5,16,7.25),(9.5,17,8.75),'metal'),F((2.8,11.8,2.8),(13.2,12.3,13.2),'metal')]
KETTLE_OPEN = _kettle + _bars(4, 12, 4, 12, 11) + [F((3,12,13),(13,22,15.5),'red'),F((4,13,12.5),(12,21,13),'black'),F((7.25,15.5,15.5),(8.75,18.5,16),'metal')]
_cart = [F((x,0,z),(x+2,1.5,z+2),'black') for x in (3.5, 10.5) for z in (4, 11)] + [F((3,1.5,3),(13,10,14),'steel'),F((3.75,2,2.8),(7.75,7,3),'black'),F((8.25,2,2.8),(12.25,7,3),'black'),F((7,3.5,2.4),(7.4,5.5,2.8),'steel'),F((8.6,3.5,2.4),(9,5.5,2.8),'steel'),
         F((0,10,4),(3,11,13),'steel'),F((13,10,4),(16,11,13),'steel')] + [F((x,8,2),(x+1.25,9.25,3),'black') for x in (4.25, 7.4, 10.5)] + walls(3,3,13,14,10,13,'steel') + [F((4,10,4),(12,11,13),'hot'),F((4,12,2.8),(12,12.5,3),'hot')]
GRILL = _cart + [F((3,13,3),(13,17,14),'steel'),F((3.5,17,4),(12.5,18,13.5),'steel'),F((4,13.8,2),(12,14.6,3),'black'),F((7,15.2,2.7),(9,16.7,3),'white')]
GRILL_OPEN = _cart + _bars(4, 12, 4, 13, 12) + [F((3,13,12),(13,23,14.5),'steel'),F((4,14,11.5),(12,22,12),'black'),F((4,21.5,10.8),(12,22.3,11.5),'black')]

POLE_LOW = [F((4,0,4),(12,2,12),'stone'),F((7,2,7),(9,3,9),'metal'),F((7.5,3,7.5),(8.5,16,8.5),'metal')]


def quarters(lo, hi, y0, y1, t):
    """Wider than one picture: four parts, without the faces between them."""
    out = []
    for x0, x1, cx in ((lo, 8, 'east'), (8, hi, 'west')):
        for z0, z1, cz in ((lo, 8, 'south'), (8, hi, 'north')): out.append(((x0, y0, z0), (x1, y1, z1), t, {}, {cx: True, cz: True}))
    return out


SHADE = whole([F((7.5,0,7.5),(8.5,23,8.5),'metal')]) + quarters(-7, 23, 16, 17.5, 'wool') + quarters(-3, 19, 17.5, 19, 'white') + whole([F((1,19,1),(15,20.5,15),'wool'),F((5,20.5,5),(11,22,11),'white')])
SHADE += [c for x0, x1, cut in ((-7, 8, 'east'), (8, 23, 'west')) for z0, z1 in ((-7, -6.5), (22.5, 23)) for c in [((x0,14.5,z0),(x1,16,z1),'white',{},{cut: True, 'up': True})]]
SHADE += [c for z0, z1, cut in ((-6.5, 8, 'south'), (8, 22.5, 'north')) for x0, x1 in ((-7, -6.5), (22.5, 23)) for c in [((x0,14.5,z0),(x1,16,z1),'white',{},{cut: True, 'up': True})]]
FURLED = whole([F((7.5,0,7.5),(8.5,23,8.5),'metal'),F((5.5,1,5.5),(10.5,5,10.5),'wool'),F((6,5,6),(10,6.5,10),'white'),F((6,6.5,6),(10,16,10),'wool'),F((6.5,16,6.5),(9.5,21,9.5),'wool'),F((7,21,7),(9,22,9),'white')])
# In the hand it is one thing, at half its size.
half = lambda bs, up=0: [(tuple(8 + (v - 8) / 2 if i != 1 else (v + up) / 2 for i, v in enumerate(a)), tuple(8 + (v - 8) / 2 if i != 1 else (v + up) / 2 for i, v in enumerate(b)), t, k, c) for a, b, t, k, c in bs]
PARASOL_ITEM = half(whole(POLE_LOW)) + half(SHADE, 16)

# ================================================================ Java
own, van = (lambda t: f'{ID}:block/{t}'), (lambda t: f'minecraft:block/{t}')
Y = {'north': 0, 'east': 90, 'south': 180, 'west': 270}
names, mineable = {}, {'axe': [], 'pickaxe': []}


def template(name, boxes, **more): w(A/f'models/block/template/{name}.json', {'parent': 'minecraft:block/block', **more, 'elements': java(boxes)})
def model(name, of, tex, particle): w(A/f'models/block/{name}.json', {'parent': f'{ID}:block/template/{of}', 'textures': {'particle': tex[particle], **tex}})
def turned(m, f='north'): return {'model': f'{ID}:block/{m}', **({'y': Y[f]} if Y[f] else {})}
def item(name, m=None): w(A/f'items/{name}.json', {'model': {'type': 'minecraft:model', 'model': f'{ID}:{m or "block/" + name}'}})


def drops(name, *extra):
    w(D/f'loot_table/blocks/{name}.json', {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': f'{ID}:{name}', 'functions': [
        {'function': 'minecraft:copy_components', 'source': 'block_entity', 'include': ['minecraft:custom_name']}]}], 'conditions': [{'condition': 'minecraft:survives_explosion'}, *extra]}]})


def shaped(name, pattern, key, need, count=1, group=None):
    w(D/f'recipe/{name}.json', {'type': 'minecraft:crafting_shaped', 'category': 'misc', **({'group': group} if group else {}), 'key': key, 'pattern': pattern, 'result': {'count': count, 'id': f'{ID}:{name}'}})
    w(D/f'advancement/recipes/{name}.json', {'parent': 'minecraft:recipes/root', 'criteria': {'has_material': {'conditions': {'items': [{'items': need}]}, 'trigger': 'minecraft:inventory_changed'},
        'has_the_recipe': {'conditions': {'recipe': f'{ID}:{name}'}, 'trigger': 'minecraft:recipe_unlocked'}}, 'requirements': [['has_the_recipe', 'has_material']], 'rewards': {'recipes': [f'{ID}:{name}']}})
    w(B/f'recipes/patio/{name}.json', {'format_version': '1.21.0', 'minecraft:recipe_shaped': {'description': {'identifier': f'lf:{name}'}, 'tags': ['crafting_table'], 'unlock': [{'item': need}],
        'pattern': pattern, 'key': {k: {'item': i} for k, i in key.items()}, 'result': {'item': f'lf:{name}', 'count': count}}})


facing = lambda n: w(A/f'blockstates/{n}.json', {'variants': {f'facing={f}': turned(n, f) for f in Y}})
template('garden_chair', whole(GARDEN)); template('patio_chair', whole(PATIO))
for wd in WOODS:
    n = f'{wd}_garden_chair'; names[n] = title(n); mineable['axe'].append(n); model(n, 'garden_chair', {'wood': van(wd + '_planks')}, 'wood'); item(n); drops(n); facing(n)
    shaped(n, ['P P', 'PPP', 'S S'], {'P': f'minecraft:{wd}_slab', 'S': 'minecraft:stick'}, f'minecraft:{wd}_slab', 2, 'garden_chair')
for c in COLORS:
    n = f'{c}_patio_chair'; names[n] = title(n); mineable['axe'].append(n); model(n, 'patio_chair', {'metal': own('fridge_handle'), 'wicker': own('wicker'), 'wool': van(c + '_wool')}, 'wicker'); item(n); drops(n); facing(n)
    shaped(n, ['B  ', 'BWB', 'B B'], {'B': 'minecraft:bamboo', 'W': f'minecraft:{c}_wool'}, 'minecraft:bamboo', 1, 'patio_chair')
n = 'patio_table'; names[n] = title(n); mineable['axe'].append(n); tex = {'wicker': own('wicker'), 'top': own('patio_top')}
for p, bs in (('', TABLE_TOP + TABLE_LEGS), ('_top', TABLE_TOP), ('_leg', TABLE_LEG)): template(n + p, whole(bs)); model(n + p, n + p, tex, 'wicker')
item(n); drops(n)
w(A/f'blockstates/{n}.json', {'multipart': [{'apply': turned(n + '_top')}] + [{'when': {a: 'false', b: 'false'}, 'apply': turned(n + '_leg', f)} for f, a, b in
    (('north', 'north', 'west'), ('east', 'north', 'east'), ('south', 'south', 'east'), ('west', 'south', 'west'))]})
shaped(n, ['BBB', 'B B', 'B B'], {'B': 'minecraft:bamboo'}, 'minecraft:bamboo', 2)
n = 'fire_pit'; names[n] = title(n); mineable['pickaxe'].append(n)
pit = lambda lit: {'stone': van('cobblestone'), 'log': van('oak_log'), 'ember': own('room_hot' if lit else 'room_black')}
template(n, whole(PIT)); template(n + '_lit', whole(PIT) + FIRE, ambientocclusion=False)
model(n, n, pit(False), 'stone'); model(n + '_lit', n + '_lit', {**pit(True), 'fire': van('campfire_fire')}, 'stone'); item(n, f'block/{n}_lit'); drops(n)
w(A/f'blockstates/{n}.json', {'variants': {'lit=false': turned(n), 'lit=true': turned(n + '_lit')}})
shaped(n, ['CFC', 'CCC'], {'C': 'minecraft:cobblestone', 'F': 'minecraft:campfire'}, 'minecraft:campfire')
grill = lambda lit: {'metal': own('fridge_handle'), 'black': own('room_black'), 'hot': own('room_hot' if lit else 'room_grill')}
KINDS = {'kettle_grill': (KETTLE, KETTLE_OPEN, lambda l: {**grill(l), 'red': own('room_b_red')}, 'red', ['BBB', 'IFI', 'I I'], {'F': 'minecraft:campfire'}),
         'grill': (GRILL, GRILL_OPEN, lambda l: {'black': own('room_black'), 'hot': grill(l)['hot'], 'metal': own('fridge_handle'), 'steel': own('room_steel'), 'white': own('room_white')}, 'steel', ['III', 'BFB', 'I I'], {'F': 'minecraft:furnace'})}
for n, (shut, open_, tex, main, pattern, key) in KINDS.items():
    names[n] = title(n); mineable['pickaxe'].append(n)
    for o, bs in (('', shut), ('_open', open_)):
        template(n + o, whole(bs))
        for l in ('', '_lit'): model(n + o + l, n + o, {k: v for k, v in tex(bool(l)).items()}, main)
    w(A/f'blockstates/{n}.json', {'variants': {f'facing={f},lit={l},open={o}': turned(n + ('_open' if o == 'true' else '') + ('_lit' if l == 'true' else ''), f) for f in Y for l in ('false', 'true') for o in ('false', 'true')}})
    item(n); drops(n); shaped(n, pattern, {'B': 'minecraft:iron_bars', 'I': 'minecraft:iron_ingot', **key}, 'minecraft:iron_bars')
template('parasol_lower', whole(POLE_LOW)); template('parasol_upper', SHADE); template('parasol_folded', FURLED)
w(A/'models/item/template/parasol.json', {'parent': 'minecraft:block/block', 'elements': java(PARASOL_ITEM), 'display': {
    'gui': {'rotation': [20, 225, 0], 'translation': [0, -1.5, 0], 'scale': [.72]*3}, 'ground': {'translation': [0, 2, 0], 'scale': [.4]*3}, 'fixed': {'translation': [0, -1.5, 0], 'scale': [.7]*3},
    'thirdperson_righthand': {'rotation': [60, 45, 0], 'translation': [0, 3, 0], 'scale': [.5]*3}, 'firstperson_righthand': {'rotation': [0, 135, 0], 'translation': [0, 0, 0], 'scale': [.4]*3}, 'firstperson_lefthand': {'rotation': [0, 135, 0], 'translation': [0, 0, 0], 'scale': [.4]*3}}})
for c in COLORS:
    n = f'{c}_parasol'; names[n] = title(n); mineable['axe'].append(n); tex = {'metal': own('room_white'), 'stone': van('smooth_stone'), 'wool': van(c + '_wool'), 'white': van('white_wool')}
    for p in ('lower', 'upper', 'folded'): model(f'{n}_{p}', 'parasol_' + p, tex, 'wool')
    w(A/f'models/item/{n}.json', {'parent': f'{ID}:item/template/parasol', 'textures': {'particle': tex['wool'], **tex}}); item(n, 'item/' + n)
    drops(n, {'condition': 'minecraft:block_state_property', 'block': f'{ID}:{n}', 'properties': {'half': 'lower'}})
    w(A/f'blockstates/{n}.json', {'variants': {f'half={h},open={o}': turned(f'{n}_' + ('lower' if h == 'lower' else 'upper' if o == 'true' else 'folded')) for h in ('lower', 'upper') for o in ('false', 'true')}})
    shaped(n, ['WWW', ' S ', ' T '], {'W': f'minecraft:{c}_wool', 'S': 'minecraft:stick', 'T': 'minecraft:stone'}, f'minecraft:{c}_wool', 1, 'parasol')
DISH_NAMES = {n: title(n) for n in DISHES}
for n in DISHES:
    item(n, 'item/' + n); w(A/f'models/item/{n}.json', {'parent': 'minecraft:item/generated', 'textures': {'layer0': f'{ID}:item/{n}'}})
for tool, bs in mineable.items():
    p = MC/f'tags/block/mineable/{tool}.json'; j = load(p); j['values'] += [x for x in (f'{ID}:{b}' for b in bs) if x not in j['values']]; w(p, j)
p = A/'lang/en_us.json'; j = load(p); j.update({f'block.{ID}.{n}': v for n, v in names.items()}); j.update({f'item.{ID}.{n}': v for n, v in DISH_NAMES.items()}); w(p, j)

# ================================================================ Bedrock
geo = [bedrock('garden_chair', {'box': whole(GARDEN)}), bedrock('patio_chair', {'box': whole(PATIO)}),
       bedrock('patio_table', {'top': whole(TABLE_TOP), **{f'leg_{c}': whole([l]) for c, l in zip(('nw', 'ne', 'sw', 'se'), TABLE_LEGS)}}),
       bedrock('fire_pit', {'box': whole(PIT)}), bedrock('fire_pit_lit', {'box': whole(PIT) + FIRE}), bedrock('parasol_lower', {'box': whole(POLE_LOW)}), bedrock('parasol_upper', {'box': SHADE}), bedrock('parasol_folded', {'box': FURLED})]
for n, k in KINDS.items(): geo += [bedrock(n, {'box': whole(k[0])}), bedrock(n + '_open', {'box': whole(k[1])})]
w(R/'models/blocks/lf_patio.geo.json', {'format_version': '1.21.0', 'minecraft:geometry': geo})
p = R/'textures/terrain_texture.json'; j = load(p); j['texture_data'].update({k: {'textures': 'textures/blocks/' + v} for k, v in {
    'lf_wicker': 'lf_wicker', 'lf_patio_top': 'lf_patio_top', 'lf_cobble': 'cobblestone', 'lf_oak_log': 'log_oak', 'lf_smooth_stone': 'stone_slab_top'}.items()}); w(p, j)
p = R/'textures/item_texture.json'; icons = load(p); lang, sounds = {}, {}
TURN = [{'condition': f"q.block_state('minecraft:cardinal_direction') == '{f}'", 'components': {'minecraft:transformation': {'rotation': [0, r, 0]}}} for f, r in {'north': 0, 'west': 90, 'south': 180, 'east': -90}.items()]
WOODEN = {'minecraft:destructible_by_mining': {'seconds_to_destroy': 1}, 'minecraft:destructible_by_explosion': {'explosion_resistance': 3}, 'minecraft:flammable': {'catch_chance_modifier': 5, 'destroy_chance_modifier': 20}}
box = lambda x, y, low=0: {'origin': [-x/2, low, -x/2], 'size': [x, y, x]}
st = lambda s: f"q.block_state('lf:{s}')"


def mats(tex, main):
    m = lambda t: {'texture': t, 'render_method': 'alpha_test', 'ambient_occlusion': False, 'face_dimming': False} if t == 'campfire_fire' else {'texture': t, 'render_method': 'alpha_test' if 'campfire_fire' in tex.values() else 'opaque'}  # one block cannot mix the two
    return {'*': m(tex[main]), **{k: m(t) for k, t in tex.items()}}


def block(name, geometry, tex, main, sound, comps, states=None, perms=(), turns=True, menu='items'):
    sounds['lf:' + name] = {'sound': sound}; lang[f'tile.lf:{name}.name'] = names[name]
    perms = [*perms, *(TURN if turns else [])]
    w(B/f'blocks/patio/{name}.json', {'format_version': '1.21.120', 'minecraft:block': {'description': {'identifier': 'lf:' + name, 'menu_category': {'category': menu},
        **({'traits': {'minecraft:placement_direction': {'enabled_states': ['minecraft:cardinal_direction'], 'y_rotation_offset': 180}}} if turns else {}), **({'states': states} if states else {})},
        'components': {'minecraft:geometry': geometry, 'minecraft:material_instances': mats(tex, main), 'minecraft:light_dampening': 0, **comps}, **({'permutations': perms} if perms else {})}})


for wd in WOODS: block(f'{wd}_garden_chair', 'geometry.lf.garden_chair', {'wood': 'lf_wood_' + wd}, 'wood', 'wood', {'minecraft:collision_box': box(14, 7), 'minecraft:selection_box': box(16, 16), **WOODEN, 'lf:sit': {'height': 7}})
for c in COLORS: block(f'{c}_patio_chair', 'geometry.lf.patio_chair', {'metal': 'lf_fridge_handle', 'wicker': 'lf_wicker', 'wool': 'lf_wool_' + c}, 'wicker', 'wood', {'minecraft:collision_box': box(14, 8), 'minecraft:selection_box': box(14, 16), **WOODEN, 'lf:sit': {'height': 8}})
sides, perms = ('north', 'east', 'south', 'west'), []
for bits in range(16):
    on = {f: bool(bits >> i & 1) for i, f in enumerate(sides)}
    perms.append({'condition': ' && '.join(f'{st(f)} == {str(v).lower()}' for f, v in on.items()), 'components': {'minecraft:geometry': {'identifier': 'geometry.lf.patio_table', 'bone_visibility': {
        f'leg_{z[0]}{x[0]}': not on[z] and not on[x] for z in ('north', 'south') for x in ('west', 'east')}}}})
block('patio_table', 'geometry.lf.patio_table', {'wicker': 'lf_wicker', 'top': 'lf_patio_top'}, 'wicker', 'wood', {'minecraft:collision_box': box(16, 16), 'minecraft:selection_box': box(16, 16), **WOODEN, 'lf:joins': {}}, {f'lf:{f}': [False, True] for f in sides}, perms, False)
METAL = {'minecraft:destructible_by_mining': {'seconds_to_destroy': 1.5}, 'minecraft:destructible_by_explosion': {'explosion_resistance': 6}}
pit = lambda lit: {'stone': 'lf_cobble', 'log': 'lf_oak_log', 'ember': 'lf_room_hot' if lit else 'lf_room_black'}
block('fire_pit', 'geometry.lf.fire_pit', pit(False), 'stone', 'stone', {'minecraft:collision_box': box(16, 6), 'minecraft:selection_box': box(16, 6), **METAL, 'lf:switch': {}}, {'lf:lit': [True, False]},
      [{'condition': f'{st("lit")} == true', 'components': {'minecraft:geometry': 'geometry.lf.fire_pit_lit', 'minecraft:light_emission': 15, 'minecraft:material_instances': mats({**pit(True), 'fire': 'campfire_fire'}, 'stone')}}], False)
hot = lambda l: 'lf_room_hot' if l else 'lf_room_grill'
SKIN = {'kettle_grill': (lambda l: {'metal': 'lf_fridge_handle', 'black': 'lf_room_black', 'hot': hot(l), 'red': 'lf_room_b_red'}, 'red'),
        'grill': (lambda l: {'metal': 'lf_fridge_handle', 'black': 'lf_room_black', 'hot': hot(l), 'steel': 'lf_room_steel', 'white': 'lf_room_white'}, 'steel')}
for n, (tex, main) in SKIN.items():
    block(n, 'geometry.lf.' + n, tex(False), main, 'metal', {'minecraft:destructible_by_mining': {'seconds_to_destroy': 1.5}, 'minecraft:destructible_by_explosion': False, 'minecraft:loot': 'loot_tables/blocks/lf_none.json', 'lf:storage': {}, 'minecraft:tick': {'interval_range': [20, 20], 'looping': True}},
          {'lf:open': [False, True], 'lf:lit': [False, True]}, [{'condition': f'{st("lit")} == true', 'components': {'minecraft:light_emission': 10, 'minecraft:material_instances': mats(tex(True), main)}}, {'condition': f'{st("open")} == true', 'components': {'minecraft:geometry': f'geometry.lf.{n}_open'}}])
    j = load(B/'entities/furniture/stove_store.json'); j['minecraft:entity']['description']['identifier'] = f'lf:{n}_store'; w(B/f'entities/patio/{n}_store.json', j)
    j = load(R/'entity/furniture/stove_store.entity.json'); j['minecraft:client_entity']['description']['identifier'] = f'lf:{n}_store'; w(R/f'entity/patio/{n}_store.entity.json', j)
    lang[f'entity.lf:{n}_store.name'] = names[n]
for c, rgb in COLORS.items():
    n = f'{c}_parasol'; tex = {'metal': 'lf_room_white', 'stone': 'lf_smooth_stone', 'wool': 'lf_wool_' + c, 'white': 'lf_wool_white'}
    block(n, 'geometry.lf.parasol_lower', tex, 'wool', 'cloth', {'minecraft:collision_box': box(2, 16), 'minecraft:selection_box': box(8, 16), 'minecraft:destructible_by_mining': {'seconds_to_destroy': 1}, 'minecraft:destructible_by_explosion': False, 'lf:tall': {}, 'lf:parasol': {}},
          {'lf:open': [True, False], 'lf:top': [False, True]}, [{'condition': f'{st("top")} == true && {st("open")} == {o}', 'components': {'minecraft:geometry': f'geometry.lf.parasol_{g}'}} for o, g in (('true', 'upper'), ('false', 'folded'))], False, 'none')
    w(B/f'items/patio/{n}.json', {'format_version': '1.21.120', 'minecraft:item': {'description': {'identifier': 'lf:' + n, 'menu_category': {'category': 'items'}}, 'components': {'minecraft:icon': 'lf_' + n, 'minecraft:display_name': {'value': f'tile.lf:{n}.name'},
        'minecraft:max_stack_size': 64, 'minecraft:block_placer': {'block': 'lf:' + n, 'replace_block_item': True}}}})
    cloth = {'wool': panel(rgb, n=6), 'white': panel('e9ecec', n=4), 'metal': panel('d5d9dc'), 'stone': panel('9e9e9e')}
    png(draw(PARASOL_ITEM, cloth, size=(64, 64), scale=2.75, mid=(8, 9.8, 8), pitch=18), R/f'textures/items/lf_{n}.png'); icons['texture_data']['lf_' + n] = {'textures': 'textures/items/lf_' + n}
FOOD = {'barbecue_ribs': (14, .9), 'kebab': (12, .9), 'grilled_salmon': (11, .9)}
for n, (food, sat) in FOOD.items():
    j = load(B/'items/furniture/burger.json'); i = j['minecraft:item']; i['description']['identifier'] = 'lf:' + n; c = i['components']; c['minecraft:icon'] = 'lf_' + n; c['minecraft:display_name']['value'] = 'item.lf:' + n; c['minecraft:food'].update(nutrition=food, saturation_modifier=sat)
    w(B/f'items/patio/{n}.json', j); icons['texture_data']['lf_' + n] = {'textures': 'textures/items/lf_' + n}; lang['item.lf:' + n] = DISH_NAMES[n]
w(p, icons)
p = R/'blocks.json'; j = load(p); j.update(sounds); w(p, j)
p = R/'texts/en_US.lang'; t = p.read_text(encoding='utf-8'); have = {l.split('=')[0] for l in t.splitlines()}
p.write_text(t.rstrip('\n') + '\n' + ''.join(f'{k}={v}\n' for k, v in lang.items() if k not in have), encoding='utf-8', newline='\n')

if __name__ == '__main__':
    print(len(names), 'pieces,', len(DISHES), 'dishes')
