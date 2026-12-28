"""JAX Studio • In This Town / Kreelux. Importing metadata needs no GL context."""
from pathlib import Path

FACES = tuple(Path(__file__).with_name('faces.txt').read_text(encoding='utf-8').splitlines())
FPS = 30
