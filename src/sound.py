"""Эксперимент с сетевым гулом и чистым эталоном."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import soundfile as sf
from scipy import signal

ROOT = Path(__file__).resolve().parents[1]
FREQS = np.arange(50, 501, 50)


def reference(path):
    if path:
        audio, fs = sf.read(path, always_2d=True)
        return audio.mean(axis=1), fs
    # Последовательность гласных звуков с меняющимся основным тоном.
    fs = 16000
    t = np.arange(5 * fs) / fs
    pitch = 128 + 16 * np.sin(2 * np.pi * 0.6 * t)
    phase = 2 * np.pi * np.cumsum(pitch) / fs
    voice = sum(np.sin(k * phase) / k for k in range(1, 21))
    envelope = np.sin(np.pi * (t % 1)) ** 2
    return voice * envelope, fs


def rms(x):
    return np.sqrt(np.mean(x ** 2))


def snr(clean, estimate):
    return 20 * np.log10(rms(clean) / max(rms(estimate - clean), 1e-14))


def suppression(hum, residual, fs):
    # Отбрасываем переходные процессы и берём целое число секунд.
    start = fs // 5
    seconds = (len(hum) - 2 * start) // fs
    def peaks(x):
        spectrum = np.fft.rfft(x[start:start + seconds * fs])
        return np.abs(spectrum[FREQS * seconds])
    return 20 * np.log10(peaks(hum) / np.maximum(peaks(residual), 1e-14))


def plot_spectrum(before, after, fs, path):
    fig, ax = plt.subplots(figsize=(9, 3.2), layout="constrained")
    for x, label, color in [(before, "С гулом", "#c95520"), (after, "После фильтра", "#006b72")]:
        freq, power = signal.welch(x, fs, nperseg=fs)
        ax.plot(freq, 10 * np.log10(power + 1e-16), label=label, color=color, lw=1.3)
    ax.set(xlim=(0, 550), xlabel="Частота, Гц", ylabel="Плотность мощности, дБ/Гц")
    ax.set_xticks(np.arange(0, 551, 50))
    ax.grid(alpha=0.2)
    ax.legend(ncol=2, loc="lower left")
    fig.savefig(path, dpi=135)
    plt.close(fig)


def run(wav=None, q=30, level=0, out=ROOT / "out" / "sound"):
    clean, fs = reference(wav)
    if fs < 2000 or len(clean) < 2 * fs or not np.isfinite(clean).all() or rms(clean) < 1e-10:
        raise ValueError("Нужна запись со звуком длиной от 2 с и частотой от 2000 Гц")
    if not 1 <= q <= 500 or not -60 <= level <= 20:
        raise ValueError("Выбери Q от 1 до 500 и уровень от -60 до 20 дБ")
    out.mkdir(parents=True, exist_ok=True)
    t = np.arange(len(clean)) / fs
    hum = sum(np.sin(2 * np.pi * f * t) * 50 / f for f in FREQS)
    hum *= rms(clean) / rms(hum)  # при 0 дБ гул и эталон равны по RMS
    filters = {"HP150": signal.butter(4, 150, "highpass", fs=fs, output="sos")}
    for quality in sorted({10, 30, 60, q}):
        filters[f"Q{quality:g}"] = np.array([
            np.concatenate(signal.iirnotch(f, quality, fs)) for f in FREQS
        ])

    tracks = {"clean": clean, "before": clean + hum * 10 ** (level / 20)}
    with (out / "metrics.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["method", "level_db", "snr_before", "snr_after", "min_drop_db",
                         *[f"drop_{f}_hz" for f in FREQS]])
        for name, sos in filters.items():
            # Гул известен, поэтому можно измерить его отдельно от голоса.
            drops = suppression(hum, signal.sosfiltfilt(sos, hum), fs)
            for db in sorted({-20, -10, 0, level}):
                noisy = clean + hum * 10 ** (db / 20)
                result = signal.sosfiltfilt(sos, noisy)
                values = [snr(clean, noisy), snr(clean, result), min(drops), *drops]
                writer.writerow([name, db, *[round(v, 3) for v in values]])
                if db == level:
                    print(f"{name}: SNR {values[0]:.1f} → {values[1]:.1f} дБ, "
                          f"минимальное подавление {min(drops):.1f} дБ")
                    if name == f"Q{q:g}":
                        tracks["after"] = result
                    if name == "HP150":
                        tracks["highpass"] = result
    # Одинаковое усиление сохраняет соотношение громкостей файлов.
    gain = 0.9 / max(np.max(np.abs(x)) for x in tracks.values())
    for name, samples in tracks.items():
        sf.write(out / f"{name}.wav", samples * gain, fs, subtype="PCM_16")
    plot_spectrum(tracks["before"], tracks["after"], fs, out / "spectrum.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wav", type=Path, help="Свой чистый WAV, к нему программа добавит гул")
    parser.add_argument("--q", type=float, default=30)
    parser.add_argument("--level", type=float, default=0)
    parser.add_argument("--out", type=Path, default=ROOT / "out" / "sound")
    run(**vars(parser.parse_args()))
