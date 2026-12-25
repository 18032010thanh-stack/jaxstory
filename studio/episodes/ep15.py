"""JAX STUDIO · The Visible Assistant"""
from episodes import ep15_clock as clock
from library.jax20.AI2.S08 import scene
from episodes.series_stage import Player
from engine import camera

player = Player(clock,scene)
def frame(f):
    return player.frame(f,camera)
def phone_tap(f):
    return player.measure(f)
