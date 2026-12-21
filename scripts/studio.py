"""Experimental two-channel isolation for this set. Timings are TX01 seconds."""
import csv
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np
from scipy import signal, ndimage
from scipy.io import wavfile
from scipy.special import expit
from check import samples
from tag_live import COVER_JPEG
from render import ALBUM, ARTIST, OUT, ROOT, RATE, ff, stats, tracks

DEST = OUT/'studio'
N, H = 3072, 512
ENDS = [366.69, 502.68, 690.00, 996.64, 1210.55, 1460.16, 1726.38, 2065.14, 2234.32]
MICS = [OUT/'daw'/f for f in ('TX01-vocal.wav','TX02-bass.wav')]
COVER = ROOT/'artwork/cover.png'


def read(path, start, n):
    with wave.open(str(path)) as f:
        return samples(f, round(start*RATE), n).astype('f')/8388608


def spectrum(x):
    return signal.stft(x, RATE, nperseg=N, noverlap=N-H)[2]


def smooth(x, size=(3,5)):
    return ndimage.uniform_filter(x,size)


def power(x):
    return np.maximum(smooth(abs(x)**2),1e-14)


def db(p):
    return 10*np.log10(p)


def room(path):
    # Gaps between announcements with no bass or lead vocal.
    clips = [read(path,t,round(d*RATE)) for t,d in [(1323,2.7),(1807,5.3),(1872.55,1.05)]]
    floor = np.percentile(power(spectrum(np.concatenate(clips))),80,axis=1)
    return db(ndimage.gaussian_filter1d(floor,1.3))[:,None].astype('f')


def signature():
    # Estimate the phase of vocal spill using loud sung sections throughout the set.
    total = 0
    for t in (177,215,401,550,630,798,1080,1160,1543,1582,1910,1990,2140):
        v,b = [spectrum(read(p,t,10*RATE)) for p in MICS]
        good = (abs(v)>np.percentile(abs(v),90,axis=1,keepdims=True)) & (abs(v)>1.3*abs(b))
        avg = np.sum(-v*b.conj()*good,axis=1)
        total += avg/(abs(avg)+1e-14)
    z = ndimage.gaussian_filter1d(total,1.3)
    return (z/(abs(z)+0.75))[:,None]


def isolate(x, y, floors, start, number):
    v, b = spectrum(x), spectrum(y)
    p,q = power(v),power(b)
    f = np.fft.rfftfreq(N,1/RATE)[:,None].astype('f')
    t = start+np.arange(v.shape[1])*H/RATE
    # Positive after polarity reversal at the repeated high-band vocal lag.
    coherence = -smooth((v*b.conj()*floors[2].conj()).real)/np.sqrt(p*q)
    delta = db(p)-db(q)
    v_above, b_above = db(p)-floors[0],db(q)-floors[1]
    near = expit((delta-4.5+5.0*coherence)/2.4)
    # Favor close vocal harmonics and protect consonants during voiced syllables.
    score = v_above + 12*near + 5.5*coherence
    active = np.max(score[15:115],axis=0)
    present = ndimage.gaussian_filter1d(ndimage.maximum_filter1d(expit((active-27)/2.8),11),3)
    vmask = expit((score-19+3*present)/3.0) * (0.055+0.945*present)
    vmask *= 0.33+0.67*np.maximum(near,expit((v_above-21)/3))
    # Preserve the bridge mic's fundamentals and let the upper partials fall away.
    bmask = expit((b_above-11-4*near)/3.0)
    tone = 1/(1+(f/305)**3)
    bmask *= tone+(1-tone)*0.27*(1-near)
    if number in (5,7,9):
        # Exposed ballads. Suppress softer, spatially unrelated conversation.
        strength = ndimage.gaussian_filter1d(ndimage.maximum_filter1d(active,9),3)
        vmask *= (0.18+0.82*expit((strength-31)/2.3))
        vmask *= 0.18+0.82*expit((score-17)/2.5)
        bmask *= 0.32+0.68/(1+(f/290)**4)
    # No lead in these pickups. Close the strap mic and keep the bridge low end.
    pickup_end = {3:538.6,5:1053.36,7:1540.17,8:1817.30,9:2132.42}.get(number)
    if pickup_end:
        open_v = np.clip((t-pickup_end+0.38)/0.38,0,1).astype('f')
        vmask *= 0.006+0.994*open_v
        bmask *= open_v+(1-open_v)*(0.05+0.95/(1+(f/210)**5))
    if number == 3:
        # Crowd response overlaps the tail of the sustained final vowel.
        vmask *= 1-np.clip((t-688.50)/0.98,0,0.98).astype('f')
    if number == 1:
        # Retain momentary percussive string knocks in the otherwise exposed intro.
        attack = np.max(b_above[64:320],axis=0)
        knock = ndimage.gaussian_filter1d(expit((attack-25)/1.8),1)
        vmask *= np.maximum(np.clip((t-173.42)*5,0.008,1),0.3*knock).astype('f')
        bmask[:,t<173.55] *= (0.13+0.87/(1+(f/300)**4))
    if number == 8:
        vmask[:,(t>1871.6)&(t<1886.1)] *= 0.05
        bmask[:,(t>1871.6)&(t<1886.1)] *= 1/(1+(f/320)**3)
    if number == 6:
        solo = np.clip(np.minimum(t-1392.55,1425.8-t)*2,0,1).astype('f')
        bmask = np.maximum(bmask,solo*expit((b_above-7)/3)*0.92)
        vmask *= 1-0.60*solo
    def synth(z,mask):
        mask = ndimage.gaussian_filter(mask,(1.05,1.6))
        return signal.istft(z*(0.004+0.996*mask),RATE,nperseg=N,noverlap=N-H)[1][:len(x)]
    return synth(v,vmask),-synth(b,bmask)


def process(start,end,number,floors):
    length = round((end-start)*RATE)
    result = np.empty((length,2),dtype='f')
    # Fixed STFT grid and overlapping context prevent seams at chunk boundaries.
    chunk,pad = H*1200,H*40
    for i in range(0,length,chunk):
        n = min(chunk,length-i)
        a = start+(i-pad)/RATE
        inputs = [read(p,a,n+2*pad) for p in MICS]
        pair = isolate(*inputs,floors,a,number)
        result[i:i+n] = np.stack([s[pad:pad+n] for s in pair],axis=1)
    if number == 8:
        # Keep the sustained opening note, crossfade to just before the bass returns.
        a,b,k = [round(s*RATE) for s in (1871.80-start,1883.18-start,0.22)]
        w = np.linspace(0,np.pi/2,k,dtype='f')[:,None]
        result[a:a+k] = result[a:a+k]*np.cos(w)+result[b:b+k]*np.sin(w)
        result = np.concatenate((result[:a+k],result[b+k:]))
    result[:4800] *= np.linspace(0,1,4800)[:,None]
    n = round((0.55 if number in (2,4,6) else 0.95)*RATE)
    result[-n:] *= np.linspace(1,0,n)[:,None]**1.5
    return result


def premix(pair,number,temp):
    src = temp/'pair.wav'
    mix = temp/'mix.wav'
    wavfile.write(src,RATE,pair)
    bass = [-4,-5,-4,-5,-6,-3,-5,-5,-5][number-1]
    graph = (
        '[0:a]channelsplit=channel_layout=stereo[v][b];'
        '[v]highpass=f=102,equalizer=f=270:t=q:w=1:g=1,'
        'equalizer=f=2700:t=q:w=1.3:g=-1.4,highshelf=f=6400:g=2,'
        'acompressor=threshold=0.105:ratio=2.6:attack=10:release=145:makeup=1.5,'
        'pan=mono|c0=c0[voice];'
        '[b]highpass=f=36,lowpass=f=4500,equalizer=f=82:t=q:w=1:g=-1.5,'
        'equalizer=f=195:t=q:w=1:g=1.6,'
        'acompressor=threshold=0.15:ratio=2.8:attack=17:release=165,'
        f'volume={bass}dB,pan=mono|c0=c0[bridge];'
        '[voice][bridge]amix=inputs=2:normalize=0[out]')
    ff('-i',src,'-filter_complex',graph,'-map','[out]','-c:a','pcm_f32le',mix)
    return mix


def master(row,number,floors,temp):
    start,end = row['a']/RATE,ENDS[number-1]
    pair = process(start,end,number,floors)
    mix = premix(pair,number,temp)
    gain = -16-stats(mix)[0]
    meta = ['-metadata','album='+ALBUM+' (Studio Edition)','-metadata','artist='+ARTIST,
            '-metadata','title='+row['title'],'-metadata','track='+str(number)+'/9',
            '-metadata','date=2026','-metadata','genre=Holiday']
    wav = DEST/'wav'/(row['name']+'.wav')
    mp3 = DEST/'listen'/(row['name']+'.mp3')
    ff('-i',mix,'-af',f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.78:attack=5:release=90:level=0:latency=1,aresample=48000',
       *meta,'-c:a','pcm_s24le',wav)
    ff('-i',wav,'-i',COVER_JPEG,'-map','0:a','-map','1:v','-c:v','copy',
       '-disposition:v','attached_pic','-metadata:s:v','comment=Cover (front)',
       '-id3v2_version','3',*meta,'-c:a','libmp3lame','-b:a','192k',mp3)
    with wave.open(str(wav)) as w:
        if w.getparams()[:4] != (1,3,RATE,len(pair)):
            raise ValueError(w.getparams())
    result = [row['number'],start,end,len(pair)/RATE,*stats(wav),*stats(mp3)]
    print(*result,flush=True)
    return result


def main():
    for d in ['wav','listen']:
        (DEST/d).mkdir(parents=True,exist_ok=True)
    floors = [room(p) for p in MICS]+[signature()]
    rows = tracks()
    with tempfile.TemporaryDirectory(dir=DEST) as tmp, (DEST/'levels.csv').open('w') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['track','source_start','source_end','seconds','wav_LUFS','wav_LRA_LU',
                         'wav_dBTP','mp3_LUFS','mp3_LRA_LU','mp3_dBTP'])
        for number,row in enumerate(rows,1):
            writer.writerow(master(row,number,floors,Path(tmp)))
            f.flush()
    (DEST/'Play.m3u8').write_text('#EXTM3U\n'+''.join(
        f"listen/{r['name']}.mp3\n" for r in rows))


if __name__ == '__main__':
    try:
        main()
    except subprocess.CalledProcessError as e:
        raise SystemExit(e.stderr)
