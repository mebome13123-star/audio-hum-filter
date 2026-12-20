"""Обработка файлов, синтетическая модель и серия измерений."""
import csv
from pathlib import Path
from time import perf_counter
import numpy as np
from . import audioio, plots, synth
from .metrics import levels, snr
from .processing import apply, filters

ROOT = Path(__file__).resolve().parents[1]
FREQS = np.arange(50,501,50)


def process(path: Path, out: Path, method: str = "both", q: float = 30,
            f0: float = 50, harmonics: int = 10, cutoff: float = 150,
            reference: Path | None = None, allow_long: bool = False) -> dict:
    """Обрабатывает запись без подмешивания помех и без изменения оригинала."""
    out.mkdir(parents=True,exist_ok=True)
    x,fs,info = audioio.read(path,allow_long)
    if not 1 <= harmonics <= 100 or not 1 <= f0 < fs/2:
        raise ValueError("Нужно от 1 до 100 гармоник и частота от 1 Гц")
    freq = f0*np.arange(1,harmonics+1)
    bank = filters(fs,freq,q,cutoff)
    if method not in ("both","notch","highpass","analyze"):
        raise ValueError("Неизвестный метод")
    selected = {k:v for k,v in bank.items() if method in ("both",k)}
    ref = None
    if reference:
        ref,rate,_ = audioio.read(reference,allow_long)
        if rate != fs or len(ref) != len(x):
            raise ValueError("У эталона и входа должны совпадать частота и длина")
    prefix = out / path.stem
    before = levels(x,fs,freq)
    tracks = {"Исходная запись":x}
    info += [f"Окно Ханна 40 мс для STFT. Q={q:g}, ФВЧ {cutoff:g} Гц.",
             "Пики до фильтрации (Гц, дБFS):",
             "  ".join(f"{f:g}: {v:.2f}" for f,v in zip(freq,before))]
    if ref is None:
        info.append("Нет чистого эталона. SNR не вычисляется.")
    else:
        info.append(f"SNR до: {snr(ref,x):.2f} дБ")
    if len(x)/fs < 1:
        info.append("Короткая запись: оценки гармоник могут быть неточны.")
    result = {}
    for name,sos in selected.items():
        dest = out / f"{path.stem}_{name}.wav"
        if dest.resolve() in {p.resolve() for p in (path,reference) if p}:
            raise ValueError("Выходной файл совпадает с исходным или эталоном")
        y = audioio.write(dest,apply(x,sos),fs)
        tracks["Каскад режекторов" if name=="notch" else "ФВЧ"] = y
        after = levels(y,fs,freq)
        drops = before-after
        result[name] = drops
        info.append(f"{name}: минимальная разность пиков {min(drops):.2f} дБ")
        if name == "notch" and min(drops) < 30:
            info.append("Порог 30 дБ достигнут не на всех частотах. Проверьте исходные пики.")
        if ref is not None:
            info.append(f"SNR после {name}: {snr(ref,y):.2f} дБ")
        with (out / f"{path.stem}_{name}_peaks.csv").open("w",newline="",encoding="utf-8") as file:
            table = csv.writer(file)
            table.writerow(["frequency_hz","before_dbfs","after_dbfs","drop_db"])
            table.writerows(zip(freq,before,after,drops))
    if selected:
        plots.response(selected,fs,max(freq[-1],cutoff),out / f"{path.stem}_response.png")
    plots.compare(tracks,fs,prefix)
    text = "\n".join(info)
    print(text)
    (out / f"{path.stem}_info.txt").write_text(text+"\n",encoding="utf-8")
    return result


def demo(out: Path, q: float = 30) -> dict:
    """Создаёт эталон и смесь с гулом -20 дБFS и белым шумом -40 дБFS."""
    out.mkdir(parents=True,exist_ok=True)
    clean = np.tile(.30*synth.voice(),3)
    ref = out / "clean.wav"
    noisy = out / "hum_voice.wav"
    audioio.write(ref,clean,synth.FS)
    audioio.write(noisy,synth.mixture(clean,synth.FS,FREQS,-20),synth.FS)
    return process(noisy,out,q=q,reference=ref)


def sweep(out: Path) -> None:
    """Меняет Q, настройку частоты и уровень фона. Повторяет ФВЧ при каждом уровне."""
    out.mkdir(parents=True,exist_ok=True)
    fs = synth.FS
    ref = np.tile(.30*synth.voice(),3)
    target = out / "experiments.csv"
    with target.open("w",newline="",encoding="utf-8") as file:
        table = csv.writer(file)
        table.writerow(["file","method","level_dbfs","tuning_hz","q","snr_before",
                        "snr_after","min_drop_db","time_ms",*[f"drop_{f}" for f in FREQS]])
        for level in (-30,-20,-10):
            name = f"model_{level}dBFS.wav"
            x = audioio.write(out/name,synth.mixture(ref,fs,FREQS,level),fs)
            before = levels(x,fs,FREQS)
            cases = [("notch",hz,q) for hz in (49.9,50,50.1) for q in (5,15,30,60)]
            for method,hz,q in cases + [("highpass",50,30)]:
                sos = filters(fs,FREQS*hz/50,q)[method]
                start = perf_counter()
                y = apply(x,sos)
                elapsed = 1000*(perf_counter()-start)
                drops = before-levels(y,fs,FREQS)
                table.writerow([name,method,level,hz if method=="notch" else "",
                                q if method=="notch" else "",
                                *np.round([snr(ref,x),snr(ref,y),min(drops),elapsed,*drops],4)])
    plots.study(target)
    print(f"Таблица экспериментов: {target}")
