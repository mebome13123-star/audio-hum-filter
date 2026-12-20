"""3.7. Режектор 50 Гц и полоса 400–480 Гц."""
from common import FS, read, signal, save, np, snr
x = read("noisy")*32768/32767
ref = .5*np.sin(2*np.pi*440*np.arange(len(x))/FS)
notch = signal.filtfilt(*signal.iirnotch(50,30,FS),x)
sos = signal.butter(4,[400,480],"bandpass",fs=FS,output="sos")
y = signal.sosfiltfilt(sos,notch)
middle = slice(FS//10,-FS//10)
print("SNR до, после режектора и полосы:",[round(float(snr(ref,v)),1) for v in [x,notch,y]])
print("Без краёв",round(snr(ref[middle],y[middle]),1))
save("denoised",y)
