"""3.10. Детектор речи и основной тон по автокорреляции."""
from common import FS, OUT, synth, np, plots, save, db
x = .8*synth.voice(.005)
save("voice",x)
frames = np.lib.stride_tricks.sliding_window_view(x,400)[::160]
zcr = (np.diff(np.sign(frames),axis=1)!=0).mean(axis=1)
weighted = frames*np.hamming(400)
energy = db(np.sqrt(np.mean(weighted**2,axis=1)))
mask = energy > energy.max()-30
cuts = np.flatnonzero(np.diff(mask.astype(int),prepend=0,append=0))
for left,right in cuts.reshape(-1,2):
    lags = [40+np.argmax(np.correlate(row,row,"full")[439:665])
            for row in weighted[left:right]]
    print(left/100,right/100,"с",round(np.median(FS/np.array(lags)),1),
          "Гц, ZCR",round(zcr[left:right].mean(),3))
fig,axes = plots.plt.subplots(2,1,figsize=(9,4),layout="constrained")
for ax,values,label in zip(axes,[energy,zcr],["RMS, дБFS","Доля переходов"]):
    ax.plot(np.arange(len(values))*.01,values)
    ax.set(xlabel="Время, с",ylabel=label)
axes[0].axhline(energy.max()-30,color="red",ls="--")
plots.finish(fig,OUT/"ex10.png")
