"""3.3. Квантование и снижение частоты в четыре раза."""
from common import FS, OUT, plots, np, read, save, signal, snr
x = read("tone")
bits = np.arange(4,13,2)
scores = []
for k in bits:
    factor = 2**(k-1)
    scores.append(snr(x,np.rint(x*factor)/factor))
    print(k,"бит",round(scores[-1],1),"дБ, теория",round(6.02*k+1.76,1))
s = read("chirp")
fig,axes = plots.plt.subplots(1,3,figsize=(11,3.3),layout="constrained")
axes[0].plot(bits,scores,"o-")
axes[0].set(xlabel="Разрядность, бит",ylabel="SNR, дБ")
for ax,name,y in zip(axes[1:],["naive","poly"],[s[::4],signal.resample_poly(s,1,4)]):
    save("chirp_"+name,y,FS//4)
    ax.grid(False)
    ax.specgram(y,Fs=FS//4,NFFT=128,noverlap=96,vmin=-100,vmax=-20,cmap="magma")
    ax.set(title=name,xlabel="Время, с",ylabel="Частота, Гц")
plots.finish(fig,OUT/"ex03.png")
