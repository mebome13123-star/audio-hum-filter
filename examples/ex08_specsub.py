"""3.8. Спектральное вычитание с оценкой шума по паузе."""
from common import FS, np, read, signal, save, snr
ref = np.pad(.5*read("chord")*32768/32767,(FS//2,0))
x = ref + np.random.default_rng(8).normal(0,.05,ref.size)
_,t,z = signal.stft(x,FS,nperseg=512,noverlap=384)
noise = abs(z[:,t<.4]).mean(axis=1,keepdims=True)
gain = np.maximum(1-2*noise/np.maximum(abs(z),1e-12),.02)
y = signal.istft(z*gain,FS,nperseg=512,noverlap=384)[1][:len(x)]
print("SNR",round(snr(ref,x),1),round(snr(ref,y),1))
save("specsub",y)
