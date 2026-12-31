"""Bedrock's inventory pictures of the older furniture that is an item there: couches, parasols, the lamp, the fridge and the
freezer. Drawn from the Java models at the angle the game uses. Run after art.py: python3 tools/icons.py"""
import json, re
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from PIL import Image
import pieces as p
from art import ART

A = p.RES/'assets'; OUT = p.R/'textures/items'
load = lambda ref, d: json.loads((A/ref.split(':')[0]/d/(ref.split(':')[1] + '.json')).read_text(encoding='utf-8'))


def texture(ref):
    ns, name = ref.split(':'); name = name.removeprefix('block/')
    if ns != 'minecraft': return Image.open(A/ns/f'textures/block/{name}.png')
    for t in (name.removesuffix('_planks') and 'wood_' + name.removesuffix('_planks'), 'wool_' + name.removesuffix('_wool'), name):
        if t in p.TEX: return p.TEX[t][3]
    return ART['room_steel']


def icon(ref):
    tex, boxes, m = {}, None, ref
    while m and not m.startswith(('minecraft:block/block', 'block/')):
        j = load(m, 'models'); tex = {**j.get('textures', {}), **tex}; boxes = boxes or j.get('elements'); m = j.get('parent')
    bs = [(tuple(e['from']), tuple(e['to']), None, {**{f: x['texture'][1:] for f, x in e['faces'].items()}, 'uv': {f: (x['uv'][0], x['uv'][1], x['uv'][2] - x['uv'][0], x['uv'][3] - x['uv'][1]) for f, x in e['faces'].items() if 'uv' in x}}, {f: True for f in p.FACES if f not in e['faces']}) for e in boxes]
    lo, hi = [min(b[0][i] for b in bs) for i in range(3)], [max(b[1][i] for b in bs) for i in range(3)]; big = sum((hi[i] - lo[i]) ** 2 for i in range(3)) ** .5

    def find(k):
        while not re.search(':', tex[k]): k = tex[k].lstrip('#')
        return texture(tex[k])
    return p.draw(bs, {k: find(k) for b in bs for f, k in b[3].items() if f != 'uv'}, yaw=-45, pitch=30, size=(64, 64), sharp=True, scale=64 / big * .95, mid=tuple((lo[i] + hi[i]) / 2 for i in range(3)))


JOBS = [('living_furniture', n, 'lf_') for n in [f'{c}_{k}' for c in p.COLORS for k in ('couch', 'parasol')] + ['floor_lamp', 'fridge', 'freezer']] + [('living_seasons', n, 'ls_') for n in ('fridge', 'freezer')]


def job(j):
    ns, n, pre = j; m = json.loads((A/ns/f'items/{n}.json').read_text(encoding='utf-8'))['model']; icon(m['model']).save(OUT/f'{pre}{n}.png'); return n


if __name__ == '__main__':
    with ProcessPoolExecutor(6) as pool: print(len(list(pool.map(job, JOBS))), 'icons')
