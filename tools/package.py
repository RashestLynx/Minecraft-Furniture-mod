"""Puts both editions in download/. Build the Java mod first: cd java && ./gradlew build"""
import json, shutil, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; out = ROOT/'download'; out.mkdir(exist_ok=True)
v = '.'.join(map(str, json.loads((ROOT/'bedrock/behavior/manifest.json').read_text())['header']['version']))
for old in out.glob('living-furniture-*'): old.unlink()
for jar in (ROOT/'java/build/libs').glob(f'living-furniture-{v}+*.jar'):
    if 'sources' not in jar.name: shutil.copy(jar, out)


def for_living_seasons(path, data):
    """Bedrock packs cannot see each other. The one to use with Living Seasons leaves crafting and the creative menu to its fridge and freezer; ours still work where they stand."""
    if path in ('recipes/fridge.json', 'recipes/freezer.json'): return None
    if path in ('items/fridge.json', 'items/freezer.json'):
        j = json.loads(data); j['minecraft:item']['description']['menu_category'] = {'category': 'none'}; return json.dumps(j, indent=2)
    if path == 'manifest.json':
        j = json.loads(data); j['header']['description'] += ' For use with Living Seasons.'; return json.dumps(j, indent=2)
    return data


for name, change in (('bedrock', lambda path, data: data), ('bedrock-with-living-seasons', for_living_seasons)):
    with zipfile.ZipFile(out/f'living-furniture-{v}-{name}.mcaddon', 'w', zipfile.ZIP_DEFLATED) as z:
        for side in ('behavior', 'resource'):
            for p in sorted((ROOT/'bedrock'/side).rglob('*')):
                if not p.is_file(): continue
                path = p.relative_to(ROOT/'bedrock'/side).as_posix(); data = p.read_bytes()
                if side == 'behavior': data = change(path, data)
                if data is not None: z.writestr(f'living_furniture_{side}/{path}', data)
print(*sorted(p.name for p in out.iterdir()), sep='\n')
