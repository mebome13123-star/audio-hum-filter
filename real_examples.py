"""Повторение примеров 2, 4 и 5 на реальной записи."""
from pathlib import Path
import sys
import numpy as np
from scipy import signal
from src.audioio import read, write
from src.synth import mixture
from src.metrics import db
from src.plots import plt, finish
from src.sound import ROOT, process, FREQS


def repeat(path: Path, dest: Path) -> None:
    """Сравнивает три окна ДПФ и две длины окна спектрограммы."""
    x,fs,lines = read(path)
    dest.mkdir(parents=True,exist_ok=True)
    n = min(len(x),2048)
    pos = int(np.clip(abs(x).argmax()-n//2,0,len(x)-n))
    fig,axes = plt.subplots(2,2,figsize=(10,6),layout="constrained")
    axes[0,0].plot(np.arange(len(x))/fs,x,lw=.6)
    axes[0,0].set(xlabel="Время, с",ylabel="Амплитуда, FS")
    f = np.fft.rfftfreq(n,1/fs)
    for window in ("boxcar","hann","blackman"):
        w = signal.get_window(window,n)
        mag = db(2*abs(np.fft.rfft(w*x[pos:pos+n]))/w.sum())
        k = mag[1:].argmax()+1
        lines.append(f"{window}: максимум {f[k]:.2f} Гц, {mag[k]:.2f} дБFS")
        axes[0,1].plot(f,mag,label=window,lw=.65)
    axes[0,1].set(xlim=(0,1200),xlabel="Частота, Гц",ylabel="Уровень, дБFS")
    axes[0,1].legend(fontsize=8)
    for ax,length in zip(axes[1],[128,1024]):
        size = min(length,len(x))
        f,t,p = signal.spectrogram(x,fs,window="hann",nperseg=size,noverlap=size*3//4)
        lines.append(f"Окно {size}: {fs/size:.3f} Гц, шаг {250*size/fs:.1f} мс")
        ax.grid(False)
        ax.pcolormesh(t,f,10*np.log10(p+1e-14),vmin=-110,vmax=-40,cmap="magma")
        ax.set(title=f"Окно {size}",xlabel="Время, с",ylabel="Частота, Гц")
    finish(fig,dest/"real_examples.png")
    print(*lines,sep=chr(10))
    (dest/"real_examples.txt").write_text(chr(10).join(lines),encoding="utf-8")
    if fs > 1000:
        noisy = mixture(x,fs,FREQS,-20)
        if abs(noisy).max() < 1:
            example = dest / "osr_hum.wav"
            if example.resolve() == path.resolve():
                raise ValueError("Исходник не должен совпадать с именем смеси")
            write(example,noisy,fs)
            process(example,dest,reference=path)
        else:
            print("Пропуск дополнительной смеси из-за возможной перегрузки")


def speech_demo(dest: Path = ROOT/"out"/"speech") -> None:
    """Обрабатывает семь секунд из Open Speech Repository без доступа к сети."""
    path = ROOT/"data"/"osr.wav"
    print("Реальная речь: Open Speech Repository, OSR_us_000_0010_8k.wav")
    repeat(path,dest)
    print("Результаты для речи:",dest)


if __name__=="__main__" and len(sys.argv)==1:
    speech_demo()
elif __name__=="__main__":
    path = Path(sys.argv[1])
    if not path.is_file():
        raise SystemExit("Укажите существующую запись после real_examples.py")
    repeat(path,ROOT/"private"/"real")
