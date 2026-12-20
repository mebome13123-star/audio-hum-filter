"""Повторяем опыты во временной папке и проверяем фактические результаты."""
import csv
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
import soundfile as sf

from src import sound


class AudioTests(unittest.TestCase):
    def test_audio(self):
        with TemporaryDirectory() as folder:
            out = Path(folder)
            sound.run(out=out)
            with (out / "metrics.csv").open() as file:
                rows = list(csv.DictReader(file))
            self.assertEqual(len(rows), 12)
            row = next(r for r in rows if r["method"] == "Q30" and float(r["level_db"]) == 0)
            for hz in range(50, 501, 50):
                self.assertGreaterEqual(float(row[f"drop_{hz}_hz"]), 30)
            clean, fs = sf.read(out / "clean.wav")
            for name in ("before", "after", "highpass"):
                audio, rate = sf.read(out / f"{name}.wav")
                self.assertEqual((rate, len(audio)), (fs, len(clean)))
                self.assertLess(np.max(np.abs(audio)), 1.0)
                if name != "highpass":
                    measured = 10 * np.log10(np.sum(clean**2) / np.sum((clean - audio)**2))
                    self.assertAlmostEqual(measured, float(row["snr_" + name]), delta=0.02)


if __name__ == "__main__":
    with redirect_stdout(StringIO()):
        unittest.main(verbosity=2)
