"""docs/decorations.md with every recipe, and docs/decorations.png with one of every kind. Run after tools/pieces.py."""
import importlib
from PIL import Image, ImageDraw, ImageFont
import pieces
SETS = {'a_cozy': 'Cozy home', 'b_bedroom': 'Bedroom', 'c_living': 'Living room', 'd_kitchen': 'Kitchen and bathroom', 'e_garden': 'Garden', 'f_town': 'Town and shops', 'g_games': 'Fun and games', 'h_holidays': 'Holidays'}
DOES = {'curtain': 'All that hang together open and close with one click', 'blinds': 'Go up and down like curtains', 'rug': 'Rugs of one color join into a big one', 'wall_clock': 'Shows the hour. A click tells the exact time', 'mirror': 'Shiny, but shows no reflection', 'picture_frame': '8 pictures, a click shows the next', 'cushion': 'To sit on', 'vase': '5 flowers or none, a click changes them',
        'framed_bed': 'To sleep in', 'bunk_bed': 'Two people can sleep in it', 'wardrobe': '27 slots', 'vanity': '27 slots', 'fireplace': 'Joins into a wide one. A click lights it or puts it out', 'grandfather_clock': 'Shows the hour. A click tells the exact time', 'piano': 'Click the keys: low notes on the left, high ones on the right', 'piano_stool': 'To sit on', 'record_player': 'A click plays a record, another stops it', 'fish_tank': 'Gives some light', 'radio': 'Five stations. A click changes to the next, after the last one it is off', 'light_bulb': 'Hangs from the ceiling. A click turns it off and on',
        'tv_stand': '27 slots. Joins', 'ceiling_fan': 'A click turns on its light and it spins', 'kitchen_island': '27 slots. Joins', 'bar_stool': 'To sit on', 'shower': 'A click turns on the water', 'microwave': 'A click turns it on', 'toaster': 'A click pops the toast', 'coffee_maker': 'A click turns it on', 'range_hood': 'A click turns on its light', 'washing_machine': 'A click makes it spin', 'dryer': 'A click makes it spin', 'porch_swing': 'Seats two', 'hammock': 'To sit in',
        'picnic_table': 'Seats four', 'fountain': 'A click turns the water off and on', 'planter': 'Joins. A click changes the flowers', 'string_lights': 'Join. A click turns them off and on', 'colorful_string_lights': 'Join. A click turns them off and on', 'mailbox': '27 slots', 'hot_tub': 'Seats four. Sneak and click for the bubbles', 'street_lamp': 'Three blocks tall. A click turns it off and on', 'park_bench': 'To sit on. Joins', 'shop_sign': '8 signs, a click shows the next', 'road_sign': '6 signs, a click shows the next',
        'shop_shelf': '27 slots. Joins', 'cash_register': 'A click opens the drawer', 'vending_machine': 'One emerald buys a snack', 'road_barrier': 'Joins', 'pool_table': 'A click moves the balls', 'arcade_machine': 'A click starts a game on the screen', 'dartboard': 'A click throws a dart and tells the points', 'chess_table': 'A click moves the pieces', 'computer_desk': 'A click turns it on', 'gaming_chair': 'To sit on', 'christmas_tree': 'Three blocks tall. A click turns its lights off and on',
        'pumpkin': 'A click lights it or puts it out', 'banquet_table': 'Joins into a big one', 'candelabra': 'A click lights it or puts it out', 'menorah': 'A click lights it or puts it out'}
which = {}
for f in SETS:
    n = len(pieces.PIECES); importlib.import_module('sets.' + f)
    for p in pieces.PIECES[n:]: which.setdefault(f, []).append(p)
LABEL = {'one': '', 'wood': '12 woods', 'color': '16 colors'}


def many(p):
    v = [x for x, _ in p['variants'].values()]
    return '12 woods' if set(v) == set(pieces.WOODS) else '16 colors' if set(v) == set(pieces.COLORS) else '' if len(v) == 1 else ', '.join(pieces.title(n).replace(' ' + pieces.title(p['kind']), '').lower() for n in p['variants'])


def item(i):
    return i.replace('{v}_', '').replace('{v}', 'its stone').replace('_', ' ')


name = lambda p: pieces.title(p['kind'])
out = ['# Decorations', '', 'All 568 blocks of 79 kinds. [Back to the readme](../README.md)', '', '![One of every kind](decorations.png)', '', 'Recipes are read row by row; – is an empty place. "Dye" and "wool" without a color are in the color you want, and "planks" and "slab" in the wood you want.', '']
for f, t in SETS.items():
    out += [f'## {t}', '', f'![{t}](set_{f[2:]}.jpg)', '', '| | Comes in | What it does | Recipe | Makes |', '|---|---|---|---|---|']
    for p in which[f]:
        rec = p['recipe']
        if rec[0] is None: rec = next(iter(p['recipes'].values())); extra = ' (the places of the two decide the face)'
        else: extra = ''
        rows = ' / '.join(', '.join('–' if c == ' ' else item(rec[1][c]) for c in row) for row in rec[0])
        does = DOES.get(p['kind'], '')
        if p['dye']: does += ('. ' if does else '') + 'Takes a dye'
        out.append(f"| {name(p)} | {many(p)} | {does} | {rows}{extra} | {p['count']} |")
    out.append('')
(pieces.ROOT/'docs/decorations.md').write_text('\n'.join(out), encoding='utf-8', newline='\n')
W, H, N = 150, 172, 11; ps = pieces.PIECES; im = Image.new('RGB', (W * N, H * -(-len(ps) // N)), (236, 230, 218)); d = ImageDraw.Draw(im); font = ImageFont.truetype('arial.ttf', 13)
for i, p in enumerate(ps):
    x, y = i % N * W, i // N * H; pic = pieces.picture(p, list(p['variants'])[i * 5 % len(p['variants'])], 132); im.paste(pic, (x + 9, y + 6), pic); t = name(p); d.text((x + W / 2, y + 150), t, (60, 50, 40), font, anchor='mm')
im.save(pieces.ROOT/'docs/decorations.png', optimize=True); print(len(ps), 'kinds')
