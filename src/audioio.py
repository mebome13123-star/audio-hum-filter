"""Чтение, проверка и сохранение звука."""
from pathlib import Path
import numpy as np
import soundfile as sf
from .metrics import db, rms


def read(path: Path, allow_long: bool = False) -> tuple:
    """Проверяет заголовок перед загрузкой, возвращает моно и паспорт."""
    info = sf.info(path)
    if info.duration > 600 and not allow_long:
        size = info.frames * info.channels * 8 / 2**20
        raise ValueError(f"Дольше 10 мин. Только массив входа займёт {size:.0f} МиБ. "
                         "Выберите фрагмент или явно задайте --allow-long")
    if info.duration < 0.2 or info.frames < 100:
        raise ValueError("Нужен сигнал от 0,2 с и не меньше 100 отсчётов")
    data, fs = sf.read(path, always_2d=True)
    if not np.isfinite(data).all():
        raise ValueError("В записи есть NaN или бесконечность")
    bits = {"PCM_U8":8, "PCM_S8":8, "PCM_16":16, "PCM_24":24,
            "PCM_32":32, "FLOAT":32, "DOUBLE":64}.get(info.subtype)
    maximum = 1 - 2**(1-bits) if bits and info.subtype.startswith("PCM") else 1
    clips = np.count_nonzero((data >= maximum) | (data <= -1))
    gain = max(1.0, float(abs(data).max()))
    x = data.mean(axis=1)/gain
    if rms(x) < 1e-9:
        raise ValueError("После сведения в моно осталась тишина")
    peak = abs(x).max()
    details = [
        f"Файл {path.name}, {fs} Гц, {info.channels} кан., {info.duration:.3f} с",
        f"Формат {info.subtype}, разрядность {bits or 'не задана кодеком'}",
        f"Отсчётов на полной шкале во всех каналах: {clips}",
        f"Моно: пик {db(peak):.2f} дБFS, RMS {db(rms(x)):.2f} дБFS",
        f"Пик-фактор {peak/rms(x):.2f} ({db(peak/rms(x)):.2f} дБ)",
    ]
    if gain > 1:
        details.append(f"Внимание! Вход нормирован делением на {gain:.5f}")
    return x, fs, details


def write(path: Path, x: np.ndarray, fs: int) -> np.ndarray:
    """Записывает результат в PCM 24 бита и возвращает сохранённые отсчёты."""
    if not np.isfinite(x).all():
        raise ValueError("Результат не является конечным сигналом")
    if abs(x).max() >= 1:
        print(f"Внимание! Нормализация {path.name} до пика 0.99")
        x = x * (0.99 / abs(x).max())
    sf.write(path, x, fs, subtype="PCM_24")
    return sf.read(path)[0]
