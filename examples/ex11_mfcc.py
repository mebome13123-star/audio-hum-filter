"""3.11. Сорок мел-фильтров и тринадцать коэффициентов."""
from common import FS, OUT, plots, np, read, signal
from scipy.fft import dct
x = read("voice")
_,t,p = signal.spectrogram(x,FS,window="hamming",nperseg=400,noverlap=240,nfft=512)
edges = (513*700*np.expm1(np.linspace(0,np.log1p(FS/1400),42))/FS).astype(int)
bank = np.zeros((40,257))
for row,(lo,mid,hi) in zip(bank,np.lib.stride_tricks.sliding_window_view(edges,3)):
    row[:] = np.interp(np.arange(257),[lo,mid,hi],[0,1,0])
mel = bank@p
coeff = dct(np.log(mel+1e-10),axis=0,norm="ortho")[:13]
print(p.shape,mel.shape,coeff.shape,coeff.mean(axis=1)[:5].round(2))
fig,ax = plots.plt.subplots(figsize=(9,3.5),layout="constrained")
ax.grid(False)
ax.imshow(coeff[1:],extent=[t[0],t[-1],.5,12.5],origin="lower",aspect="auto",cmap="coolwarm")
ax.set(xlabel="Время, с",ylabel="Номер MFCC")
plots.finish(fig,OUT/"ex11.png")
