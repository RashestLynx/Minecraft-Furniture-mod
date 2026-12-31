"""Draws docs/furniture.png, with our own drawings in place of the game's textures."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from shapes import *
from art import ART, planks, surface
from pieces import COLORS, WOODS

OWN = {**OWN, **{k: v for k, v in ART.items() if k in OWN}}
def van(n):
    """Something like the game's texture of that name."""
    if n.startswith('wool_colored_'): c = n[13:]; return surface(c, COLORS['light_gray' if c == 'silver' else c], 'cloth')
    w = n.replace('planks_big_oak', 'dark_oak').replace('stripped_', '').replace('_log_side', '').replace('_log', '').replace('planks_', '').replace('_planks', '')
    if w in WOODS: return planks(n, WOODS[w])
    return surface(n, {'gold_block': 'f6d03d', 'iron_block': 'dcdcdc', 'copper_block': 'c06b4f'}[n], 'metal')
wood = lambda n, d='stripped_oak_log': {**OWN, 'wood': van(n), 'drawer': van(d), 'metal': OWN['fridge_handle']}
wool = lambda c: {'wool': van('wool_colored_' + c), 'foot': van('planks_big_oak')}
C = COUCH
alone = C['base'] + C['arm_left'] + C['arm_right']
# An L: the corner has a back on its left, one couch runs on to its right, one comes forward from it, facing east.
corner = C['base'] + C['back_left'] + moved(C['base'] + C['arm_right'], dx=16) + moved(C['base'] + C['arm_left'], turn=1, dz=-16)
long = C['base'] + C['arm_left'] + moved(C['base'], dx=16) + moved(C['base'] + C['arm_right'], dx=32)
big_table = moved(TABLE['top'], 0) + moved(TABLE['top'], 16) + moved(TABLE['leg'], 0) + moved(TABLE['leg'], 0, turn=3) + moved(TABLE['leg'], 16, turn=1) + moved(TABLE['leg'], 16, turn=2)
coffee = COFFEE_TABLE['top'] + [b for t in range(4) for b in moved(COFFEE_TABLE['leg'], turn=t)]
table = TABLE['top'] + [b for t in range(4) for b in moved(TABLE['leg'], turn=t)]
metal = lambda m: {**OWN, 'metal': van(m)}
shots = [('Couch', alone, wool('red'), 14, (8, 8, 8)), ('Three together', long, wool('blue'), 7, (24, 8, 8)), ('Corner couch', corner, wool('green'), 8.5, (16, 8, 0)), ('Chair', CHAIR, wood('planks_oak'), 14, (8, 10, 8)),
         ('Table', table, wood('planks_spruce'), 14, (8, 8, 8)), ('Two tables', big_table, wood('cherry_planks'), 9, (16, 8, 8)), ('Coffee table', coffee, wood('planks_birch'), 14, (8, 5, 8)), ('Nightstand', NIGHTSTAND_OPEN, wood('planks_spruce', 'stripped_spruce_log'), 13, (8, 8, 6)),
         ('Lamp', LAMP, {**OWN, 'shade': OWN['shade_lit'], 'metal': OWN['fridge_handle']}, 14, (8, 8, 8)), ('Gold chandelier', CHANDELIER + FLAMES, metal('gold_block'), 14, (8, 9, 8)), ('Iron chandelier', CHANDELIER + FLAMES, metal('iron_block'), 14, (8, 9, 8)), ('Copper chandelier', CHANDELIER + FLAMES, metal('copper_block'), 14, (8, 9, 8)),
         ('Fridge', fridge_shut, OWN, 8, (8, 16, 8)), ('Fridge, open', fridge_open, OWN, 8, (6, 16, 3)), ('Freezer', freezer_shut, OWN, 13, (8, 8, 8)), ('Two freezers', big_open, OWN, 8, (16, 12, 8))]
W, H = 340, 340
out = Image.new('RGB', (W*4, H*4), (58, 66, 74)); d = ImageDraw.Draw(out); ft = ImageFont.load_default(22)
for n, (name, bs, T, scale, mid) in enumerate(shots):
    x, y = n % 4 * W, n // 4 * H; im = draw(whole(bs), T, size=(W, H - 40), scale=scale * .84, mid=mid, sharp=True)
    out.paste(im, (x, y + 40), im); d.text((x + W/2, y + 24), name, font=ft, fill=(240, 240, 240), anchor='mm')
out.save(Path(__file__).resolve().parent.parent/'docs/furniture.png')
