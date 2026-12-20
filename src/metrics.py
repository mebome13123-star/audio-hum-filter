"""Уровни, спектр амплитуд и метрики качества."""
import numpy as np


def db(x: np.ndarray | float) -> np.ndarray:
    """Переводит модуль в дБ с нижней границей -180 дБ."""
    return 20 * np.log10(np.maximum(np.abs(x), 1e-9))


def rms(x: np.ndarray) -> float:
    """Вычисляет среднеквадратичное значение."""
    return float(np.sqrt(np.mean(x ** 2)))


def snr(ref: np.ndarray, y: np.ndarray) -> float:
    """Сравнивает синхронные записи на всей длине, включая края."""
    return float(db(rms(ref)) - db(rms(y - ref)))


def spectrum(x: np.ndarray, fs: int) -> tuple:
    """Односторонний спектр с компенсацией усиления окна Ханна."""
    window = np.hanning(x.size)
    amp = np.abs(np.fft.rfft(x * window)) / window.sum()
    amp[1:(x.size + 1) // 2] *= 2
    return np.fft.rfftfreq(x.size, 1/fs), db(amp)


def levels(x: np.ndarray, fs: int, frequencies: np.ndarray) -> np.ndarray:
    """Берёт высоту максимума около каждой гармоники в пределах одного бина."""
    freq, value = spectrum(x, fs)
    step = freq[1]
    return np.array([max(value[abs(freq-f) <= step*1.01]) for f in frequencies])
