"""Writes every model, recipe, drop and name of both editions. Run it from anywhere: python3 tools/generate.py
Needs Pillow and numpy. The Java code in java/src and the scripts in bedrock/behavior/scripts are written by hand."""
raise SystemExit('This made the furniture of version 1.3.0. Running it now would delete everything newer. It is only kept to look things up in.')
import json, os, shutil
from pathlib import Path
from PIL import Image
from shapes import *

ROOT = Path(__file__).resolve().parent.parent
ID = 'living_furniture'
RES = ROOT/'java/src/main/resources'; A = RES/'assets'/ID; D = RES/'data'/ID; MC = RES/'data/minecraft'
B = ROOT/'bedrock/behavior'; R = ROOT/'bedrock/resource'
VERSION = [1, 3, 0]

WOODS = {'oak': 'planks_oak', 'spruce': 'planks_spruce', 'birch': 'planks_birch', 'jungle': 'planks_jungle', 'acacia': 'planks_acacia', 'dark_oak': 'planks_big_oak',
         'mangrove': 'mangrove_planks', 'cherry': 'cherry_planks', 'pale_oak': 'pale_oak_planks', 'bamboo': 'bamboo_planks', 'crimson': 'huge_fungus/crimson_planks', 'warped': 'huge_fungus/warped_planks'}
STRIPPED = {**{w: (f'stripped_{w}_log', f'stripped_{w}_log') for w in WOODS}, 'bamboo': ('stripped_bamboo_block', 'stripped_bamboo_block'),
            **{w: (f'stripped_{w}_log', f'stripped_{w}_log_side') for w in ('mangrove', 'cherry', 'pale_oak')},
            **{w: (f'stripped_{w}_stem', f'huge_fungus/stripped_{w}_stem_side') for w in ('crimson', 'warped')}}
COLORS = ['white', 'light_gray', 'gray', 'black', 'brown', 'red', 'orange', 'yellow', 'lime', 'green', 'cyan', 'light_blue', 'blue', 'purple', 'magenta', 'pink']
METALS = {'iron': 'iron_ingot', 'golden': 'gold_ingot', 'copper': 'copper_ingot'}
METAL_BLOCK = {'iron': 'iron_block', 'golden': 'gold_block', 'copper': 'copper_block'}
title = lambda s: s.replace('_', ' ').title()

for p in (A, D, MC, B/'blocks', B/'items', B/'entities', B/'recipes', B/'loot_tables', R):
    shutil.rmtree(p, ignore_errors=True)


def w(p, o):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(o if isinstance(o, str) else json.dumps(o, indent=2) + '\n', encoding='utf8', newline='\n')


def png(im, p):
    p.parent.mkdir(parents=True, exist_ok=True); im.save(p)


names, mineable = {}, {'axe': [], 'pickaxe': []}
own = lambda t: f'{ID}:block/{t}'
van = lambda t: f'minecraft:block/{t}'
Y = {'north': 0, 'east': 90, 'south': 180, 'west': 270}

# ================================================================ Java
for n, im in OWN.items(): png(im, A/f'textures/block/{n}.png')


def template(name, boxes, display=None):
    w(A/f'models/block/template/{name}.json', {'parent': 'minecraft:block/block', 'elements': java(boxes), **({'display': display} if display else {})})


def model(name, of, tex, particle):
    w(A/f'models/block/{name}.json', {'parent': f'{ID}:block/template/{of}', 'textures': {'particle': tex.get(particle, particle), **tex}})


def turned(m, f='north'):
    return {'model': f'{ID}:block/{m}', **({'y': Y[f]} if Y[f] else {})}


def item(name, block_model=None):
    w(A/f'items/{name}.json', {'model': {'type': 'minecraft:model', 'model': f'{ID}:block/{block_model or name}'}})


def drops(name, extra=None):
    w(D/f'loot_table/blocks/{name}.json', {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': f'{ID}:{name}', **({'functions': [
        {'function': 'minecraft:copy_components', 'source': 'block_entity', 'include': ['minecraft:custom_name']}]} if extra is not None else {})}], 'conditions': [{'condition': 'minecraft:survives_explosion'}, *(extra or [])]}]})


def unlock(recipe, need, result):
    w(D/f'advancement/recipes/{recipe}.json', {'parent': 'minecraft:recipes/root', 'criteria': {
        'has_material': {'conditions': {'items': [{'items': need}]}, 'trigger': 'minecraft:inventory_changed'},
        'has_the_recipe': {'conditions': {'recipe': f'{ID}:{recipe}'}, 'trigger': 'minecraft:recipe_unlocked'}},
        'requirements': [['has_the_recipe', 'has_material']], 'rewards': {'recipes': [f'{ID}:{recipe}']}})


BEDROCK_TAG = {'#minecraft:planks': 'minecraft:planks', '#minecraft:wool': 'minecraft:wool'}


def shaped(name, pattern, key, need, count=1, group=None, unless=None):
    j = {'type': 'minecraft:crafting_shaped', 'category': 'misc', **({'group': group} if group else {}), 'key': key, 'pattern': pattern, 'result': {'count': count, 'id': f'{ID}:{name}'}}
    if unless: j = {'fabric:load_conditions': [{'condition': 'fabric:not', 'value': {'condition': 'fabric:registry_contains', 'registry': 'minecraft:block', 'values': [unless]}}], **j}
    w(D/f'recipe/{name}.json', j); unlock(name, need, name)
    ing = lambda i: {'tag': BEDROCK_TAG[i]} if i in BEDROCK_TAG else {'item': i}
    w(B/f'recipes/{name}.json', {'format_version': '1.21.0', 'minecraft:recipe_shaped': {'description': {'identifier': f'lf:{name}'}, 'tags': ['crafting_table'],
        'unlock': [ing(need)], 'pattern': pattern, 'key': {k: ing(i) for k, i in key.items()}, 'result': {'item': f'lf:{name}', 'count': count}}})


COUCH_PARTS = {n: whole(b) for n, b in COUCH.items()}
for n, b in COUCH_PARTS.items(): template('couch_' + n, b)
template('couch', COUCH_PARTS['base'] + COUCH_PARTS['arm_left'] + COUCH_PARTS['arm_right'])
for c in COLORS:
    n = f'{c}_couch'; tex = {'wool': van(f'{c}_wool'), 'foot': van('dark_oak_planks')}; names[n] = title(n)
    for p, b in COUCH_PARTS.items(): model(f'{n}_{p}', 'couch_' + p, {k: tex[k] for k in used(b)}, 'wool')
    model(n, 'couch', tex, 'wool'); item(n); drops(n)
    parts = []
    for f in Y:
        parts.append({'when': {'facing': f}, 'apply': turned(n + '_base', f)})
        for s in ('left', 'right'):
            for e in ('arm', 'back'): parts.append({'when': {'facing': f, s: e}, 'apply': turned(f'{n}_{e}_{s}', f)})
    w(A/f'blockstates/{n}.json', {'multipart': parts})
    shaped(n, ['W W', 'WWW', 'P P'], {'W': f'minecraft:{c}_wool', 'P': '#minecraft:planks'}, f'minecraft:{c}_wool', group='couch')
    w(D/f'recipe/dye_{n}.json', {'type': 'minecraft:crafting_shapeless', 'category': 'misc', 'group': 'couch_dye', 'ingredients': [f'#{ID}:couches', f'minecraft:{c}_dye'], 'result': {'count': 1, 'id': f'{ID}:{n}'}})
    unlock('dye_' + n, f'#{ID}:couches', n)
    w(B/f'recipes/dye_{n}.json', {'format_version': '1.21.0', 'minecraft:recipe_shapeless': {'description': {'identifier': f'lf:dye_{n}'}, 'tags': ['crafting_table'], 'unlock': [{'item': f'minecraft:{c}_dye'}],
        'ingredients': [{'tag': 'lf:couches'}, {'item': f'minecraft:{c}_dye'}], 'result': {'item': f'lf:{n}', 'count': 1}}})
for t in ('block', 'item'): w(D/f'tags/{t}/couches.json', {'values': [f'{ID}:{c}_couch' for c in COLORS]})

template('chair', whole(CHAIR)); template('nightstand', whole(NIGHTSTAND)); template('nightstand_open', whole(NIGHTSTAND_OPEN))
for t, s in (('table', TABLE), ('coffee_table', COFFEE_TABLE)):
    span = s['leg'][0]
    lo, hi = span[0][0], span[1][0]
    corners = [((lo if x == 0 else 16-hi), (lo if z == 0 else 16-hi)) for z in (0, 1) for x in (0, 1)]
    s['legs'] = [F((x, 0, z), (x+hi-lo, span[1][1], z+hi-lo), 'wood') for x, z in corners]
    template(t + '_top', whole(s['top'])); template(t + '_leg', whole(s['leg'])); template(t, whole(s['top'] + s['legs']))
for wd in WOODS:
    tex = {'wood': van(wd + '_planks')}; planks = f'minecraft:{wd}_planks'
    n = wd + '_chair'; names[n] = title(n); model(n, 'chair', tex, 'wood'); item(n); drops(n); mineable['axe'].append(n)
    w(A/f'blockstates/{n}.json', {'variants': {f'facing={f}': turned(n, f) for f in Y}})
    shaped(n, ['P  ', 'PPP', 'S S'], {'P': planks, 'S': 'minecraft:stick'}, planks, 2, 'chair')
    for t, pat in (('table', ['PPP', 'S S', 'S S']), ('coffee_table', ['PPP', 'S S'])):
        n = f'{wd}_{t}'; names[n] = title(n); mineable['axe'].append(n)
        for p in ('', '_top', '_leg'): model(n + p, t + p, tex, 'wood')
        item(n); drops(n)
        w(A/f'blockstates/{n}.json', {'multipart': [{'apply': turned(n + '_top')}] + [{'when': {a: 'false', b: 'false'}, 'apply': turned(n + '_leg', f)} for f, a, b in
            (('north', 'north', 'west'), ('east', 'north', 'east'), ('south', 'south', 'east'), ('west', 'south', 'west'))]})
        shaped(n, pat, {'P': planks, 'S': 'minecraft:stick'}, planks, 2, t)
    n = wd + '_nightstand'; names[n] = title(n); mineable['axe'].append(n); t2 = {**tex, 'drawer': van(STRIPPED[wd][0]), 'metal': own('fridge_handle')}
    model(n, 'nightstand', t2, 'wood'); model(n + '_open', 'nightstand_open', t2, 'wood'); item(n); drops(n, [])
    w(A/f'blockstates/{n}.json', {'variants': {f'facing={f},open={str(o).lower()}': turned(n + ('_open' if o else ''), f) for f in Y for o in (False, True)}})
    shaped(n, ['PPP', 'PCP', 'S S'], {'P': planks, 'C': 'minecraft:chest', 'S': 'minecraft:stick'}, planks, 1, 'nightstand')

template('lamp', whole(LAMP)); names['lamp'] = 'Lamp'; mineable['axe'].append('lamp')
for l in ('', '_lit'): model('lamp' + l, 'lamp', {'metal': own('fridge_handle'), 'shade': own('shade' + l)}, 'shade')
w(A/'blockstates/lamp.json', {'variants': {'lit=false': turned('lamp'), 'lit=true': turned('lamp_lit')}}); item('lamp', 'lamp_lit'); drops('lamp')
shaped('lamp', ['WWW', 'WTW', ' S '], {'W': '#minecraft:wool', 'T': 'minecraft:torch', 'S': 'minecraft:stick'}, 'minecraft:torch')
template('chandelier', whole(CHANDELIER)); template('chandelier_lit', whole(CHANDELIER + FLAMES))
for m, ingot in METALS.items():
    n = m + '_chandelier'; names[n] = title(n); mineable['pickaxe'].append(n); tex = {'metal': van(METAL_BLOCK[m]), 'candle': own('candle')}
    model(n, 'chandelier', tex, 'metal'); model(n + '_lit', 'chandelier_lit', {**tex, 'flame': own('flame')}, 'metal'); item(n, n + '_lit'); drops(n)
    w(A/f'blockstates/{n}.json', {'variants': {'lit=false': turned(n), 'lit=true': turned(n + '_lit')}})
    shaped(n, [' I ', 'TIT', 'III'], {'I': f'minecraft:{ingot}', 'T': 'minecraft:torch'}, f'minecraft:{ingot}', 1, 'chandelier')

# The unseen light around a chandelier. Nothing to draw, but the game wants a model.
w(A/'models/block/glow.json', {'textures': {'particle': own('flame')}, 'elements': []}); w(A/'blockstates/glow.json', {'variants': {'': turned('glow')}}); names['glow'] = 'Chandelier Light'

for n, bs in {**COLD, **DOORS}.items():
    w(A/f'models/block/{n}.json', {'parent': 'minecraft:block/block', 'textures': {'particle': own('fridge_blue' if 'freezer' in n else 'fridge_white'), **{x: own(x) for x in used(bs)}}, 'elements': java(bs)})
disp = lambda s, y: {'gui': {'rotation': [30, 225, 0], 'translation': [0, y, 0], 'scale': [s]*3}, 'ground': {'translation': [0, 2, 0], 'scale': [.25]*3}, 'fixed': {'translation': [0, y, 0], 'scale': [s*.8]*3}, 'head': {'scale': [1]*3},
    'thirdperson_righthand': {'rotation': [75, 45, 0], 'translation': [0, 1.5, 0], 'scale': [.3]*3}, 'firstperson_righthand': {'rotation': [0, 135, 0], 'translation': [0, -1, 0], 'scale': [.35]*3}, 'firstperson_lefthand': {'rotation': [0, 135, 0], 'translation': [0, -1, 0], 'scale': [.35]*3}}
for n, bs, dsp, pat, k, ice in (('fridge', fridge_shut, disp(.42, -3.4), ['III', 'ICI', 'IPI'], 'P', 'packed_ice'), ('freezer', freezer_shut, disp(.62, 0), ['IBI', 'BCB', 'III'], 'B', 'blue_ice')):
    names[n] = title(n); mineable['pickaxe'].append(n); bs = whole(bs)
    w(A/f'models/item/{n}.json', {'parent': 'minecraft:block/block', 'textures': {'particle': own('fridge_white'), **{x: own(x) for x in used(bs)}}, 'elements': java(bs), 'display': dsp})
    w(A/f'items/{n}.json', {'model': {'type': 'minecraft:model', 'model': f'{ID}:item/{n}'}})
    # With a Living Seasons that has its own, the same nine things must not make two different fridges.
    shaped(n, pat, {'I': 'minecraft:iron_ingot', 'C': 'minecraft:chest', k: 'minecraft:' + ice}, 'minecraft:' + ice, unless='living_seasons:' + n)
drops('fridge', [{'condition': 'minecraft:block_state_property', 'block': f'{ID}:fridge', 'properties': {'half': 'lower'}}]); drops('freezer', [])
w(A/'blockstates/fridge.json', {'variants': {f'facing={f},half={h},open={str(o).lower()}': turned(f'fridge_{h}' + ('_open' if o else ''), f) for f in Y for h in ('lower', 'upper') for o in (False, True)}})
w(A/'blockstates/freezer.json', {'variants': {f'facing={f},open={str(o).lower()},type={t}': turned('freezer' + ('' if t == 'single' else '_' + t) + ('_open' if o else ''), f) for f in Y for o in (False, True) for t in ('single', 'left', 'right')}})
for tool, bs in mineable.items(): w(MC/f'tags/block/mineable/{tool}.json', {'replace': False, 'values': [f'{ID}:{b}' for b in bs]})
w(A/'lang/en_us.json', {**{f'block.{ID}.{n}': v for n, v in names.items()}, f'entity.{ID}.seat': 'Seat', f'container.{ID}.large_freezer': 'Large Freezer', f'itemGroup.{ID}': 'Living Furniture'})

# ================================================================ Bedrock
tex = {'lf_clear': 'lf_clear', **{f'lf_{n}': f'lf_{n}' for n in OWN}}
for n, im in OWN.items(): png(im, R/f'textures/blocks/lf_{n}.png')
tex.update({f'lf_wood_{k}': v for k, v in WOODS.items()}); tex.update({f'lf_drawer_{k}': STRIPPED[k][1] for k in WOODS})
tex.update({f'lf_wool_{c}': 'wool_colored_' + ('silver' if c == 'light_gray' else c) for c in COLORS}); tex.update({f'lf_metal_{m}': b for m, b in METAL_BLOCK.items()})
w(R/'textures/terrain_texture.json', {'resource_pack_name': ID, 'texture_name': 'atlas.terrain', 'padding': 8, 'num_mip_levels': 4, 'texture_data': {k: {'textures': 'textures/blocks/' + v} for k, v in tex.items()}})

geo = [bedrock('couch', COUCH_PARTS), bedrock('chair', {'box': whole(CHAIR)}), bedrock('nightstand', {'box': whole(NIGHTSTAND)}), bedrock('nightstand_open', {'box': whole(NIGHTSTAND_OPEN)}), bedrock('lamp', {'box': whole(LAMP)}),
       bedrock('chandelier', {'box': whole(CHANDELIER), 'flames': whole(FLAMES)})]
geo.append({'description': {'identifier': 'geometry.lf.glow', 'texture_width': 16, 'texture_height': 16, 'visible_bounds_width': 1, 'visible_bounds_height': 1, 'visible_bounds_offset': [0, 0.5, 0]},
            'bones': [{'name': 'box', 'pivot': [0, 0, 0], 'cubes': [{'origin': [-.5, 7.5, -.5], 'size': [1, 1, 1], 'uv': {f: {'uv': [0, 0], 'uv_size': [1, 1], 'material_instance': 'clear'} for f in ('north', 'south', 'east', 'west', 'up', 'down')}}]}]})
for t, s in (('table', TABLE), ('coffee_table', COFFEE_TABLE)): geo.append(bedrock(t, {'top': whole(s['top']), **{f'leg_{c}': whole([l]) for c, l in zip(('nw', 'ne', 'sw', 'se'), s['legs'])}}))
geo += [bedrock(n, {'box': b}) for n, b in COLD.items()]
w(R/'models/blocks/lf.geo.json', {'format_version': '1.21.0', 'minecraft:geometry': geo})

ROT = {'north': 0, 'west': 90, 'south': 180, 'east': -90}
TURN = [{'condition': f"q.block_state('minecraft:cardinal_direction') == '{f}'", 'components': {'minecraft:transformation': {'rotation': [0, r, 0]}}} for f, r in ROT.items()]
FACING = {'minecraft:placement_direction': {'enabled_states': ['minecraft:cardinal_direction'], 'y_rotation_offset': 180}}
box = lambda x, y: {'origin': [-x/2, 0, -x/2], 'size': [x, y, x]}


def mats(names, main):
    m = lambda t: {'texture': t, 'render_method': 'opaque'}
    return {'*': m(names[main]), **{k: m(t) for k, t in names.items()}}


sounds = {}
lang = []


def block(name, geometry, materials, main, sound, comps, states=None, perms=(), facing=True, category='items', solid=True):
    sounds['lf:' + name] = {'sound': sound}; lang.append(f'tile.lf:{name}.name={names[name]}')
    w(B/f'blocks/{name}.json', {'format_version': '1.21.120', 'minecraft:block': {'description': {'identifier': 'lf:' + name, 'menu_category': {'category': category}, **({'traits': FACING} if facing else {}), **({'states': states} if states else {})},
        'components': {'minecraft:geometry': geometry, 'minecraft:material_instances': mats(materials, main), 'minecraft:light_dampening': 0, **comps}, **({'permutations': [*perms, *(TURN if facing else [])]} if facing or perms else {})}})


WOODEN = {'minecraft:destructible_by_mining': {'seconds_to_destroy': 1}, 'minecraft:destructible_by_explosion': {'explosion_resistance': 3}, 'minecraft:flammable': {'catch_chance_modifier': 5, 'destroy_chance_modifier': 20}}
st = lambda s: f"q.block_state('lf:{s}')"
for c in COLORS:
    # Which parts show is written out for every state: plain yes and no is the documented way.
    perms = [{'condition': f'{st("left")} == {l} && {st("right")} == {r}', 'components': {'minecraft:geometry': {'identifier': 'geometry.lf.couch', 'bone_visibility': {'arm_left': l == 0, 'back_left': l == 2, 'arm_right': r == 0, 'back_right': r == 2}}}} for l in range(3) for r in range(3)]
    block(f'{c}_couch', 'geometry.lf.couch',
          {'wool': f'lf_wool_{c}', 'foot': 'lf_wood_dark_oak'}, 'wool', 'cloth',
          {'minecraft:collision_box': box(16, 9), 'minecraft:selection_box': box(16, 16), **WOODEN, 'lf:joins': {}, 'lf:sit': {'height': 9}}, {'lf:left': [0, 1, 2], 'lf:right': [0, 1, 2]}, perms)
    # Lets one dye recipe take a couch of any color.
    p = B/f'blocks/{c}_couch.json'; j = json.loads(p.read_text())
    w(B/f'items/{c}_couch.json', {'format_version': '1.21.120', 'minecraft:item': {'description': {'identifier': f'lf:{c}_couch', 'menu_category': {'category': 'items'}}, 'components': {
        'minecraft:icon': f'lf_{c}_couch', 'minecraft:display_name': {'value': f'tile.lf:{c}_couch.name'}, 'minecraft:max_stack_size': 64, 'minecraft:tags': {'tags': ['lf:couches']}, 'minecraft:block_placer': {'block': f'lf:{c}_couch', 'replace_block_item': True}}}})
    j['minecraft:block']['description']['menu_category'] = {'category': 'none'}; w(p, j)
for wd in WOODS:
    wood = {'wood': f'lf_wood_{wd}'}
    block(wd + '_chair', 'geometry.lf.chair', wood, 'wood', 'wood', {'minecraft:collision_box': box(12, 10), 'minecraft:selection_box': box(12, 16), **WOODEN, 'lf:sit': {'height': 10}})
    for t, h in (('table', 16), ('coffee_table', 8)):
        perms = []
        for bits in range(16):
            on = {f: bool(bits >> i & 1) for i, f in enumerate(Y)}
            leg = {'leg_nw': ('north', 'west'), 'leg_ne': ('north', 'east'), 'leg_sw': ('south', 'west'), 'leg_se': ('south', 'east')}
            perms.append({'condition': ' && '.join(f'{st(f)} == {str(v).lower()}' for f, v in on.items()), 'components': {'minecraft:geometry': {'identifier': 'geometry.lf.' + t, 'bone_visibility': {k: not on[a] and not on[b] for k, (a, b) in leg.items()}}}})
        block(f'{wd}_{t}', 'geometry.lf.' + t,
              wood, 'wood', 'wood', {'minecraft:collision_box': box(16, h), 'minecraft:selection_box': box(16, h), **WOODEN, 'lf:joins': {}}, {f'lf:{f}': [False, True] for f in Y}, perms, facing=False)
SHINE = [{'condition': f'{st("lit")} == true', 'components': {'minecraft:light_emission': 15}}]
block('lamp', 'geometry.lf.lamp', {'metal': 'lf_fridge_handle', 'shade': 'lf_shade_lit'}, 'shade', 'wood', {'minecraft:collision_box': box(10, 16), 'minecraft:selection_box': box(10, 16), **WOODEN, 'lf:switch': {}},
      {'lf:lit': [True, False]}, SHINE + [{'condition': f'{st("lit")} == false', 'components': {'minecraft:material_instances': mats({'metal': 'lf_fridge_handle', 'shade': 'lf_shade'}, 'shade')}}], facing=False)
for m in METALS:
    block(m + '_chandelier', 'geometry.lf.chandelier', {'metal': f'lf_metal_{m}', 'candle': 'lf_candle', 'flame': 'lf_flame'}, 'metal', 'iron',
          {'minecraft:collision_box': False, 'minecraft:selection_box': {'origin': [-7, 4, -7], 'size': [14, 12, 14]}, 'minecraft:destructible_by_mining': {'seconds_to_destroy': 1}, 'minecraft:destructible_by_explosion': {'explosion_resistance': 6},
           'minecraft:placement_filter': {'conditions': [{'allowed_faces': ['down']}]}, 'lf:switch': {}, 'lf:lights_room': {}, 'minecraft:tick': {'interval_range': [100, 100], 'looping': True}}, {'lf:lit': [True, False]},
          SHINE + [{'condition': f'{st("lit")} == false', 'components': {'minecraft:geometry': {'identifier': 'geometry.lf.chandelier', 'bone_visibility': {'flames': False}}}}], facing=False)

# Things that hold things: the block is only the look, an unseen entity keeps what is inside (see scripts/storage.js).
STORE = {'minecraft:destructible_by_mining': {'seconds_to_destroy': 1.5}, 'minecraft:destructible_by_explosion': False, 'minecraft:loot': 'loot_tables/blocks/lf_none.json', 'lf:storage': {},
         'minecraft:tick': {'interval_range': [20, 20], 'looping': True}}  # The game only takes it here, not in a permutation.
w(B/'loot_tables/blocks/lf_none.json', {'pools': []})

# The unseen light around a chandelier (see scripts/glow.js): a speck with a clear texture.
png(Image.new('RGBA', (16, 16)), R/'textures/blocks/lf_clear.png')
block('glow', 'geometry.lf.glow', {'clear': 'lf_clear'}, 'clear', 'cloth', {'minecraft:collision_box': False, 'minecraft:selection_box': False, 'minecraft:light_emission': 15, 'minecraft:replaceable': {},
      'minecraft:destructible_by_mining': False, 'minecraft:destructible_by_explosion': False, 'minecraft:loot': 'loot_tables/blocks/lf_none.json', 'minecraft:movable': {'movement_type': 'popped'},
      'minecraft:liquid_detection': {'detection_rules': [{'liquid_type': 'water', 'can_contain_liquid': False, 'on_liquid_touches': 'broken'}]}, 'lf:glow': {}, 'minecraft:tick': {'interval_range': [100, 100], 'looping': True}},
      {'lf:way': [*range(8)], 'lf:far': [*range(2, 9)], 'lf:drop': [*range(9)]}, facing=False, category='none')
p = B/'blocks/glow.json'; j = json.loads(p.read_text())
for m in j['minecraft:block']['components']['minecraft:material_instances'].values(): m['render_method'] = 'alpha_test'
w(p, j)


def store_item(name):
    w(B/f'items/{name}.json', {'format_version': '1.21.120', 'minecraft:item': {'description': {'identifier': 'lf:' + name, 'menu_category': {'category': 'items'}}, 'components': {'minecraft:icon': f'lf_{name}',
        'minecraft:display_name': {'value': f'tile.lf:{name}.name'}, 'minecraft:max_stack_size': 64, 'minecraft:block_placer': {'block': 'lf:' + name, 'replace_block_item': True}}}})


for wd in WOODS:
    m = {'wood': f'lf_wood_{wd}', 'drawer': f'lf_drawer_{wd}', 'metal': 'lf_fridge_handle'}
    block(wd + '_nightstand', 'geometry.lf.nightstand', m, 'wood', 'wood', STORE, {'lf:open': [False, True]}, [{'condition': f'{st("open")} == true', 'components': {'minecraft:geometry': 'geometry.lf.nightstand_open'}}])
cold = lambda n: mats({x: 'lf_' + x for x in used(COLD[n])}, 'fridge_blue' if 'freezer' in n else 'fridge_white')
for n in ('fridge', 'freezer'):
    perms = []
    for o in (False, True):
        for i, s in enumerate(('_lower', '_upper') if n == 'fridge' else ('', '_left', '_right')):
            g = n + s + ('_open' if o else ''); which = f"{st('top')} == {str(bool(i)).lower()}" if n == 'fridge' else f"{st('side')} == {i}"
            perms.append({'condition': f"{st('open')} == {str(o).lower()} && {which}", 'components': {'minecraft:geometry': 'geometry.lf.' + g, 'minecraft:material_instances': cold(g), **({'minecraft:light_emission': 8} if o else {})}})
    first = 'fridge_lower' if n == 'fridge' else 'freezer'
    block(n, 'geometry.lf.' + first, {x: 'lf_' + x for x in used(COLD[first])}, 'fridge_blue' if n == 'freezer' else 'fridge_white', 'iron', STORE, {'lf:open': [False, True], **({'lf:top': [False, True]} if n == 'fridge' else {'lf:side': [0, 1, 2]})}, perms, category='none')
    store_item(n)
HIT = lambda width, h, at: {'width': width, 'height': h + .02, 'pivot': at}
for n, slots, h, hits, label in (('fridge_store', 27, 2, [HIT(1.02, 2, [0, 1, 0])], 'Fridge'), ('freezer_store', 27, 1, [HIT(1.02, 1, [0, .5, 0])], 'Freezer'), ('nightstand_store', 27, 1, [HIT(1.02, 1, [0, .5, 0])], 'Nightstand'),
        *((f'large_freezer_store_{ax}', 54, 1, [HIT(1.02, 1, [q if ax == 'x' else 0, .5, q if ax == 'z' else 0]) for q in (-.5, .5)], 'Large Freezer') for ax in 'xz')):
    w(B/f'entities/{n}.json', {'format_version': '1.21.100', 'minecraft:entity': {'description': {'identifier': 'lf:' + n, 'is_spawnable': False, 'is_summonable': True, **({} if n == 'nightstand_store' else {'properties': {'lf:open': {'type': 'bool', 'default': False, 'client_sync': True}, 'lf:facing': {'type': 'int', 'range': [0, 3], 'default': 2, 'client_sync': True}}})}, 'components': {
        'minecraft:type_family': {'family': ['inanimate', 'lf_store']}, 'minecraft:health': {'value': 20, 'max': 20}, 'minecraft:inventory': {'container_type': 'container', 'inventory_size': slots, 'can_be_siphoned_from': True},
        'minecraft:collision_box': {'width': .8, 'height': h - .1}, 'minecraft:custom_hit_test': {'hitboxes': hits}, 'minecraft:damage_sensor': {'triggers': [{'cause': 'all', 'deals_damage': 'no'}]}, 'minecraft:knockback_resistance': {'value': 1},
        'minecraft:pushable': {'is_pushable': False, 'is_pushable_by_piston': False}, 'minecraft:fire_immune': {}, 'minecraft:persistent': {}, 'minecraft:breathable': {'breathes_water': True}}}})
    lang.append(f'entity.lf:{n}.name={label}')
# The unseen seat. A rider's legs hang below the seat, as in a minecart.
w(B/'entities/seat.json', {'format_version': '1.21.100', 'minecraft:entity': {'description': {'identifier': 'lf:seat', 'is_spawnable': False, 'is_summonable': True}, 'components': {
    'minecraft:type_family': {'family': ['inanimate', 'lf_seat']}, 'minecraft:health': {'value': 1, 'max': 1}, 'minecraft:collision_box': {'width': .01, 'height': .01}, 'minecraft:damage_sensor': {'triggers': [{'cause': 'all', 'deals_damage': 'no'}]},
    'minecraft:pushable': {'is_pushable': False, 'is_pushable_by_piston': False}, 'minecraft:fire_immune': {}, 'minecraft:breathable': {'breathes_water': True}, 'minecraft:physics': {'has_gravity': False, 'has_collision': False},
    'minecraft:rideable': {'seat_count': 1, 'family_types': ['player'], 'interact_text': 'action.interact.sit', 'seats': {'position': [0, -.25, 0]}}}}})
lang += ['entity.lf:seat.name=Seat', 'action.interact.sit=Sit']
w(R/'models/entity/lf_unseen.geo.json', {'format_version': '1.12.0', 'minecraft:geometry': [{'description': {'identifier': 'geometry.lf.unseen', 'texture_width': 16, 'texture_height': 16, 'visible_bounds_width': 1, 'visible_bounds_height': 1, 'visible_bounds_offset': [0, 0, 0]}, 'bones': [{'name': 'box', 'pivot': [0, 0, 0]}]}]})
for n in ('seat', 'nightstand_store'):
    w(R/f'entity/{n}.entity.json', {'format_version': '1.10.0', 'minecraft:client_entity': {'description': {'identifier': 'lf:' + n, 'materials': {'default': 'entity_alphatest'}, 'textures': {'default': 'textures/blocks/lf_fridge_white'}, 'geometry': {'default': 'geometry.lf.unseen'}, 'render_controllers': ['controller.render.default']}}})
# The helper of a fridge or a freezer also draws the door, which swings like the lid of a chest. An entity has one picture: the tiles side by side.
tiles = ['fridge_' + t for t in ('door', 'badge', 'inside', 'shelf', 'handle', 'blue')]; sheet = Image.new('RGBA', (128, 16))
for i, t in enumerate(tiles): sheet.paste(OWN[t].convert('RGBA'), (i*16, 0))
png(sheet, R/'textures/entity/lf_cold_doors.png')


def door(name, boxes, wide, pivot):
    cubes = []
    for a, b, t, k in boxes:
        fs = {}
        for f in FACES:
            u, v, ww, h = uv(a, b, f); fs[f] = {'uv': [u + 16*tiles.index(k.get(f, t)), v], 'uv_size': [ww, h]}
        # A little smaller than the door of the block, which hides it while it is shut.
        cubes.append({'origin': [wide/2 - b[0], a[1], a[2] - 8], 'size': [b[i] - a[i] for i in range(3)], 'inflate': -.04, 'uv': fs})
    return {'description': {'identifier': 'geometry.lf.' + name, 'texture_width': 128, 'texture_height': 16, 'visible_bounds_width': 5, 'visible_bounds_height': 4, 'visible_bounds_offset': [0, 1, 0]},
            'bones': [{'name': 'box', 'pivot': [0, 0, 0]}, {'name': 'door', 'parent': 'box', 'pivot': pivot, 'cubes': cubes}]}


w(R/'models/entity/lf_cold_doors.geo.json', {'format_version': '1.12.0', 'minecraft:geometry': [door('fridge_door', fridge_door, 16, [7, 0, -6]), door('freezer_lid', freezer_lid, 16, [0, 14.5, 6.5]), door('large_freezer_lid', big_lid, 32, [0, 14.5, 6.5])]})
way = {'rotation': [0, "q.property('lf:facing') * 90 - q.body_y_rotation", 0]}
w(R/'animations/lf_cold_doors.animation.json', {'format_version': '1.8.0', 'animations': {'animation.lf.fridge_door': {'loop': True, 'bones': {'box': way, 'door': {'rotation': [0, '-90 * v.swing', 0]}}},
    'animation.lf.freezer_lid': {'loop': True, 'bones': {'box': way, 'door': {'rotation': ['-90 * v.swing', 0, 0]}}}}})
for n, g, an in (('fridge_store', 'fridge_door', 'fridge_door'), ('freezer_store', 'freezer_lid', 'freezer_lid'), ('large_freezer_store_x', 'large_freezer_lid', 'freezer_lid'), ('large_freezer_store_z', 'large_freezer_lid', 'freezer_lid')):
    # Half a second, like a chest: quick at first and then slowing down.
    w(R/f'entity/{n}.entity.json', {'format_version': '1.10.0', 'minecraft:client_entity': {'description': {'identifier': 'lf:' + n, 'materials': {'default': 'entity_alphatest'}, 'textures': {'default': 'textures/entity/lf_cold_doors'}, 'geometry': {'default': 'geometry.lf.' + g},
        'animations': {'swing': 'animation.lf.' + an}, 'scripts': {'initialize': ['v.moved = 0;', 'v.swing = 0;'], 'pre_animation': ["v.moved = math.clamp(v.moved + (q.property('lf:open') ? 2 : -2) * q.delta_time, 0, 1);", 'v.swing = 1 - math.pow(1 - v.moved, 3);'], 'animate': ['swing']},
        'render_controllers': ['controller.render.default']}}})
w(R/'blocks.json', {'format_version': [1, 1, 0], **sounds})
w(R/'texts/en_US.lang', '\n'.join(lang) + '\n'); w(R/'texts/languages.json', ['en_US'])

# Icons: the pictures the inventory shows.
def icon(boxes, T, scale, mid):
    im = draw(whole(boxes), T, size=(256, 256), scale=scale, mid=mid); return im.resize((32, 32), Image.LANCZOS)


WOOL = {'white': 'e9ecec', 'light_gray': '8e8e86', 'gray': '3e4447', 'black': '141519', 'brown': '724728', 'red': 'a12722', 'orange': 'f07613', 'yellow': 'f8c527', 'lime': '70b919', 'green': '546d1b', 'cyan': '158991', 'light_blue': '3aafd9', 'blue': '35399d', 'purple': '792aac', 'magenta': 'bd44b3', 'pink': 'ed8dac'}
icons = {'fridge': icon(fridge_shut, OWN, 6.4, (8, 16, 8)), 'freezer': icon(freezer_shut, OWN, 9.5, (8, 8, 8))}
for c in COLORS: icons[c + '_couch'] = icon(COUCH['base'] + COUCH['arm_left'] + COUCH['arm_right'], {'wool': panel(WOOL[c], n=6), 'foot': panel('432b14')}, 9.2, (8, 8, 8))
for n, im in icons.items(): png(im, R/f'textures/items/lf_{n}.png')
w(R/'textures/item_texture.json', {'resource_pack_name': ID, 'texture_name': 'atlas.items', 'texture_data': {f'lf_{n}': {'textures': f'textures/items/lf_{n}'} for n in icons}})

# Pack icon, both editions: a red couch.
im = Image.new('RGB', (128, 128), HEX('3b4a54')); c = draw(whole(COUCH['base'] + COUCH['arm_left'] + COUCH['arm_right']), {'wool': panel(WOOL['red'], n=6), 'foot': panel('432b14')}, size=(128, 128), scale=4.9, mid=(8, 8, 8)); im.paste(c, (0, 0), c)
for p in (A/'icon.png', B/'pack_icon.png', R/'pack_icon.png'): png(im, p)

U = lambda n: f'b7d3a9e2-51c4-4f0b-8a67-2e9f6c0d000{n}'
head = lambda name, text, n: {'name': name, 'description': text, 'uuid': U(n), 'version': VERSION, 'min_engine_version': [1, 26, 30]}
w(B/'manifest.json', {'format_version': 2, 'header': head('Living Furniture', 'Couches, chairs, tables, lamps, chandeliers, a fridge and a freezer.', 1), 'modules': [{'type': 'data', 'uuid': U(2), 'version': VERSION},
    {'type': 'script', 'language': 'javascript', 'entry': 'scripts/main.js', 'uuid': U(3), 'version': VERSION}], 'dependencies': [{'uuid': U(4), 'version': VERSION}, {'module_name': '@minecraft/server', 'version': '2.8.0'}]})
w(R/'manifest.json', {'format_version': 2, 'header': head('Living Furniture Resources', 'Looks for Living Furniture.', 4), 'modules': [{'type': 'resources', 'uuid': U(5), 'version': VERSION}], 'dependencies': [{'uuid': U(1), 'version': VERSION}]})
print(len(names) - 1, 'pieces of furniture')
