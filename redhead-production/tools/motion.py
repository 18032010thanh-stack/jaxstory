"""Index the project R6 catalog and find a few matching motions without loading Blender."""
from pathlib import Path
from decimal import Decimal
import argparse
import json
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
ROW = re.compile(r'^\| \[([\w-]+\.blend)\]\(\./\1\) \| ([^|]+) \| ([^|]+) \| ([\d.]+) \| (.+) \|$')


def index(markdown):
    return [
        dict(file=file, name=name.strip(), use=use.strip(), duration=str(Decimal(duration)), source=source.strip())
        for line in markdown.splitlines()
        if (match := ROW.fullmatch(line.strip()))
        for file, name, use, duration, source in [match.groups()]
    ]


def normalize(text):
    return ''.join(c for c in unicodedata.normalize('NFD', text.casefold().replace('đ', 'd'))
                   if unicodedata.category(c) != 'Mn')


def find(actions, query):
    query = normalize(query)
    words = set(re.findall(r'\w+', query))
    results = []
    for row in actions:
        label = normalize(row['file'] + ' ' + row['name'])
        use = normalize(row['use'])
        score = (8 * (query in label) + 4 * (query in use)
                 + 2 * len(words & set(re.findall(r'\w+', label)))
                 + len(words & set(re.findall(r'\w+', use))))
        if score:
            results.append((-score, row['file'], row))
    return [row for _, _, row in sorted(results)]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('query', nargs='*')
    ap.add_argument('--index', type=Path, help='read README from an already pinned checkout')
    args = ap.parse_args()
    if args.index:
        catalog = index(args.index.read_text())
        assert len(catalog) == 106 and len({a['file'] for a in catalog}) == 106
        print(json.dumps(catalog, ensure_ascii=False, indent=2))
        return
    catalog = json.loads((ROOT/'motion-catalog.json').read_text())
    for row in find(catalog, ' '.join(args.query))[:5] if args.query else []:
        print(f"{row['file']} | {row['name']} | {row['use']} | {row['duration']} s")


if __name__ == '__main__':
    main()
