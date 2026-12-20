"""3.4. Сравнение окон на аккорде."""
from common import FS, OUT, plots, np, read, db, signal
x = read("chord")[:2048]
f = np.fft.rfftfreq(len(x),1/FS)
fig,ax = plots.plt.subplots(figsize=(9,3.6),layout="constrained")
for kind in ["boxcar","hann","blackman"]:
    w = signal.get_window(kind,len(x))
    a = 2*abs(np.fft.rfft(x*w))/w.sum()
    peaks = signal.find_peaks(a,height=.1,distance=4)[0]
    print(kind,f[peaks].round(1),a[peaks].round(3))
    ax.plot(f,db(a),label=kind)
ax.set(xlim=(150,500),ylim=(-100,0),xlabel="Частота, Гц",ylabel="Амплитуда, дБFS")
ax.legend()
plots.finish(fig,OUT/"ex04.png")
