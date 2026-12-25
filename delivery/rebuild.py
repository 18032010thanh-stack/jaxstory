from pathlib import Path
import json
import zipfile

items = json.loads(Path('delivery/files.json').read_text())
with zipfile.ZipFile('JAX-STUDIO-FULL-e0a0504.zip', 'w') as archive:
    for name, stamp, mode, compression in items:
        item = zipfile.ZipInfo(name, tuple(stamp))
        item.external_attr = mode
        archive.writestr(item, Path(name).read_bytes(), compress_type=compression, compresslevel=5)
