"""Looks for loose ends in the generated files: names that lead nowhere, shapes the games refuse, recipes that clash."""
import json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; ID = 'living_furniture'
A = ROOT/f'java/src/main/resources/assets/{ID}'; B = ROOT/'bedrock/behavior'; R = ROOT/'bedrock/resource'; bad = []
# Every file is read once, many at a time: there are thousands.
ALL = [Path(d)/f for top in ('java/src', 'bedrock') for d, _, fs in os.walk(ROOT/top) for f in fs if f.endswith('.json')]
with ThreadPoolExecutor(16) as pool: READ = dict(zip(ALL, pool.map(lambda p: json.loads(p.read_text(encoding='utf-8')), ALL)))
FILES = {Path(d)/f for d, _, fs in os.walk(ROOT/'java/src/main/resources/assets') for f in fs}
load = READ.__getitem__
def want(ok, *what):
    if not ok: bad.append(' '.join(map(str, what)))
# Java
models = {p.relative_to(A/'models').with_suffix('').as_posix(): load(p) for p in (A/'models').rglob('*.json')}
def textures(m):
    t = {}; els = m.get('elements')
    if m.get('parent', '').startswith(ID): pt, pe = textures(models[m['parent'].split(':')[1]]); t.update(pt); els = els or pe
    t.update(m.get('textures', {})); return t, els
for n, m in models.items():
    if '/template/' in n: continue
    t, els = textures(m)
    for e in els or []:
        want(all(-16 <= v <= 32 for v in e['from'] + e['to']), n, 'too big')
        for f in e['faces'].values(): want(f['texture'][1:] in t, n, 'lacks', f['texture']); want(all(0 <= u <= 16 for u in f.get('uv', [])), n, f.get('uv'))
    for x in t.values(): want(x.startswith('minecraft:') or (A/f'textures/{x.split(":")[1]}.png') in FILES, n, x)
homes = {f'{i}:' + q.relative_to(ROOT/f'java/src/main/resources/assets/{i}/models').with_suffix('').as_posix(): load(q) for i in ('flintfall', 'living_seasons') for q in (ROOT/f'java/src/main/resources/assets/{i}/models').rglob('*.json')}
for n, m in homes.items():
    for x in m.get('textures', {}).values(): want(x[0] == '#' or x.startswith('minecraft:') or ':' not in x or (ROOT/f'java/src/main/resources/assets/{x.split(":")[0]}/textures/{x.split(":")[1]}.png').exists(), n, x)
    want(m.get('parent', '').split(':')[0] not in ('flintfall', 'living_seasons') or m['parent'] in homes, n, m.get('parent'))
def refs(o):
    if isinstance(o, dict):
        if isinstance(o.get('model'), str): yield o['model']
        for v in o.values(): yield from refs(v)
    elif isinstance(o, list):
        for v in o: yield from refs(v)
for d in ('blockstates', 'items'):
    for p in (A/d).rglob('*.json'):
        for m in refs(load(p)): want(m.split(':')[1] in models, p.name, m)
    for i in ('flintfall', 'living_seasons'):
        for p in (ROOT/f'java/src/main/resources/assets/{i}/{d}').rglob('*.json'):
            for m in refs(load(p)): want(m in homes, p.name, m)
# Bedrock
geo = {g['description']['identifier']: g for p in (R/'models').rglob('*.json') for g in load(p)['minecraft:geometry']}
terrain = load(R/'textures/terrain_texture.json')['texture_data']; items = load(R/'textures/item_texture.json')['texture_data']; lang = (R/'texts/en_US.lang').read_text(encoding='utf-8')
def of_the_game():
    """The block textures Bedrock has itself, out of the packed files of the installed game. Empty where there is none."""
    names = set()
    for p in Path(os.environ.get('ProgramFiles', '/')).glob('WindowsApps/Microsoft.MinecraftUWP_*/data/resource_packs/vanilla*/__brarchive/textures.brarchive'): names |= {n.decode() for n in re.findall(rb'textures/blocks/[\w/-]+', p.read_bytes())}
    return names
game = of_the_game(); borrowed = {k: x if isinstance(x, str) else x['path'] for k, v in terrain.items() for x in (v['textures'] if isinstance(v['textures'], list) else [v['textures']])}
if not game: print('Bedrock is not installed: borrowed textures not checked')
for k, f in borrowed.items(): want(not game or f in game or any((R/(f + e)).exists() for e in ('.png', '.tga')), k, f, 'is not in the game')
for n, g in geo.items():
    cs = [c for b in g['bones'] for c in b.get('cubes', [])]
    for i in range(3 if cs and not n.endswith(('_door', '_lid')) else 0): lo, hi = min(c['origin'][i] for c in cs), max(c['origin'][i] + c['size'][i] for c in cs); want(hi - lo <= 30 and lo >= (-30 if i != 1 else -14) and hi <= 30, n, 'out of bounds', i, lo, hi)
perms = 0
for p in (B/'blocks').rglob('*.json'):
    b = load(p)['minecraft:block']; states = {**b['description'].get('states', {})}; count = 4 if 'traits' in b['description'] else 1
    for s in states.values(): count *= len(s); want(len(s) <= 16, p.name)
    perms += count; want(f"tile.{b['description']['identifier']}.name=" in lang, p.name, 'has no name')
    base = b['components']
    for c in [base] + [{**base, **x['components']} for x in b.get('permutations', [])]:
        g = c['minecraft:geometry']; g = g if isinstance(g, str) else g['identifier']; want(g in geo, p.name, g)
        for m in c['minecraft:material_instances'].values(): want(m['texture'] in terrain or m['texture'] == 'campfire_fire', p.name, m['texture'])
    for x in [base] + [{**base, **x['components']} for x in b.get('permutations', []) if 'minecraft:geometry' in x['components'] and 'minecraft:material_instances' in x['components']]:
        g = x['minecraft:geometry']; g = g if isinstance(g, str) else g['identifier']
        for bone in geo[g]['bones']:
            for c in bone.get('cubes', []):
                for f in c['uv'].values(): want(f.get('material_instance', '*') in x['minecraft:material_instances'], p.name, g, f.get('material_instance'))
for p in (B/'items').rglob('*.json'): want(load(p)['minecraft:item']['components']['minecraft:icon'] in items, p.name)
seen = {}
for p in (B/'recipes').rglob('*.json'):
    r = next(iter(v for k, v in load(p).items() if k != 'format_version')); k = json.dumps([r.get('pattern'), r.get('key'), r.get('ingredients')], sort_keys=True); want(k not in seen, p.name, 'clashes with', seen.get(k)); seen[k] = p.name
    # The games take a pattern the other way round as well.
    if r.get('pattern'): m = json.dumps([[l[::-1] for l in r['pattern']], r.get('key'), r.get('ingredients')], sort_keys=True); want(seen.get(m, p.name) == p.name, p.name, 'mirrors', seen.get(m))
want(perms < 65536, 'too many block states for a world', perms)
print('\n'.join(bad) or f'all good: {len(models) + len(homes)} models, {len(geo)} geometries, {len(seen)} recipes, {perms} block states'); sys.exit(bool(bad))
