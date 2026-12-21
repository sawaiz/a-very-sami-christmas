"""Verify the studio edition and build a live/studio comparison with identical cues."""
import csv
import json
import subprocess
import tempfile
import wave
import zipfile
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile
from tag_live import COVER_JPEG
from studio import ALBUM, COVER, ARTIST, OUT, DEST, RATE, ENDS, ff, read, stats, tracks

# Times relative to the live track start. All precede the only internal splice.
CUES = [(1,24,16),(5,19,14),(6,66,12),(7,8,12)]
BAND = signal.butter(4,[600,4000],fs=RATE,btype='bandpass',output='sos')


def inspect(row,lev):
    name = row['name']
    wav = DEST/'wav'/(name+'.wav')
    mp3 = DEST/'listen'/(name+'.mp3')
    i = int(row['number'])
    frames = round(ENDS[i-1]*RATE)-row['a']-(round(11.38*RATE) if i==8 else 0)
    with wave.open(str(wav)) as w:
        assert w.getparams()[:4] == (1,3,RATE,frames)
    assert round(float(lev['seconds'])*RATE)==frames and lev['track']==row['number']
    for path,kind in [(wav,'wav'),(mp3,'mp3')]:
        measurements = stats(path)
        assert measurements == [float(lev[kind+'_'+k]) for k in ('LUFS','LRA_LU','dBTP')]
        assert abs(measurements[0]+16)<=0.6 and measurements[2]<=-1, (name, measurements)
    info = json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json',
                       '-show_format','-show_streams',mp3]))
    tags = info['format']['tags']
    assert tags['artist']==ARTIST and tags['title']==row['title'] and tags['track']==f'{i}/9'
    assert any(s['disposition']['attached_pic'] and s['width']==s['height']==1500
               for s in info['streams'])
    assert abs(float(info['format']['duration'])-frames/RATE)<0.1
    print('Checked', name,flush=True)


def comparison(rows):
    parts = []
    with (DEST/'comparison.csv').open('w') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['track','cue_s','length_s','live_at_s','studio_at_s',
                         'live_band_RMS_dBFS','studio_band_RMS_dBFS'])
        at = 0
        for i,start,duration in CUES:
            name = rows[i-1]['name']+'.wav'
            levels = []
            for root,gain in ((OUT,0),(DEST,-1)):
                x = read(root/'wav'/name,start,duration*RATE)*10**(gain/20)
                y = signal.sosfilt(BAND,x)
                levels.append(round(10*np.log10(np.mean(y**2)),2))
                ramp = np.linspace(0,1,RATE//12,dtype='f')
                x[:len(ramp)] *= ramp
                x[-len(ramp):] *= ramp[::-1]
                parts.extend([x,np.zeros(RATE//2,dtype='f')])
            writer.writerow([i,start,duration,at,at+duration+0.5,*levels])
            at += 2*duration+1
    with tempfile.TemporaryDirectory(dir=DEST) as tmp:
        path = Path(tmp)/'sequence.wav'
        wavfile.write(path,RATE,np.concatenate(parts))
        ff('-i',path,'-i',COVER_JPEG,'-map','0:a','-map','1:v','-c:v','copy',
           '-disposition:v','attached_pic','-metadata:s:v','comment=Cover (front)',
           '-c:a','libmp3lame','-b:a','192k',DEST/'Live then Studio.mp3')


def package(rows):
    name = f'{ARTIST} - {ALBUM} (Studio Edition)'
    dest = DEST/(name+'.zip')
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_STORED) as target:
        target.write(DEST/'Play.m3u8',name+'/Play.m3u8')
        for row in rows:
            rel = 'listen/'+row['name']+'.mp3'
            target.write(DEST/rel,name+'/'+rel)
        target.write(COVER,name+'/cover.png')
    with zipfile.ZipFile(dest) as archive:
        assert len(archive.namelist()) == len(rows)+2 and archive.testzip() is None


def main():
    rows = tracks()
    with (DEST/'levels.csv').open() as f:
        levels = list(csv.DictReader(f))
    assert len(rows)==len(levels)==9
    assert (DEST/'Play.m3u8').read_text().splitlines()[1:] == [
        'listen/'+r['name']+'.mp3' for r in rows]
    for row,lev in zip(rows,levels):
        inspect(row,lev)
    comparison(rows)
    package(rows)
    print('Total seconds',sum(float(r['seconds']) for r in levels))


if __name__ == '__main__':
    main()
