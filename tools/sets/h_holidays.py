"""Holidays."""
from pieces import *
from sets.a_cozy import PART

own('pine')
tiers = [(-5,21,8,15),(-4,20,15,21),(-2,18,21,27),(0,16,27,32),(2,14,32,37),(4,12,37,42),(6,10,42,45)]
tree = [F((6,2,6),(10,8,10),'bark'),F((4,0,4),(12,3,12),'pot')] + [F((a,y0,a),(b,y1,b),'pine') for a, b, y0, y1 in tiers]
def on_tree(n, size, off):
    out = []
    for i, (a, b, y0, y1) in enumerate(tiers[:-1]):
        for j in range(n):
            t = a + 1.5 + (b - a - 3) * ((j + .5 + off * (i % 2)) / n) - size / 2; y = y0 + 1 + (i + j) % 3; k = f'o{(i + j) % 4}'
            if t + size > b: continue
            out += [F((t,y,a-size*.6),(t+size,y+size,a),k),F((t,y,b),(t+size,y+size,b+size*.6),k),F((a-size*.6,y,t),(a,y+size,t+size),k),F((b,y,t),(b+size*.6,y+size,t+size),k)]
    return out
ball = lambda o, m: [(a, b, m.get(t, t), k) for a, b, t, k in o]
star = [F((7.25,45,7.25),(8.75,49,8.75),'gold'),F((6,46,7.5),(10,47.5,8.5),'gold')]
P('christmas_tree', one('christmas_tree'), [({}, tree + star + on_tree(3, 2, .5)), ({'lit': YES}, ball(on_tree(5, .8, 0), {f'o{i}': 'lamp' for i in range(4)}))], {'bark': 'oak_log', 'pot': 'concrete_red', 'pine': 'pine', 'gold': 'gold_block', 'lamp': 'shade_lit', 'o0': 'concrete_red', 'o1': 'gold_block', 'o2': 'concrete_light_blue', 'o3': 'concrete_white', 'main': 'pine'}, ([' G ', 'RSR', ' D '], {'G': 'gold_ingot', 'R': 'redstone', 'S': 'spruce_sapling', 'D': 'red_dye'}), need='spruce_sapling', cells=((0,0,0),(0,1,0),(0,2,0)), toggle='lit', on=True, light=13, sound='grass', hits=[[0,0,0,16,16,16],[0,0,0,16,16,16],[3,0,3,13,16,13]], face=False, click=('minecraft:block.lever.click', 'random.click'))
P('wreath', one('wreath'), [({}, [F(a, b, 'pine') for a, b in (((4,2,14),(12,5,16)),((4,11,14),(12,14,16)),((2,4,14),(5,12,16)),((11,4,14),(14,12,16)))] + [F((x,y,13.5),(x+1,y+1,14),'berry') for x, y in ((3,6),(3.5,10),(7,12.5),(12,9.5),(12,5.5),(10.5,3),(5,3))] + [F((6,1.5,13.25),(10,3.5,14),'bow'),F((5.5,0,13.5),(7,2,14),'bow'),F((9,0,13.5),(10.5,2,14),'bow')])], {'pine': 'pine', 'berry': 'concrete_red', 'bow': 'wool_red', 'main': 'pine'}, (['LLL', 'LBL', 'LRL'], {'L': 'spruce_leaves', 'B': 'sweet_berries', 'R': 'red_dye'}), mount='wall', solid=False, sound='grass', hard=.2)
P('stocking', colors('stocking', wool='wool_*'), [({}, [F((5.5,5,14),(10.5,12,16),'wool'),F((3,2,14),(10.5,5.5,16),'wool'),F((5,12,13.75),(11,14.5,16),'trim'),F((3,2,13.9),(5,4.5,14),'trim'),F((9.5,14.5,15),(10.5,16,16),'trim')])], {'trim': 'wool_white', 'main': 'wool'}, (['S ', 'W ', 'WW'], {'S': 'white_wool', 'W': '{v}_wool'}), need='{v}_wool', mount='wall', solid=False, dye=True, sound='cloth', hard=.2)
van('pumpkin_side', 'pumpkin_side', 'c97a1c'); van('pumpkin_top', 'pumpkin_top', 'c0761e')
for n in ('happy', 'scary', 'cat'): own(f'pumpkin_{n}'); own(f'pumpkin_{n}_lit')
P('pumpkin', {f'{n}_pumpkin': (n, {'cut': f'pumpkin_{n}', 'glow': f'pumpkin_{n}_lit'}) for n in ('happy', 'scary', 'cat')}, [({}, [F((1,0,2),(15,12,15),'side',up='top',down='top'),F((2,0,1.5),(14,11.5,15.5),'side',up='top',down='top'),F((7,12,7.5),(9,15,9.5),'stem')])] + [({'lit': on}, [F((2,.5,1.4),(14,11.5,1.4),t,**PART(12, 11))]) for on, t in ((NO, 'cut'), (YES, 'glow'))], {'side': 'pumpkin_side', 'top': 'pumpkin_top', 'stem': 'oak_log', 'main': 'side'}, (None, None), need='pumpkin', toggle='lit', on=True, light=14, hits=[[1,0,1.4,15,12,15.5]], click=('minecraft:item.flintandsteel.use', 'fire.ignite'))
PIECES[-1]['recipes'] = {'happy_pumpkin': (['PT'], {'P': 'pumpkin', 'T': 'torch'}), 'scary_pumpkin': (['T', 'P'], {'P': 'pumpkin', 'T': 'torch'}), 'cat_pumpkin': (['P ', ' T'], {'P': 'pumpkin', 'T': 'torch'})}
cloth = [({}, [F((0,15,0),(16,16,16),'cloth'),F((0,15.9,6),(16,16.1,10),'gold')])]
for s, b in (('north', ((0,7,0),(16,15,.5))), ('south', ((0,7,15.5),(16,15,16))), ('west', ((0,7,0),(.5,15,16))), ('east', ((15.5,7,0),(16,15,16)))): cloth.append(({s: NO}, [F(*b, 'cloth')]))
cloth += [({a: NO, b: NO}, [F((x,0,z),(x+2,15,z+2),'wood')]) for a, z in (('north', 1.5), ('south', 12.5)) for b, x in (('west', 1.5), ('east', 12.5))]
P('banquet_table', colors('banquet_table', cloth='wool_*'), cloth, {'gold': 'gold_block', 'wood': 'wood_dark_oak', 'main': 'cloth'}, (['WWW', 'PPP', 'S S'], {'W': '{v}_wool', 'P': 'dark_oak_planks', 'S': 'stick'}), need='{v}_wool', count=2, joins='flat', face=False, dye=True, hits=[[0,0,0,16,16,16]])
P('present', colors('present', paper='concrete_*', bow=lambda c: 'concrete_white' if c in ('red', 'yellow', 'gold', 'orange') else 'gold_block' if c != 'white' else 'concrete_red'), [({}, [F((3,0,3),(13,8,13),'paper'),F((2.5,8,2.5),(13.5,10,13.5),'paper'),F((7,0,2.9),(9,8,13.1),'bow'),F((2.9,0,7),(13.1,8,9),'bow'),F((7,8,2.4),(9,10.1,13.6),'bow'),F((2.4,8,7),(13.6,10.1,9),'bow'),F((4.5,10,7),(7.5,12,9),'bow'),F((8.5,10,7),(11.5,12,9),'bow')])], {'main': 'paper'}, (['PSP', 'PDP', 'PPP'], {'P': 'paper', 'S': 'string', 'D': '{v}_dye'}), need='paper', count=2, face=False, dye=True, sound='cloth', hard=.2)
def candles(n, item, base, tall, need_, pat):
    P(n, one(n), [({}, base + [F((x-.6,y,7.4),(x+.6,y+3.5,8.6),'wax') for x, y in tall]), ({'lit': YES}, [F((x-.4,y+3.5,7.6),(x+.4,y+5.25,8.4),'flame') for x, y in tall])], {'gold': 'gold_block', 'wax': 'candle', 'flame': 'flame', 'main': 'gold'}, pat, need=need_, toggle='lit', on=True, light=13, solid=False, sound='metal', tool='pickaxe', burn=False, hard=.3, click=('minecraft:item.flintandsteel.use', 'fire.ignite'))
candles('candelabra', '', [F((5.5,0,5.5),(10.5,1,10.5),'gold'),F((7.25,1,7.25),(8.75,9,8.75),'gold'),F((3,6,7.5),(13,7,8.5),'gold'),F((2.25,6,7),(4,8,9),'gold'),F((12,6,7),(13.75,8,9),'gold'),F((7,9,7),(9,10,9),'gold')], ((3.1, 8), (8, 10), (12.9, 8)), 'candle', (['CCC', 'GGG', ' G '], {'C': 'candle', 'G': 'gold_ingot'}))
candles('menorah', '', [F((5,0,6),(11,1,10),'gold'),F((7.4,1,7.4),(8.6,10,8.6),'gold')] + [F((8-w,y,7.6),(8+w,y+.8,8.4),'gold') for w, y in ((7.2, 2.5), (5.6, 4), (4, 5.5), (2.4, 7))] + [F((8+s*w-.4,y,7.6),(8+s*w+.4,9,8.4),'gold') for w, y in ((6.8, 2.5), (5.2, 4), (3.6, 5.5), (2, 7)) for s in (-1, 1)], [(8 + s * w, 9) for w in (6.8, 5.2, 3.6, 2) for s in (-1, 1)] + [(8, 10)], 'candle', (['CCC', 'GCG', 'GGG'], {'C': 'candle', 'G': 'gold_nugget'}))
own('candy')
P('candy_cane', one('candy_cane'), [({}, [F((9,0,7),(11,20,9),'candy'),F((8,20,7),(11,22,9),'candy'),F((5,21,7),(9,23,9),'candy'),F((4,17,7),(6,22,9),'candy')])], {'main': 'candy', 'candy': 'candy'}, (['SS', 'RS', ' S'], {'S': 'sugar', 'R': 'red_dye'}), need='sugar', count=2, light=3, hits=[[4,0,7,11,16,9]], sound='glass', hard=.2)
