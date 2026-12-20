"""Проверка расчётов, интерфейса и файлов на диске."""
from pathlib import Path
import csv
from tempfile import TemporaryDirectory
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch
from io import StringIO
import numpy as np
import soundfile as sf
from main import main
from real_examples import speech_demo
from src import audioio, sound
from src.metrics import rms, snr


class AudioTests(unittest.TestCase):
    """Каждый тест работает в отдельной временной папке."""

    def setUp(self) -> None:
        """Подготавливает независимый каталог для результатов."""
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.out = Path(folder.name)

    def test_demo(self) -> None:
        """Проверяет WAV, SNR и все десять пиков независимо через БПФ."""
        sound.demo(self.out)
        clean,fs = sf.read(self.out/"clean.wav")
        x = sf.read(self.out/"hum_voice.wav")[0]
        y = sf.read(self.out/"hum_voice_notch.wav")[0]
        self.assertEqual(len(y),len(x))
        self.assertLess(abs(y).max(),1)
        self.assertAlmostEqual(snr(clean,x),-1.51,places=2)
        self.assertAlmostEqual(snr(clean,y),6.69,places=2)
        index = (np.arange(50,501,50)*len(x)/fs).round().astype(int)
        a,b = [abs(np.fft.rfft(v*np.hanning(len(v))))[index] for v in [x,y]]
        self.assertTrue(np.all(20*np.log10(a/b) >= 30))
        for name in ["spectrum","spectrogram","wave","fragment","response"]:
            self.assertGreater((self.out/f"hum_voice_{name}.png").stat().st_size,1000)

    def test_speech(self) -> None:
        """Проверяет результат обработки семи секунд открытой записи."""
        speech_demo(self.out)
        ref,fs = sf.read(sound.ROOT/"data"/"osr.wav")
        self.assertEqual((len(ref),fs),(56000,8000))
        scores = []
        for name in ("osr_hum", "osr_hum_notch", "osr_hum_highpass"):
            y,rate = sf.read(self.out/(name+".wav"))
            self.assertEqual((len(y),rate),(len(ref),fs))
            self.assertLess(abs(y).max(),1)
            scores.append(snr(ref,y))
        self.assertGreater(scores[1],max(scores[0],scores[2]))
        with (self.out/"osr_hum_notch_peaks.csv").open() as file:
            drops = [float(row["drop_db"]) for row in csv.DictReader(file)]
        self.assertEqual(len(drops),10)
        self.assertGreaterEqual(min(drops),30)

    def test_study(self) -> None:
        """Проверяет полноту и настройку опытов."""
        sound.sweep(self.out)
        with (self.out/"experiments.csv").open() as file:
            rows = list(csv.DictReader(file))
        self.assertEqual(len(rows),39)
        self.assertEqual(len({(r["q"],r["tuning_hz"],r["level_dbfs"]) for r in rows}),39)
        self.assertTrue(all(float(r["min_drop_db"])>=30 for r in rows if r["tuning_hz"]=="50"))

    def test_external(self) -> None:
        """Обрабатывает внешний стереофайл из папки с кириллицей без добавления гула."""
        folder = self.out/"голос"
        folder.mkdir()
        t = np.arange(8000)/8000
        x = .4*np.sin(2*np.pi*723*t)
        source = folder/"тест.wav"
        sf.write(source,np.column_stack([x,x/2]),8000,subtype="PCM_24")
        original = source.read_bytes()
        dest = self.out/"result"
        self.assertEqual(main(["--input",str(folder),"--output",str(dest),"--method","notch"]),0)
        data,rate = sf.read(dest/source.name/"тест_notch.wav")
        self.assertEqual(rate,8000)
        self.assertEqual(data.shape,x.shape)
        self.assertLess(rms(data-.75*x),.01)
        self.assertEqual(source.read_bytes(),original)
        self.assertIn("Нет чистого эталона",(dest/source.name/"тест_info.txt").read_text(encoding="utf-8"))

    @patch("sys.stderr", new_callable=StringIO)
    def test_invalid(self, _errors: StringIO) -> None:
        """Проверяет пустой каталог, повреждённый файл, неверные частоты и Q."""
        base = ["--output",str(self.out/"out"),"--input"]
        self.assertNotEqual(main(base+[str(self.out)]),0)
        bad = self.out/"нет.wav"
        self.assertNotEqual(main(base+[str(bad)]),0)
        bad.write_bytes(b"bad")
        self.assertNotEqual(main(base+[str(bad)]),0)
        sf.write(bad,np.ones(8000)*.05,8000,subtype="PCM_U8")
        self.assertEqual(audioio.read(bad)[1],8000)
        for option in (["--q","0"],["--cutoff","4000"],["--harmonics","0"]):
            self.assertNotEqual(main(base+[str(bad)]+option),0)


if __name__=="__main__":
    with redirect_stdout(StringIO()):
        unittest.main(verbosity=2)
