"""Build the same offline album locally and in the release job."""
from pathlib import Path
import json
import hashlib
import zipfile

base = Path(__file__).resolve().parent
shots = json.loads((base / 'shots.json').read_text(encoding='utf-8'))
assert [row['file'] for row in shots] == [f'{i:02}.jpg' for i in range(1,53)]
assert len({row['sha256'] for row in shots}) == 52
for row in shots:
    assert hashlib.sha256((base / row['file']).read_bytes()).hexdigest() == row['sha256']
paths = [base / row['file'] for row in shots]
paths += [base / 'index.html', base / 'shots.json', base.parents[1] / 'CREDITS.md']
with zipfile.ZipFile('Ben-May-52.zip', 'w') as out:
    for path in paths:
        info = zipfile.ZipInfo('Ben-May-52/' + path.name, (2026, 12, 28, 0, 0, 0))
        info.external_attr = 0o100644 << 16
        out.writestr(info, path.read_bytes())
with zipfile.ZipFile('Ben-May-52.zip') as check:
    assert len(check.namelist()) == 55 and check.testzip() is None
