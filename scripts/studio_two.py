"""Estimate the lead contour, refine the two stems and master a second studio edition."""
import csv
import json
import shutil
import tempfile

import numpy as np
from scipy import ndimage, signal
from scipy.io import wavfile
from scipy.special import expit
from analyze_bass import display, pcm
from studio import MICS, ENDS, H, N, process, room, signature, spectrum
from render import ALBUM, OUT, ROOT, RATE, ff, stats, tracks
from tag_live import tag, package

DEST = OUT/'studio-ii'
WEB = ROOT/'docs/album'
TITLE = ALBUM+' (Studio II)'
STEP = .02


def melody(x):
    # Normalized autocorrelation of a band-limited vocal estimate, 60 ms windows.
    z = signal.resample_poly(x,1,6)
    z = signal.sosfilt(signal.butter(4,[132,1650],fs=8000,btype='bandpass',output='sos'),z)
    frames = np.lib.stride_tricks.sliding_window_view(np.pad(z,240),480)[::160]
    lags = np.arange(9,65)
    contour = []
    for i in range(0,len(frames),500):
        a = frames[i:i+500]
        power = np.pad(np.cumsum(a*a,axis=1),((0,0),(1,0)))
        ac = np.fft.irfft(abs(np.fft.rfft(a,1024))**2)
        corr = 2*ac[:,lags]/(power[:,480-lags]+power[:,[-1]]-power[:,lags]+1e-10)
        peaks = (corr==ndimage.maximum_filter1d(corr,3,axis=1)) & (corr>.64)
        peaks[:,[0,-1]]=False
        # Prefer the first strong repeated period over its multiples.
        rank = np.where(peaks,corr-.004*lags,-1)
        j = np.argmax(rank,axis=1)
        row = np.arange(len(a))
        ok = (rank[row,j]>0) & (power[:,-1]/480>0.00023)
        j = j.clip(1,len(lags)-2)
        l,c,r = [corr[row,j+k] for k in (-1,0,1)]
        offset = (.5*(r-l)/np.maximum(2*c-l-r,1e-6)).clip(-.5,.5)
        midi = 69+12*np.log2(8000/(lags[j]+offset)/440)
        contour.extend(np.where(ok,midi,0))
    return ndimage.median_filter(np.array(contour),size=5)


def refine(pair,pitch,number):
    out = np.empty_like(pair)
    # Learn which bins follow the singer, preserving hard bass attacks and consonants.
    chunk,pad = H*880,H*36
    for i in range(0,len(pair),chunk):
        j=min(len(pair),i+chunk)
        a,b=max(0,i-pad),min(len(pair),j+pad)
        voice,bass=[spectrum(x) for x in pair[a:b].T]
        t=(a+np.arange(voice.shape[1])*H)/RATE
        f=np.fft.rfftfreq(N,1/RATE)[:,None].astype('f')
        m=pitch[np.rint(t/STEP).astype(int).clip(0,len(pitch)-1)]
        hz=(440*2**((m-69)/12)).astype('f')
        partial=np.maximum(1,np.round(f/hz))
        harmonic=np.exp(-.5*((f-hz*partial)/(21+.022*f))**2)*(m>0)
        harmonic=ndimage.gaussian_filter(harmonic,(.55,1.3))
        v,bp=[ndimage.uniform_filter(abs(u)**2,(3,6)).clip(1e-12) for u in (voice,bass)]
        lead=v/(v+bp)
        # Inverse harmonic mask on the bridge. Do not remove the lowest bass partials.
        cut=harmonic*lead*expit((f-145)/23)
        bridge=(1-.92*cut)*(.1+.9/(1+(f/760)**3))
        if number==6:
            solo=np.clip(np.minimum(t-65.4,100.1-t)*1.6,0,1)
            bridge=np.maximum(bridge,.98*solo)
        # Keep sibilants and speech. Taper non-harmonic low-mid spill during singing.
        gate=ndimage.gaussian_filter1d((m>0).astype('f'),3)
        mask=(.14+.86*lead)*(.99-.72*gate*(1-harmonic)/(1+(f/3400)**4))
        for k,z in enumerate([voice*mask,bass*bridge]):
            y=signal.istft(z,RATE,nperseg=N,noverlap=N-H)[1]
            out[i:j,k]=y[i-a:j-a]
    return out


def render(row,n,floors,tmp):
    start=row['a']/RATE
    pair=process(start,ENDS[n-1],n,floors)
    pitch=melody(pair[:,0])
    stems=refine(pair,pitch,n)
    # Print the processed stems separately before summing. The banjo stays with the bass.
    filters=[
        'highpass=f=122,equalizer=f=310:t=q:w=1:g=1.5,highshelf=f=5700:g=2.3,'
        'acompressor=threshold=0.092:ratio=2.9:attack=10:release=150:makeup=1.55',
        'highpass=f=35,equalizer=f=83:t=q:w=1:g=-1,equalizer=f=205:t=q:w=1:g=2,'
        'acompressor=threshold=0.125:ratio=3:attack=23:release=155:makeup=1.25']
    files=[]
    for k,label in enumerate(['vocal','bass']):
        p=DEST/'stems'/f"{row['number']}-{label}.wav"
        wavfile.write(tmp/'input.wav',RATE,stems[:,k])
        ff('-i',tmp/'input.wav','-af',filters[k],'-c:a','pcm_f32le',p)
        files.append(p)
    trim=[-4,-5,-4,-5,-6,-3,-5,-5,-5][n-1]
    # Light acoustic bus after summing. Control sub-bass, keep the body of the
    # instrument, soften prominent upper mids and preserve the pluck transient.
    bus = ('lowshelf=f=76:g=-1.5,equalizer=f=212:t=q:w=0.85:g=0.85,'
           'equalizer=f=880:t=q:w=0.78:g=-0.9,highshelf=f=7200:g=0.65,'
           'acompressor=threshold=0.18:ratio=1.35:attack=36:release=230:detection=rms')
    ff('-i',files[0],'-i',files[1],'-filter_complex',
       f'[1:a]volume={trim}dB[b];[0:a][b]amix=inputs=2:normalize=0,{bus}[out]',
       '-map','[out]','-c:a','pcm_f32le',tmp/'sum.wav')
    wav=DEST/'wav'/(row['name']+'.wav')
    mp3=DEST/'listen'/(row['name']+'.mp3')
    gain=-16-stats(tmp/'sum.wav')[0]
    ff('-i',tmp/'sum.wav','-af',f'volume={gain:.2f}dB,aresample=192000,'
       'alimiter=limit=0.76:attack=5:release=90:level=0:latency=1,aresample=48000',
       '-c:a','pcm_s24le',wav)
    ff('-i',wav,'-c:a','libmp3lame','-b:a','192k',mp3)
    for path in [wav,mp3]:
        tag(path,row,(tmp/'cover.jpg').read_bytes(),tmp,TITLE)
    details=display(pcm(wav))
    loud,span,peak=stats(wav)
    encoded=stats(mp3)
    if max(peak,encoded[2])>-1 or abs(loud+16)>.5:
        raise ValueError((n,loud,peak,encoded))
    details.update(lufs=loud,range=span,peak=peak)
    shutil.copyfile(mp3,WEB/(row['number']+'-remix.mp3'))
    return dict(remix=details),[n,len(pair)/RATE,loud,span,peak,*encoded]


def main():
    for sub in ['wav','listen','stems']:
        (DEST/sub).mkdir(exist_ok=True,parents=True)
    rows=tracks()
    floors=[room(p) for p in MICS]+[signature()]
    data=[]
    with tempfile.TemporaryDirectory(dir=DEST) as d, (DEST/'levels.csv').open('w') as f:
        tmp=Path(d)
        ff('-i',ROOT/'artwork/cover.png','-frames:v','1','-q:v','3',tmp/'cover.jpg')
        output=csv.writer(f,lineterminator='\n')
        output.writerow(['track','seconds','wav_LUFS','wav_LRA_LU','wav_dBTP','mp3_LUFS','mp3_LRA_LU','mp3_dBTP'])
        for n,r in enumerate(rows,1):
            guide,level=render(r,n,floors,tmp)
            output.writerow(level)
            f.flush()
            data.append(guide)
            (DEST/'guide.json').write_text(json.dumps(data,separators=(',',':')))
            print(level,flush=True)
        (DEST/'Play.m3u8').write_text((OUT/'studio/Play.m3u8').read_text())
        package(rows,tmp,DEST,TITLE)
    import vocal_guide
    vocal_guide.main()
    shutil.copyfile(DEST/'levels.csv',ROOT/'docs/studio-ii-levels.csv')


if __name__=='__main__':
    main()
