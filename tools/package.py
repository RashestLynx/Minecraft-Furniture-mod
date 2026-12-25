"""Puts both editions in download/. Build the Java mod first: cd java && ./gradlew build"""
import json, shutil, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; out = ROOT/'download'; out.mkdir(exist_ok=True)
v = '.'.join(map(str, json.loads((ROOT/'bedrock/behavior/manifest.json').read_text())['header']['version']))
for old in out.glob('living-furniture-*'): old.unlink()
for jar in (ROOT/'java/build/libs').glob('living-furniture-*.jar'):
    if 'sources' not in jar.name: shutil.copy(jar, out)
with zipfile.ZipFile(out/f'living-furniture-{v}-bedrock.mcaddon', 'w', zipfile.ZIP_DEFLATED) as z:
    for side in ('behavior', 'resource'):
        for p in sorted((ROOT/'bedrock'/side).rglob('*')):
            if p.is_file(): z.write(p, f'living_furniture_{side}/{p.relative_to(ROOT/"bedrock"/side)}')
print(*sorted(p.name for p in out.iterdir()), sep='\n')
