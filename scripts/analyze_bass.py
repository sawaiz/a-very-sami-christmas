"""Generate audio-derived note hypotheses, attack times and per-version display data."""
import csv
import json
import wave
import numpy as np
from scipy import signal, ndimage
from check import samples
from render import ROOT, OUT, RATE, tracks

OPEN = [28,33,38,43]  # E1 A1 D2 G2, sounding MIDI
SR = 2400
HOP = 0.02


def pcm(path, start=0, size=None):
    with wave.open(str(path)) as w:
        return samples(w,start,size or w.getnframes()).astype('f')/8388608


def events(x):
    # 160 ms tapered spectrum every 20 ms, interpolated on a 0.5 Hz grid.
    z = signal.resample_poly(x,1,20)
    frames = np.lib.stride_tricks.sliding_window_view(np.pad(z,192),384)[::48]
    win = np.hanning(384).astype('f')
    spec = np.concatenate([abs(np.fft.rfft(part*win,n=4800)[:,:1000])/win.sum()
                           for part in np.array_split(frames, max(1,len(frames)//400))])
    spec = 20*np.log10(spec+1e-8)
    # Require local peaks. The bridge pickup often emphasizes partials 2 and 3.
    base = np.arange(28,51,0.2)
    hz = 440*2**((base-69)/12)
    strength = np.zeros((len(frames),len(base)),dtype='f')
    for h,w in enumerate([1.18,1,.82,.50,.40,.30],1):
        idx = np.rint(hz*h*2).astype(int)
        ok = idx<975
        k = idx[ok]
        height = spec[:,k]
        contrast = height-(spec[:,k-20]+spec[:,k+20])/2
        strength[:,ok] += w*np.clip(height+46,0,31)*np.clip(.45+contrast/22,.05,1)
    strength = ndimage.gaussian_filter1d(strength,1.3,axis=0)
    # Positive spectral change separates consecutive plucks of the same pitch.
    lo = 10**(spec[:,78:291:4]/20)
    change = np.maximum(0,lo[2:]-lo[:-2]).sum(axis=1)
    flux = ndimage.gaussian_filter1d(np.pad(change,(1,1)),1.0)
    energy = spec[:,76:282].max(axis=1)
    hits = signal.find_peaks(flux,prominence=.050,distance=10)[0]
    hits = [i for i in hits if energy[i:i+7].max()>-36 and flux[i]>.073]
    result = []
    for i,ix in enumerate(hits):
        stop = hits[i+1] if i+1<len(hits) else len(frames)
        if ix+3>=len(frames):
            continue
        scores = strength[ix+2:min(ix+12,stop)].mean(axis=0)
        if not len(scores) or not np.isfinite(scores).all() or scores.max()<10:
            continue
        best = scores.argmax()
        m = int(round(base[best]))
        end = min(stop,ix+67)
        tail = np.flatnonzero(energy[ix:end]>-41)
        if len(tail)<3:
            continue
        end = min(stop,ix+tail[-1]+1)
        string = max(k for k,n in enumerate(OPEN) if n<=m)
        step = m-OPEN[string]
        # Fixed 1-2-4 hand span. Shift the hand for notes outside half position.
        finger = [0,1,2,4,4,4,4,4][step]
        if result and result[-1][2]==m and ix*HOP-result[-1][0]<.42 and flux[ix]<.2:
            result[-1][1] = round(end*HOP-result[-1][0],3)
            continue
        result.append([round(ix*HOP,3),round((end-ix)*HOP,3),m,string,step,finger])
    return result


def display(x):
    # Store real measured waveforms, not a random placeholder.
    wave = [int(np.clip(round(110*np.mean(s*s)**.24),1,100)) for s in np.array_split(x,580)]
    freq,psd = signal.welch(x,RATE,nperseg=8192,noverlap=0)
    bands = [35,90,180,350,700,1400,2800,5600,11200]
    power = [round(float(10*np.log10(1e-12+psd[(freq>=a)&(freq<b)].sum()*freq[1])),1)
             for a,b in zip(bands,bands[1:])]
    return dict(duration=len(x)/RATE,wave=wave,bands=power)


def main():
    data = []
    for r in tracks():
        info = dict(title=r['title'],id=r['number'])
        for key,d in [('live',OUT),('studio',OUT/'studio')]:
            info[key] = display(pcm(d/'wav'/(r['name']+'.wav')))
            with (d/'levels.csv').open() as f:
                level = list(csv.DictReader(f))[int(r['number'])-1]
            info[key].update(lufs=float(level['wav_LUFS']),peak=float(level['wav_dBTP']),
                             range=float(level['wav_LRA_LU']))
        for key,file in [('voice','TX01-vocal.wav'),('bass','TX02-bass.wav')]:
            x = pcm(OUT/'daw'/file,r['a'],r['b']-r['a'])
            info[key] = display(x*10**(-4/20))
        info['notes'] = events(x)
        print(r['number'],len(info['notes']),info['notes'][:3],flush=True)
        data.append(info)
    (ROOT/'docs/album/tracks.json').write_text(json.dumps(data,separators=(',',':')))


if __name__ == '__main__':
    main()
