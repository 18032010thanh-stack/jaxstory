"""Regression fixtures from EP06 V2 camera paths, checked against Actions thumbnails."""
import unittest
from sightlines import check, eye, intersects


def tracking(take):
    # f425..471. 5fe4ffd uses ep06.paintwork, 1e9bc1d and 6b25bb2 use setup_camera.
    for frame in range(425, 472):
        x = (frame-425)/47
        u = x*x*(3-2*x)
        if take == 1:
            at = (-1.51, 3.21+u, 6.6+2*u)
            camera = dict(at=at, width=6.2-1.46*u, yaw=44, elev=8, lens=.89)
        else:
            at = (1.61, 3.21+u, -5.84-3.16*u)
            camera = dict(at=at, width=6.3-1.25*u, yaw=83 if take == 2 else 69,
                          elev=10, lens=.91 if take == 2 else 1.03)
        yield frame, camera, {"centre": at}


class Sightlines(unittest.TestCase):
    def test_three_passes(self):
        # Conservative bounds for the tilted canopy, storefront and tree_blocks GLB.
        for take, expected in [(1, "awning"), (2, "tree"), (3, None)]:
            wall = 13 if take == 1 else 16
            boxes = {"awning": ((-3.31, 3.50, wall-2.45), (3.31, 4.50, wall-.89)),
                     "front": ((-3.42, 0, wall-1), (3.42, 6, wall+1))}
            if take < 3:
                boxes["tree"] = ((7.845, -.213, -6.775), (10.395, 4.824, -4.225))
            hits = list(check(tracking(take), boxes))
            if expected:
                self.assertIn((425, "centre", expected), hits)
            else:
                self.assertEqual(hits, [])
                # Isolate the camera change, even if the old tree had been retained.
                boxes["tree"] = ((7.845, -.213, -6.775), (10.395, 4.824, -4.225))
                self.assertEqual(list(check(tracking(take), boxes)), [])

    def test_segment(self):
        box = ((-1, -1, 2), (1, 1, 3))
        self.assertEqual(eye((0,0,0), 2), (0,0,4))
        self.assertTrue(intersects((0,0,4), (0,0,0), box))
        self.assertFalse(intersects((2,0,4), (2,0,0), box))
        self.assertFalse(intersects((0,0,4), (0,0,3.5), box))
        self.assertFalse(intersects((0,0,1), (0,0,0), box))

    def test_missing_path(self):
        with self.assertRaises(ValueError):
            list(check([], {"box": ((0,0,0), (1,1,1))}))


if __name__ == "__main__":
    unittest.main()
