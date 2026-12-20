"""Проектирование фильтров в виде каскада звеньев второго порядка."""
import numpy as np
from scipy import signal


def filters(fs: int, freqs: np.ndarray, q: float, cutoff: float = 150) -> dict:
    """Возвращает набор режекторов и ФВЧ Баттерворта четвёртого порядка."""
    if not 0 < freqs[0] <= freqs[-1] < fs/2 or not 0 < cutoff < fs/2:
        raise ValueError("Частоты должны быть положительными и ниже частоты Найквиста")
    if not 1 <= q <= 500:
        raise ValueError("Добротность Q должна быть от 1 до 500")
    cascade = [np.concatenate(signal.iirnotch(f, q, fs)) for f in freqs]
    return {"notch": np.array(cascade),
            "highpass": signal.butter(4, cutoff, "highpass", fs=fs, output="sos")}


def apply(x: np.ndarray, sos: np.ndarray) -> np.ndarray:
    """Два прохода без фазового сдвига, вариант filtfilt для SOS."""
    return signal.sosfiltfilt(sos, x)
