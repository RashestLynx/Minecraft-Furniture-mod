"""Cozy home: windows, floors and walls."""
from pieces import *

# ---------------------------------------------------------------- curtains and blinds: a click opens all that hang together
folds = lambda x0, x1, y0, y1: [F((x0 + i, y0, 13.25 if i // 2 % 2 else 13.75), (min(x0 + i + 2, x1), y1, 14.75), 'wool') for i in range(0, x1 - x0, 2)]
rod = {'up': NO}
P('curtain', colors('curtain', wool='wool_*'), [
    (rod, [F((0,14.5,14),(16,15.5,15),'rod')]), ({'up': NO, 'left': NO}, [F((0,14,13.5),(1,16,15.5),'rod')]), ({'up': NO, 'right': NO}, [F((15,14,13.5),(16,16,15.5),'rod')]),
    ({'open': NO, 'up': NO}, folds(0, 16, 0, 14.5)), ({'open': NO, 'up': YES}, folds(0, 16, 0, 16)),
    *[({'open': YES, 'up': u, side: NO}, folds(x, x + 4, 0, 16 if u else 14.5)) for u in (NO, YES) for side, x in (('left', 0), ('right', 12))]],
  {'rod': 'fridge_handle', 'main': 'wool'}, (['SSS', 'WWW', 'W W'], {'S': 'stick', 'W': '{v}_wool'}), need='{v}_wool', count=4, toggle='open', joins='sheet', solid=False, sound='cloth', hard=.4, dye=True, hits=[[0, 0, 13, 16, 16, 16]], click=('minecraft:block.wool.place', 'dig.cloth'))
slats = lambda n, y0, dy: [F((.5, y0 + i * dy, 13.75), (15.5, y0 + i * dy + min(dy * .8, 1.6), 14.5), 'wood') for i in range(n)]
P('blinds', woods('blinds', wood='wood_*'), [
    (rod, [F((0,14.5,13.5),(16,16,15),'wood')]), ({'open': NO, 'up': NO}, slats(7, .2, 2)), ({'open': NO, 'up': YES}, slats(8, .2, 2)), ({'open': YES, 'up': NO}, slats(6, 11, .6)),
    ({'open': NO}, [F((3,0,14.5),(3.4,14.5,14.7),'cord'),F((12.6,0,14.5),(13,14.5,14.7),'cord')])],
  {'cord': 'candle', 'main': 'wood'}, (['TTT', 'LLL', 'LLL'], {'L': '{v}_slab', 'T': 'string'}), count=4, toggle='open', joins='sheet', solid=False, hard=.4, hits=[[0, 0, 13, 16, 16, 16]], click=('minecraft:block.bamboo_wood_trapdoor.open', 'random.click'))

# ---------------------------------------------------------------- rugs
line = lambda x0, z0, x1, z1, y=1.05: F((x0, 1, z0), (x1, y, z1), 'line')
rug = [({}, [F((0,0,0),(16,1,16),'wool'), *[line(x, z, x + 2, z + 2) for x, z in ((7,3),(5,5),(9,5),(3,7),(7,7),(11,7),(5,9),(9,9),(7,11))]])]
for side, box in (('north', (2,1,14,2)), ('south', (2,14,14,15)), ('west', (1,2,2,14)), ('east', (14,2,15,14))): rug.append(({side: NO}, [line(*box)]))
for ns, z in (('north', 1), ('south', 14)):
    for we, x in (('west', 1), ('east', 14)):
        ex, ez = (0, 2) if we == 'west' else (14, 16), (0, 2) if ns == 'north' else (14, 16)
        rug += [({ns: NO, we: NO}, [line(x, z, x + 1, z + 1)]), ({ns: NO, we: YES}, [line(ex[0], z, ex[1], z + 1)]), ({ns: YES, we: NO}, [line(x, ez[0], x + 1, ez[1])])]
P('rug', colors('rug', wool='wool_*', line=lambda c: 'wool_light_blue' if c == 'white' else 'wool_white'), rug, {'main': 'wool'}, (['CSC'], {'C': '{v}_carpet', 'S': 'string'}), count=2, joins='flat', face=False, mount='floor', sound='cloth', hard=.2, dye=True)

# ---------------------------------------------------------------- walls
for h in range(12): own(f'clock_{h}')
PART = lambda w, h: {'uv': {'north': (0, 0, w, h)}}
FULL = {'uv': {'north': (0, 0, 16, 16)}}
wall = dict(mount='wall', solid=False, hard=.5)
P('wall_clock', woods('wall_clock', wood='wood_*'), [({}, [F((3,3,14.5),(13,13,16),'wood'),F((4,2,14.5),(12,3,16),'wood'),F((4,13,14.5),(12,14,16),'wood'),F((2,4,14.5),(3,12,16),'wood'),F((13,4,14.5),(14,12,16),'wood')])] +
  [({'pick': h}, [F((3.5,3.5,14.25),(12.5,12.5,14.5),f'c{h}',**PART(9, 9))]) for h in range(12)], {'main': 'wood', **{f'c{h}': f'clock_{h}' for h in range(12)}}, (['PPP', 'PCP', 'PPP'], {'P': '{v}_planks', 'C': 'clock'}), pick=12, first=10, clock=True, **wall)
own('mirror')
frame = lambda x0, y0, x1, y1, z=14.75: [F((x0, y0, z), (x1, y0 + 1, 16), 'wood'), F((x0, y1 - 1, z), (x1, y1, 16), 'wood'), F((x0, y0 + 1, z), (x0 + 1, y1 - 1, 16), 'wood'), F((x1 - 1, y0 + 1, z), (x1, y1 - 1, 16), 'wood')]
P('mirror', woods('mirror', wood='wood_*'), [({}, frame(2, 0, 14, 16) + [F((3,1,15.25),(13,15,16),'glass',**FULL)])], {'glass': 'mirror', 'main': 'wood'}, (['PGP', 'PGP', 'PIP'], {'P': '{v}_planks', 'G': 'glass_pane', 'I': 'iron_ingot'}), sound='glass', **wall)




for k in range(8): own(f'picture_{k}')
P('picture_frame', woods('picture_frame', wood='wood_*'), [({}, frame(1, 1, 15, 15))] + [({'pick': k}, [F((2,2,15.25),(14,14,16),f'p{k}',**PART(12, 12))]) for k in range(8)], {'main': 'wood', **{f'p{k}': f'picture_{k}' for k in range(8)}},
  (['LLL', 'LAL', 'LLL'], {'L': '{v}_slab', 'A': 'paper'}), count=2, pick=8, click=('minecraft:item.book.page_turn', 'item.book.page_turn'), **wall)

# ---------------------------------------------------------------- cushions, plants and vases
P('cushion', colors('cushion', wool='wool_*', dot=lambda c: 'wool_gray' if c == 'white' else 'wool_white'), [({}, [F((2,0,2),(14,3,14),'wool'),F((3,3,3),(13,4,13),'wool'),F((7,4,7),(9,4.25,9),'dot')])], {'main': 'wool'}, (['WFW'], {'W': '{v}_wool', 'F': 'feather'}), need='{v}_wool', seat=4, sound='cloth', hard=.3, dye=True)
own('leaf'); own('leaf_dark'); own('leaf_snake'); van('dirt', 'dirt', '866043'); van('terracotta', 'hardened_clay', '985e43'); van('oak_log', 'log_oak', '6d5532')
pot = [F((5.5,0,5.5),(10.5,1,10.5),'pot'),F((5,1,5),(11,5,11),'pot'),F((4.5,5,4.5),(11.5,7,11.5),'pot',up='soil')]
plants = {
    'potted_snake_plant': (pot + [F((x,7,z),(x+1.5,h,z+.5),'leaf') for x, z, h in ((5.5,6,16),(8,5.5,19),(9.5,7,14),(6.5,8,21),(9,8.5,18),(5.5,9.5,13),(7.5,10,16))], 'leaf_snake', 'bamboo'),
    'potted_monstera': (pot + [F((7.5,7,7.5),(8.5,14,8.5),'bark')] + [F(a, b, 'leaf') for a, b in (((2,13,5),(7.5,13.5,10)),((8.5,15,6),(14,15.5,11)),((5.5,17,1.5),(10.5,17.5,7.5)),((5,10.5,9),(10,11,14.5)),((9,11,1.5),(13.5,11.5,6.5)),((6,18.5,7),(10.5,19,12)))] +
        [F(a, b, 'bark') for a, b in (((6.5,13,7),(8,13.4,8)),((8,14,7.5),(9,15,8.5)),((7.75,13,7.75),(8.25,18.5,8.25)))], 'leaf_dark', 'jungle_leaves'),
    'potted_topiary': (pot + [F((7.25,7,7.25),(8.75,11,8.75),'bark'),F((4,11,4),(12,19,12),'leaf'),F((5,10,5),(11,20,11),'leaf'),F((3,12,5),(13,18,11),'leaf'),F((5,12,3),(11,18,13),'leaf')], 'leaf', 'oak_leaves'),
    'potted_bonsai': ([F((3,0,4),(13,3,12),'glaze',up='soil'),F((7,3,7),(9.5,7,9.5),'bark'),F((5.5,6,7),(8,9.5,9),'bark'),F((8.5,6,7.5),(11,8,9),'bark'),F((2.5,9,5),(9,12,11.5),'leaf'),F((4,12,6),(8,13.5,10),'leaf'),F((9,8,5.5),(14,10.5,11),'leaf')], 'leaf', 'oak_sapling')}
for n, (bs, leaf, item) in plants.items():
    P(n, one(n), [({}, bs)], {'pot': 'terracotta', 'soil': 'dirt', 'bark': 'oak_log', 'glaze': 'room_b_blue', 'leaf': leaf, 'main': 'leaf'}, (['L', 'S', 'F'], {'L': item, 'S': 'stick', 'F': 'flower_pot'}), need='flower_pot', sound='grass', hard=.2)
flowers = [('poppy', 'flower_rose', 'c0261e'), ('dandelion', 'flower_dandelion', 'f4d33c'), ('blue_orchid', 'flower_blue_orchid', '2fa8e0'), ('allium', 'flower_allium', 'b066dc'), ('oxeye_daisy', 'flower_oxeye_daisy', 'eeeeee')]
for f in flowers: van(*f, cut=True); CUT.add(f[0])
P('vase', colors('vase', glaze='concrete_*'), [({}, [F((6,0,6),(10,1,10),'glaze'),F((5,1,5),(11,2,11),'glaze'),F((4.5,2,4.5),(11.5,6,11.5),'glaze'),F((5.5,6,5.5),(10.5,7,10.5),'glaze'),F((6.5,7,6.5),(9.5,8,9.5),'glaze'),F((6,8,6),(10,9,10),'glaze',up='dark')])] +
  [({'pick': i + 1}, [F((1,8,8),(15,22,8),f[0],uv={'north': (1, 2, 14, 14), 'south': (1, 2, 14, 14)}),F((8,8,1),(8,22,15),f[0],uv={'west': (1, 2, 14, 14), 'east': (1, 2, 14, 14)})]) for i, f in enumerate(flowers)],
  {'dark': 'room_black', 'main': 'glaze', **{f[0]: f[0] for f in flowers}}, (['T T', 'T T', ' T '], {'T': '{v}_terracotta'}), pick=6, first=1, sound='glass', tool='pickaxe', burn=False, hard=.2, dye=True, hits=[[4.5, 0, 4.5, 11.5, 14, 11.5]], click=('minecraft:block.azalea_leaves.place', 'dig.grass'))
