"""Тестовые сигналы для варианта 1."""
import numpy as np
from .metrics import rms

FS = 16000
PLAN = [(0,.30), (120,.40), (0,.25), (180,.50), (0,.30), (150,.35), (0,.30)]


def voice(noise: float = 0.0) -> np.ndarray:
    """Модель трёх слогов из раздела 3.10, девятнадцать гармоник."""
    rng = np.random.default_rng(10)
    parts = []
    for pitch, seconds in PLAN:
        t = np.arange(round(seconds * FS)) / FS
        samples = noise * rng.standard_normal(t.size)
        if pitch:
            samples += sum(np.sin(2*np.pi*pitch*k*t)/k for k in range(1,20))
            samples *= np.hanning(t.size)**0.3
        parts.append(samples)
    x = np.concatenate(parts)
    return x / abs(x).max()


def mixture(clean: np.ndarray, fs: int, freqs: np.ndarray, level: float) -> np.ndarray:
    """Задаёт RMS гула и белого шума в дБFS независимо от громкости речи."""
    t = np.arange(clean.size) / fs
    hum = sum(np.sin(2*np.pi*f*t)/k for k,f in enumerate(freqs, 1))
    white = np.random.default_rng(19).standard_normal(t.size)
    return clean + hum/rms(hum)*10**(level/20) + white/rms(white)*0.01
