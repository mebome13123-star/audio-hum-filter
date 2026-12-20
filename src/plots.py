"""Графики анализа и исследования."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import signal
from .metrics import db, spectrum

COLORS = ["#ae4b22", "#006864", "#384f91"]
plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.alpha": .18})


def finish(fig: plt.Figure, target: Path) -> None:
    """Сохраняет рисунок и освобождает память."""
    fig.savefig(target, dpi=145, facecolor="white")
    plt.close(fig)


def compare(tracks: dict, fs: int, prefix: Path) -> None:
    """Показывает исходник и обработку на одних шкалах."""
    n = len(next(iter(tracks.values())))
    window = min(round(.04*fs), n)
    step = max(window//4, n//1200)
    start = max(0, min(n-window, abs(next(iter(tracks.values()))).argmax()-window//2))
    for mode in ("wave", "spectrum", "spectrogram"):
        fig, axes = plt.subplots(len(tracks), 1, figsize=(9, 2.15*len(tracks)+.6),
                                 layout="constrained", sharex=True, sharey=True, squeeze=False)
        for ax, (name, x), color in zip(axes[:,0], tracks.items(), COLORS):
            ax.set_title(name, loc="left", fontsize=10)
            if mode == "wave":
                ax.plot(np.arange(n)/fs, x, lw=.5, color=color)
                ax.set(ylabel="Амплитуда, FS", xlabel="Время, с")
            elif mode == "spectrum":
                freq, mag = spectrum(x, fs)
                ax.plot(freq, mag, lw=.6, color=color)
                ax.set(xlim=(0,min(1100,fs/2)), ylim=(-155,3),
                       ylabel="Уровень, дБFS", xlabel="Частота, Гц")
            else:
                f,t,z = signal.stft(x, fs, window="hann", nperseg=window,
                                    noverlap=window-min(window,step), padded=False, boundary=None)
                ax.grid(False)
                ax.pcolormesh(t, f, db(z), shading="auto", vmin=-90, vmax=0, cmap="magma",
                              rasterized=True)
                ax.set(ylabel="Частота, Гц", xlabel="Время, с", ylim=(0,min(fs/2,4000)))
        if mode == "spectrogram":
            fig.colorbar(ax.collections[-1], ax=axes[:,0], label="Модуль STFT, дБFS")
        finish(fig, Path(f"{prefix}_{mode}.png"))
    fig, ax = plt.subplots(figsize=(9,3),layout="constrained")
    for (name,x),color in zip(tracks.items(), COLORS):
        ax.plot(1000*np.arange(start,start+window)/fs, x[start:start+window],
                label=name, color=color, lw=1)
    ax.set(xlabel="Время, мс",ylabel="Амплитуда, FS")
    ax.legend(ncol=3,fontsize=9)
    finish(fig, Path(f"{prefix}_fragment.png"))


def response(bank: dict, fs: int, last: float, path: Path) -> None:
    """Сравнивает АЧХ при одном проходе и при фильтрации вперёд и назад."""
    fig, ax = plt.subplots(figsize=(9,3.8),layout="constrained")
    for (name,sos),color in zip(bank.items(),COLORS):
        f,h = signal.freqz_sos(sos, worN=np.linspace(0,min(fs/2,last*1.25),12501), fs=fs)
        label = "Каскад" if name == "notch" else "ФВЧ"
        ax.plot(f,db(h),color=color,lw=1,ls="--",label=label+", один проход")
        ax.plot(f,2*db(h),color=color,lw=1.2,label=label+", два прохода")
    ax.set(ylim=(-85,4),xlabel="Частота, Гц",ylabel="Передача, дБ")
    ax.legend(ncol=2,fontsize=8,loc="lower right")
    finish(fig,path)


def study(path: Path) -> None:
    """Строит зависимости по CSV, не пересчитывая результаты."""
    with path.open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    fig, axes = plt.subplots(2,1,figsize=(9,6.6),layout="constrained")
    for ax,key,label in zip(axes,["min_drop_db","snr_after"],["Мин. подавление, дБ","SNR после, дБ"]):
        for level,color in zip([-30,-20,-10],COLORS):
            subset = [r for r in rows if r["method"]=="notch" and
                      float(r["level_dbfs"])==level and float(r["tuning_hz"])==50]
            ax.plot([float(r["q"]) for r in subset],[float(r[key]) for r in subset],
                    "o-",color=color,label=f"Фон {level} дБFS")
        ax.set(xlabel="Добротность Q",ylabel=label,xticks=[5,15,30,60])
        ax.legend(ncol=3,fontsize=9)
    axes[0].axhline(30,ls="--",color="black",lw=1)
    finish(fig,path.with_suffix(".png"))
    fig, ax = plt.subplots(figsize=(9,3.6),layout="constrained")
    for hz,color in zip([49.9,50,50.1],COLORS):
        group = [r for r in rows if r["method"]=="notch" and float(r["level_dbfs"])==-20
                 and float(r["tuning_hz"])==hz]
        ax.plot([float(r["q"]) for r in group],[float(r["min_drop_db"]) for r in group],
                "o-",color=color,label=f"{hz} Гц")
    ax.axhline(30,ls="--",lw=1,color="black")
    ax.set(xlabel="Добротность Q",ylabel="Мин. подавление, дБ",xticks=[5,15,30,60])
    ax.legend(ncol=3)
    finish(fig,path.with_name("tuning.png"))
