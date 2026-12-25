"""Verify this extracted backup without a network or third-party packages."""
from pathlib import Path
import hashlib
import sys
root = Path(__file__).resolve().parent
lines = (root / 'SHA256SUMS').read_text(encoding='utf-8').splitlines()
failed = 0
for line in lines:
    expected, name = line.split('  ', 1)
    path = (root / name).resolve()
    if root not in path.parents or not path.is_file():
        print('Missing or invalid path', name)
        failed += 1
        continue
    sha = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1048576), b''):
            sha.update(chunk)
    if sha.hexdigest() != expected:
        print('Changed', name)
        failed += 1
print(len(lines) - failed, 'verified,', failed, 'failed')
sys.exit(int(bool(failed)))
