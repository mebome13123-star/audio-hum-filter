"""3.1. Создание четырёх тестовых сигналов."""
from common import FS, OUT, np, sf

t = np.arange(2*FS)/FS
tone = .5*np.sin(2*np.pi*440*t)
chord = np.mean([np.sin(2*np.pi*f*t) for f in (262,330,392)],axis=0)
chirp = .5*np.sin(2*np.pi*(100*t+975*t*t))
noisy = tone + .2*np.sin(2*np.pi*50*t) + np.random.default_rng(19).normal(0,.1,t.size)
for name,x in dict(tone=tone,chord=chord,chirp=chirp,noisy=noisy).items():
    print(name,len(x),"пик",round(abs(x).max(),3),"перегрузок",sum(abs(x)>1))
    sf.write(OUT/(name+".wav"),np.rint(np.clip(x,-1,1)*32767).astype("int16"),FS)
