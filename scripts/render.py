"""Rebuild the DAW pair and listening copies from the six verified DJI WAVs."""
import csv
import hashlib
import re
import subprocess
import tempfile
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'exports'
RATE = 48000
OFFSET = 279537  # TX02 samples before TX01 zero, chosen for vocal spill
ALBUM = 'A Very Sami Christmas'
ARTIST = 'Samantha Bank'


def seconds(time):
    m, s = time.split(':')
    return int(m) * 60 + float(s)


def tracks():
    with (ROOT / 'tracks.csv').open() as f:
        rows = list(csv.DictReader(f))
    previous = 0
    for i, row in enumerate(rows, 1):
        a, b = [round(seconds(row[k]) * RATE) for k in ('start', 'end')]
        if not (previous <= a < b <= 112628063 - OFFSET and b-a >= 3*RATE):
            raise ValueError(f'Invalid region {row}')
        if row['number'] != f'{i:02}':
            raise ValueError('Track numbers must be sequential')
        previous = b
        row.update(a=a, b=b, name=row['number']+' - '+row['title'].replace(' / ', ' + '))
    return rows


def sources():
    files = {}
    for line in (ROOT / 'docs/sources.sha256').read_text().splitlines():
        digest, rel = line.split('  ', 1)
        p = ROOT / rel
        with p.open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
                raise ValueError(f'Original changed: {rel}')
        files[p.name[:11]] = p
    return files


def assemble(dest, files, skip, length):
    """Copy complete PCM frames. Only the end of the shorter channel gets zeros."""
    written = 0
    with wave.open(str(dest), 'wb') as out:
        out.setparams((1, 3, RATE, 0, 'NONE', 'not compressed'))
        for p in files:
            with wave.open(str(p)) as src:
                if src.getparams()[:3] != (1, 3, RATE):
                    raise ValueError(p)
                src.setpos(skip)
                skip = 0
                while data := src.readframes(10*RATE):
                    out.writeframesraw(data)
                    written += len(data)//3
        if written > length:
            raise ValueError('Unexpected length')
        out.writeframesraw(bytes((length-written)*3))


def ff(*args):
    return subprocess.run(['ffmpeg','-hide_banner','-nostdin','-nostats','-y',*args],
                          stderr=subprocess.PIPE, text=True, check=True).stderr


def stats(path):
    log = ff('-i', path, '-af', 'ebur128=peak=true:framelog=verbose','-f','null','-')
    return [float(re.findall(k+r':\s+([-\d.]+)', log)[-1]) for k in ('I','LRA','Peak')]


def mix(row, vocal, bass, temp):
    a, b = row['a'], row['b']
    dur = (b-a)/RATE
    meta = ['-metadata','album='+ALBUM,'-metadata','artist='+ARTIST,
            '-metadata','title='+row['title'],'-metadata','track='+row['number']]
    wav = OUT/'wav'/(row['name']+'.wav')
    mp3 = OUT/'listen'/(row['name']+'.mp3')
    # Soften the cough break without moving the downbeat or inserting silence.
    ride = ''
    if row['number'] == '08':
        ride = (f",volume='1-0.78*clip(min((t+{a/RATE}-1873.6)/0.28,"
                f"(1883.4-t-{a/RATE})/0.32),0,1)':eval=frame")
    graph = (
        '[0:a]highpass=f=125,equalizer=f=320:t=q:w=1:g=-1.5,'
        'acompressor=threshold=0.16:ratio=2.2:attack=15:release=160'
        +ride+'[v];'
        '[1:a]highpass=f=34,lowpass=f=1100,'
        'acompressor=threshold=0.18:ratio=2.5:attack=24:release=175,'
        f"volume={float(row['bass_db'])}dB,volume=-1[b];"
        '[v][b]amix=inputs=2:normalize=0,afade=t=in:d=0.16,'
        f'afade=t=out:st={dur-2}:d=2[out]')
    ff('-ss', str(a/RATE), '-t', str(dur), '-i',vocal,
       '-ss', str(a/RATE), '-t', str(dur), '-i',bass,
       '-filter_complex',graph,'-map','[out]','-c:a','pcm_f32le',temp)
    gain = -17 - stats(temp)[0]
    ff('-i',temp,'-af',f'volume={gain:.2f}dB,alimiter=limit=0.79:attack=5:release=90:level=0:latency=1',
       *meta,'-c:a','pcm_s24le',wav)
    with wave.open(str(wav)) as w:
        if w.getparams()[:4] != (1,3,RATE,b-a):
            raise ValueError(f'Unexpected format or duration: {w.getparams()}')
    ff('-i',wav,*meta,'-c:a','libmp3lame','-b:a','192k',mp3)
    result = [row['number'],f'{dur:.3f}',*stats(wav),*stats(mp3)]
    print(*result,flush=True)
    return result


def main():
    files, rows = sources(), tracks()
    for folder in ('daw','wav','listen'):
        (OUT/folder).mkdir(parents=True,exist_ok=True)
    v, b = OUT/'daw/TX01-vocal.wav', OUT/'daw/TX02-bass.wav'
    assemble(v,[files['TX01_MIC003'],files['TX01_MIC004']],0,114676483)
    assemble(b,[files['TX02_MIC001'],files['TX02_MIC002']],OFFSET,114676483)
    (OUT/'daw/regions.txt').write_text(''.join(
        f"{r['a']/RATE:.6f}\t{r['b']/RATE:.6f}\t{r['name']}\n" for r in rows))
    with tempfile.TemporaryDirectory(dir=OUT) as tmp, (OUT/'levels.csv').open('w') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['track','seconds','wav_LUFS','wav_LRA_LU','wav_dBTP',
                         'mp3_LUFS','mp3_LRA_LU','mp3_dBTP'])
        for row in rows:
            writer.writerow(mix(row,v,b,Path(tmp)/'mix.wav'))
    (OUT/'Play.m3u8').write_text('#EXTM3U\n'+''.join(
        f"listen/{r['name']}.mp3\n" for r in rows))


if __name__ == '__main__':
    try:
        main()
    except subprocess.CalledProcessError as e:
        raise SystemExit(e.stderr)
