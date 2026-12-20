"""3.2. Паспорт записи, полный сигнал и короткий фрагмент."""
from common import OUT, plots, np
from src.audioio import read

x,fs,info = read(OUT/"chord.wav")
print(*info,sep=chr(10))
fig,axes = plots.plt.subplots(2,1,figsize=(9,4),layout="constrained")
for ax,y in zip(axes,[x,x[:fs//50]]):
    ax.plot(np.arange(len(y))/fs,y,lw=.7)
    ax.set(xlabel="Время, с",ylabel="Амплитуда, FS")
plots.finish(fig,OUT/"ex02.png")
