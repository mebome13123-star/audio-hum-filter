"""3.9. RMS, плавные края, эхо и реверберация."""
from common import FS, np, read, save, signal, rms, db
x = read("chord")
y = x*.1/rms(x)
print("RMS",round(db(rms(x)),1),round(db(rms(y)),1))
ramp = np.linspace(0,1,int(.3*FS))
y[:len(ramp)] *= ramp
y[-len(ramp):] *= ramp[::-1]
echo = np.zeros(int(.6*FS))
echo[[0,FS//4,FS//2-1]] = [1,.5,.25]
t = np.arange(int(1.2*FS))/FS
room = np.random.default_rng(9).normal(size=len(t))*np.exp(-5*t)
room[0] = 4
for name,impulse in [("echo",echo),("reverb",room)]:
    z = signal.fftconvolve(y,impulse)
    print(name,len(z))
    save(name,z*abs(y).max()/abs(z).max() if name=="reverb" else z)
