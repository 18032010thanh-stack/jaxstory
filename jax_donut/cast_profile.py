"""Compact, offline JAX Shorts / InThisTown cast lookup for Vietnamese stories."""
import argparse
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
# Classic avatar Git blobs shared with town-story-engine at 709befbdfc002d8065014fffa1e86fe174f5b930.
CAST = {
    "jax": ("j", "a769ab2a2c97123f5e674430d1fabb175f17e640"),
    "ben": ("k", "3a305112ec7bb9aacff757f4aa2daccc1b85bfbc"),
    "rosa": ("m", "9bd5801d15f08ba4a4ec3b71736e382b77e20df0"),
    "dad": ("d", "1cf394f565ef32d28beb8120380fa18338c9ec96"),
    "mom": ("a", "f14a06a3ae659b8c3b6d597afe3c894e5af31fdf"),
    "remy": ("b", "79dabdde7802b87c3d65cb2842544eb615bcc86e"),
    "theo": ("n", "78b9bbd62b0c454b16d1ae0a76ee74ef45d7ab31"),
}
EXPRESSIONS = "smile happy laugh yum shut wink cry sad panic cool wow".split()


def verify(names):
    paths = {}
    for name in names:
        base = ROOT.parent / 'studio/library/characters' if name in ('ben','theo') else ROOT / 'A/avatars_classic'
        paths[base / name / 'avatar.json'] = CAST[name][1]
    if 'jax' in names:
        paths[ROOT / 'A/avatars_classic/jax/body.png'] = '89434f79c781170cfcedadbd645bd42653bb8750'
    actual = subprocess.check_output(['git','hash-object',*paths], text=True, cwd=ROOT).splitlines()
    for path, digest in zip(paths, actual, strict=True):
        if digest != paths[path]:
            raise ValueError(f'Unexpected classic asset: {path}')


def actor(name, pose, expression="smile", **motion):
    import art
    import stage
    if name in ('ben','theo'):
        import friends  # registers both guest rigs
    if stage.face is not art.face or stage.cast_profile is not None:
        raise RuntimeError("Expected classic rig with V1 faces")
    if expression not in EXPRESSIONS:
        raise ValueError(f'Unknown V1 expression: {expression}')
    return stage.actor(CAST[name][0], pose, expression, **motion)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('names', nargs='*', type=str.lower)
    names = parser.parse_args().names or list(CAST)
    for name in names:
        if name not in CAST:
            parser.error(f'Unknown cast member {name}. Available: {", ".join(CAST)}')
    verify(names)
    from shorts import FACES
    print('JAX Shorts / InThisTown | R6 HD | ' + ', '.join(f'{name}={CAST[name][0]}' for name in names))
    print('HD:', len(FACES), '| shorts/faces.txt | legacy V1 via cast_profile.actor')
    print('school-ai.png: board_wall, canteen, corridor, windows | 2 sentences/scene | 3D actors, props, floor')
