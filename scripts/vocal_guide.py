"""Follow the most continuous pitched lead in the printed vocal stem."""
import json
import numpy as np
from scipy import signal, ndimage
from scipy.io import wavfile
from render import ROOT, OUT, RATE

FOLDER = OUT/'studio-ii'


def track_voice(samples):
    # A pitch grid in quarter semitones, plus a separate unvoiced state.
    x = signal.resample_poly(samples,1,6)
    x = signal.sosfilt(signal.butter(3,[145,1900],fs=8000,btype='bandpass',output='sos'),x)
    frames = np.lib.stride_tricks.sliding_window_view(np.pad(x,280),560)[::160]
    midi = np.arange(48,76,.25)
    hz = 440*2**((midi-69)/12)
    tau = 8000/hz
    lag = tau.astype(int)
    scores = []
    for i in range(0,len(frames),500):
        block = frames[i:i+500]
        spectrum = np.fft.rfft(block,2048)
        ac = np.fft.irfft(abs(spectrum)**2)
        power = np.pad(np.cumsum(block**2,axis=1),((0,0),(1,0)))
        def corr(k):
            return 2*ac[:,k]/(power[:,560-k]+power[:,[-1]]-power[:,k]+1e-10)
        strength = corr(lag)*(1-(tau-lag))+corr(lag+1)*(tau-lag)
        # Repeated periods also score highly. Reward candidates explaining the
        # first few partials and penalize inaudibly quiet passages.
        amp = abs(np.fft.rfft(block*np.hanning(560),2048))
        bins = np.rint(hz[:,None]*np.arange(1,5)*2048/8000).astype(int)
        evidence = (amp[:,bins]@[1,.63,.36,.25])/(amp.max(axis=1,keepdims=True)+1e-6)
        level = np.clip((power[:,[-1]]/560)**.5/.015,0,1)
        scores.append((strength+.28*evidence)*level-.73-.045*np.maximum(0,midi-71))
    emission = np.vstack(scores)
    emission = np.pad(emission,((0,0),(0,1)))
    distance = abs(midi[:,None]-midi[None,:])
    cost = np.pad(np.minimum(.08*distance+.2*(distance>1),1.25),1,constant_values=.42)[1:,1:]
    cost[-1,-1]=0
    best = np.zeros(len(midi)+1)
    back = np.empty(emission.shape,dtype=np.int16)
    for i,row in enumerate(emission):
        candidates = best[:,None]-cost
        back[i] = candidates.argmax(axis=0)
        best = candidates.max(axis=0)+row
    state = best.argmax()
    values = np.r_[midi,0]
    result = np.empty(len(back))
    for j in reversed(range(len(back))):
        result[j] = values[state]
        state = back[j,state]
    return ndimage.median_filter(result,size=3)


def main():
    data = json.loads((FOLDER/'guide.json').read_text())
    for i,row in enumerate(data,1):
        rate,samples = wavfile.read(FOLDER/'stems'/f'{i:02}-vocal.wav')
        assert rate==RATE and samples.ndim==1
        pitch = track_voice(samples)
        if i==8:
            pitch = np.insert(pitch,2960,np.zeros(569))
        row['pitch'] = np.round(pitch*10).astype(int).tolist()
    (ROOT/'docs/album/guide.json').write_text(json.dumps(data,separators=(',',':')))


if __name__=='__main__':
    main()
