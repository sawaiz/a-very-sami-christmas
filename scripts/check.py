"""Audit PCM identity, sync, full scale samples and rendered levels. Requires NumPy and SciPy."""
import csv
import wave
import numpy as np
from scipy import signal
from render import OUT, RATE, OFFSET, sources, tracks, stats


def samples(f, start, size):
    f.setpos(start)
    a = np.frombuffer(f.readframes(size),np.uint8).reshape(-1,3)
    return (a[:,2].view(np.int8).astype('i')<<16)+(a[:,1].astype('i')<<8)+a[:,0]


def check_pair(f, paths, skip):
    f.rewind()
    for path in paths:
        with wave.open(str(path)) as src:
            src.setpos(skip)
            skip = 0
            while data := src.readframes(10*RATE):
                assert f.readframes(len(data)//3) == data, path
    tail = f.getnframes()-f.tell()
    assert f.getnframes() == 114676483 and not any(f.readframes(tail))
    return tail


def scan(f, start, n):
    raw = samples(f,start,n)
    hits = (raw == 8388607) | (raw == -8388608)
    counts = np.add.reduceat(hits,np.arange(0,n,RATE))
    worst = f'{start/RATE+counts.argmax():.3f}' if hits.any() else ''
    x = raw.astype('d')/8388608
    return [int(hits.sum()),worst,round(10*np.log10(np.mean(x*x)),2)]


def alignment(v,b,t):
    # Correlate common high-frequency content within ±20 ms of the chosen offset.
    pad = RATE//50
    sos = signal.butter(4,[1600,6500],fs=RATE,btype='bandpass',output='sos')
    x = signal.sosfilt(sos,samples(v,t*RATE,RATE))
    y = signal.sosfilt(sos,samples(b,t*RATE-pad,RATE+2*pad))
    c = signal.correlate(y,x,'valid',method='fft')
    i = abs(c).argmax()
    coeff = c[i]/np.sqrt((x*x).sum()*(y[i:i+RATE]**2).sum())
    return float(abs(coeff)),t,int(OFFSET+i-pad),round(float(coeff),3)


def main():
    files = sources()
    rows = tracks()
    with (OUT/'levels.csv').open() as f:
        levels = list(csv.DictReader(f))
    assert len(rows)==len(levels)
    with wave.open(str(OUT/'daw/TX01-vocal.wav')) as v, wave.open(str(OUT/'daw/TX02-bass.wav')) as b, \
         (OUT/'audit.csv').open('w') as f:
        assert check_pair(v,[files['TX01_MIC003'],files['TX01_MIC004']],0) == 0
        assert check_pair(b,[files['TX02_MIC001'],files['TX02_MIC002']],OFFSET) == 2327957
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['track','vocal_full_scale','vocal_worst_from_s','vocal_RMS_dBFS',
                      'bass_full_scale','bass_worst_from_s','bass_RMS_dBFS',
                      'sync_at_s','TX02_lag_samples','correlation'])
        for r, lev in zip(rows,levels):
            n = r['b']-r['a']
            anchor = max(alignment(v,b,t) for t in range(int(r['a']/RATE)+1,int(r['b']/RATE)-1,3))
            assert abs(anchor[2]-OFFSET)<24, anchor
            out.writerow([r['number'],*scan(v,r['a'],n),*scan(b,r['a'],n),*anchor[1:]])
            for ext, folder in [('wav','wav'),('mp3','listen')]:
                p = OUT/folder/(r['name']+'.'+ext)
                if ext == 'wav':
                    with wave.open(str(p)) as w:
                        assert w.getparams()[:4] == (1,3,RATE,n)
                        assert max(abs(samples(w,0,240))) < 0.1*8388608
                        assert max(abs(samples(w,n-240,240))) < 0.01*8388608
                measured = stats(p)
                assert abs(measured[0]+17)<0.6 and measured[2]<=-1, (p,measured)
                assert measured == [float(lev[ext+k]) for k in ('_LUFS','_LRA_LU','_dBTP')]
            print('Checked',r['name'],flush=True)


if __name__ == '__main__':
    main()
