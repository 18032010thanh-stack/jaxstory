"""JAX STUDIO · Home Again"""
from episodes import ep12_clock as clock
from library.jax20.AI1.S05 import scene
from episodes.series_stage import Player
from engine import camera

player = Player(clock,scene)
def frame(f):
    return player.frame(f,camera)
def phone_tap(f):
    return player.measure(f)
