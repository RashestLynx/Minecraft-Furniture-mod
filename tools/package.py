"""Puts both editions in download/. Build the Java mod first: cd java && ./gradlew build"""
import shutil, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; out = ROOT/'download'; out.mkdir(exist_ok=True)
version = next(l.split('=')[1].strip() for l in (ROOT/'java/gradle.properties').read_text().splitlines() if l.startswith('mod_version='))
jar, = [p for p in (ROOT/'java/build/libs').glob(f'*-{version}+*.jar') if 'sources' not in p.name]
name = jar.name.split(f'-{version}')[0]
shutil.copy(jar, out/f'{name}-java.jar')
with zipfile.ZipFile(out/f'{name}-bedrock.mcaddon', 'w', zipfile.ZIP_DEFLATED) as z:
    for side in ('behavior', 'resource'):
        for p in sorted((ROOT/'bedrock'/side).rglob('*')):
            if p.is_file(): z.write(p, f"{name.replace('-', '_')}_{side}/{p.relative_to(ROOT/'bedrock'/side).as_posix()}")
print(*sorted(p.name for p in out.iterdir()), sep='\n')
