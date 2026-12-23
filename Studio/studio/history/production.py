"""Optional local milestone recorder for time outside Actions. Keep private notes out of the ledger."""
import argparse, datetime, json, re
from pathlib import Path
parser=argparse.ArgumentParser()
parser.add_argument('edition')
parser.add_argument('stage',choices='request code_ready submitted completed published delivered'.split())
parser.add_argument('--run',type=int)
parser.add_argument('--at',help='Actual ISO timestamp including timezone. Defaults to now.')
args=parser.parse_args()
if not re.fullmatch('[a-z0-9_-]+',args.edition):parser.error('Use an English edition slug')
ts=datetime.datetime.fromisoformat(args.at.replace('Z','+00:00')) if args.at else datetime.datetime.now(datetime.timezone.utc)
if ts.tzinfo is None:parser.error('A time zone is required')
path=Path(__file__).parent/'production.jsonl'
last=None
if path.exists():
    for line in path.read_text().splitlines():
        row=json.loads(line)
        if row['edition']==args.edition:last=datetime.datetime.fromisoformat(row['at'])
if last and ts<last:parser.error('Out of order timestamp')
row=dict(edition=args.edition,stage=args.stage,at=ts.astimezone(datetime.timezone.utc).isoformat(timespec='seconds'),run=args.run)
if last:row['since_previous_s']=int((ts-last).total_seconds())
with path.open('a') as f:f.write(json.dumps(row)+'\n')
print(row)
