"""3.6. Фильтры нижних частот с номиналом 1 кГц."""
from common import FS, OUT, plots, np, read, signal, db, save
fir = signal.firwin(101,1000,fs=FS)
iir = signal.butter(4,1000,fs=FS,output="sos")
fig,axes = plots.plt.subplots(2,1,figsize=(9,5),layout="constrained")
for name,(f,h) in [("КИХ",signal.freqz(fir,fs=FS,worN=4096)),
                   ("БИХ",signal.freqz_sos(iir,fs=FS,worN=4096))]:
    a = db(h)
    print(name,"-3 дБ:",round(f[abs(a+3).argmin()],1),"Гц, 2 кГц:",round(a[1024],1),"дБ")
    axes[0].plot(f,a,label=name)
axes[0].set(ylim=(-90,5),xlabel="Частота, Гц",ylabel="Передача, дБ")
axes[0].legend()
x = read("chirp")
y = signal.lfilter(fir,[1],x)
save("fir",y)
save("iir",signal.sosfiltfilt(iir,x))
axes[1].plot(np.arange(len(y))/FS,y,lw=.4)
axes[1].set(xlabel="Время, с",ylabel="Амплитуда, FS")
plots.finish(fig,OUT/"ex06.png")
