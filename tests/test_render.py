import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts.encode import frames, check_mix, meter_check


class Guards(unittest.TestCase):
    def test_sequence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("0001", "0003"):
                (root / (name + ".png")).touch()
            with self.assertRaises(ValueError):
                frames(root, 3)
            (root / "0002.png").touch()
            frames(root, 3)
            with self.assertRaises(ValueError):
                frames(root, 2)

    @patch("scripts.encode.wave.open")
    def test_audio_contract(self, op):
        source = op.return_value.__enter__.return_value
        source.getframerate.return_value = 48000
        source.getnchannels.return_value = 2
        source.getnframes.return_value = 3200
        source.getsampwidth.return_value = 2
        source.readframes.return_value = bytes(12800)
        check_mix("mock", 2)
        with self.assertRaises(ValueError):
            check_mix("mock", 3)
        source.readframes.return_value = b""
        with self.assertRaises(ValueError):
            check_mix("mock", 2)

    @patch("scripts.encode.subprocess.check_output")
    def test_frozen_calibration(self, pipe):
        pipe.return_value = bytes(270 * 12 * 3 * 30)
        with self.assertRaisesRegex(ValueError, "motion"):
            meter_check("mock")
