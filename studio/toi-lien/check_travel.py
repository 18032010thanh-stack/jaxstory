"""Regression checks for the wide shots of Tới liền! V2."""
import json
from pathlib import Path

# The camera is fixed in these shots. Require both motion across the set
# and a visible change in the horizontal position of the projected torso.
def check(tracks):
    for shot, roles in {
        'bread': ['dad'], 'gate': ['jax'], 'close': ['jax'],
        **{s: ['jax', 'mom'] for s in ('shop', 'stall', 'along', 'home', 'reverse', 'steps', 'cont')}
    }.items():
        for role in roles:
            key = f'{shot}-{role}'
            row = tracks[key]
            if row['distance'] < 2 or row['contact_pairs'] < 2:
                raise ValueError(f'Missing walk or support phase in {key}: {row}')
            if shot in ('shop', 'stall', 'steps', 'close') and row['screen_percent'] < 20:
                raise ValueError(f'Insufficient movement across frame in {key}: {row}')

if __name__ == '__main__':
    check(json.loads(Path(__file__).with_name('qa-v2').joinpath('motion.json').read_text()))
