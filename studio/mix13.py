"""Original action edit for The Missing Face."""
from pathlib import Path
from episodes import ep13_clock as clock
from mix_pass import mix

edits=[
    (0, 'shoulder', -13, 0.2, 9, 0, 1),
    (4, 'gasp', -16, -0.1, 17, 0, 1),
    (22, 'floor', -25, -0.25, 20, 0, 1),
    (48, 'laugh_short', -16, 0.28, 21, 0, 1),
    (81, 'chuckle', -18, 0.23, 17, 0, 1),
    (132, 'sigh', -17, -0.23, 21, 0, 1),
    (161, 'camera', -14, 0.0, 16, 0, 1),
    (214, 'oh', -17, -0.14, 14, 0, 1),
    (243, 'cloth', -28, 0.1, 20, 0, 1),
    (278, 'giggle', -19, 0.19, 17, 0, 1),
    (327, 'timer', -16, 0.0, 9, 0, 1),
    (349, 'feet', -21, -0.31, 23, 0, 1),
    (372, 'feet', -23, -0.14, 22, 0, 1.1),
    (395, 'timer', -17, 0.12, 11, 0, 1.14),
    (424, 'cloth', -25, 0.1, 18, 0, 1),
    (450, 'camera', -14, 0.0, 19, 0, 0.92),
    (467, 'laugh_light', -17, 0.0, 23, 0, 1),
    (535, 'laugh_joy', -18, 0.15, 36, 0, 1),
    (605, 'share', -16, 0.0, 11, 0, 1),
    (689, 'floor', -26, -0.25, 22, 0, 1),
    (737, 'cloth', -25, 0.13, 24, 0, 0.87),
    (756, 'relieved', -18, 0.22, 23, 0, 1),
    (813, 'share', -15, 0.0, 10, 0, 1.18),
    (846, 'timer', -21, 0.0, 9, 0, 0.9),
    (918, 'glow', -17, 0.0, 28, 0, 1),
    (961, 'card', -16, 0.22, 17, 0, 1),
    (1009, 'feet', -23, -0.23, 28, 0, 0.77),
    (1063, 'camera', -15, 0.05, 18, 0, 1.1),
    (1069, 'laugh_group', -17, 0.0, 36, 0, 1),
]
if __name__=='__main__':
    for name in ('Jax-Audio-Royalty-Funk.zip','Royalty-3-Mixes.zip'):
        if not (Path('.inputs')/name).is_file():
            raise FileNotFoundError('Restore the authorized project audio library: '+name)
    mix('ep13',clock,edits,[(0, 0.31), (52, 0.43), (126, 0.28), (190, 0.36), (280, 0.44), (326, 0.29), (407, 0.47), (450, 0.26), (508, 0.48), (625, 0.36), (741, 0.31), (849, 0.4), (889, 0.21), (918, 0.48), (960, 0.33), (1070, 0.46), (1109, 0.0)])
