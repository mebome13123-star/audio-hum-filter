"""3.5. Разрешение во времени и по частоте."""
from common import FS, OUT, plots, read, np, signal
x = read("chirp")
x[[8000,8400,24000]] += 1
fig,axes = plots.plt.subplots(1,2,figsize=(10,3.5),layout="constrained")
for ax,n in zip(axes,[128,1024]):
    f,t,p = signal.spectrogram(x,FS,window="hann",nperseg=n,noverlap=3*n//4)
    ax.grid(False)
    ax.pcolormesh(t,f,10*np.log10(p+1e-12),cmap="magma",vmin=-100,vmax=-20)
    ax.set(title=f"Окно {n}",xlabel="Время, с",ylabel="Частота, Гц")
    print(n,FS/n,"Гц",250*n/FS,"мс")
plots.finish(fig,OUT/"ex05.png")
