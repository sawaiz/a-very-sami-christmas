"""Tag existing live WAVs and MP3s without changing audio, then package the MP3s."""
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

from mutagen.id3 import (ID3, APIC, TIT2, TPE1, TPE2, TALB, TRCK, TPOS, TDRC,
                         TCON, TXXX, COMM, TMCL)
from mutagen.wave import WAVE
from render import ALBUM, ARTIST, OUT, ROOT, ff, tracks

LIVE = ALBUM+' (Live)'
VENUE = 'Nacktkatze 39, Berlin, Germany'
DATE = '2026-12-19'


def digest(path):
    # Hash the original compressed frames or PCM packets, excluding tag chunks.
    return subprocess.check_output(['ffmpeg','-v','error','-i',path,'-map','0:a:0',
                                    '-c:a','copy','-f','hash','-hash','sha256','-'])


def tag(path,row,cover,tmp,album=LIVE):
    wav = path.suffix=='.wav'
    n = int(row['number'])
    credit = [['vocals',ARTIST],['upright bass',ARTIST]]
    note = f'Recorded at {VENUE} on {DATE}. Samantha Bank on vocals and upright bass.'
    if n==6:
        credit.append(['banjo','Anna'])
        note += ' Anna on banjo.'
    if n==9:
        note += ' Parody lyrics by Samantha Bank.'
    dest = tmp/path.name
    if wav:
        info = dict(artist=ARTIST,album=album,title=row['title'],track=f'{n}/9',
                    genre='Holiday',date=DATE,comment=note)
        args = [v for k,s in info.items() for v in ('-metadata',k+'='+s)]
        ff('-i',path,'-map','0:a:0','-c:a','copy','-map_metadata','-1',*args,dest)
        audio = WAVE(dest)
        audio.add_tags()
        tags = audio.tags
    else:
        shutil.copyfile(path,dest)
        tags = ID3(dest)
    for frame,value in [(TIT2,row['title']),(TPE1,ARTIST),(TPE2,ARTIST),(TALB,album),
                        (TRCK,f'{n}/9'),(TPOS,'1/1'),(TDRC,DATE),(TCON,'Holiday')]:
        tags.add(frame(encoding=3,text=[value]))
    tags.delall('TMCL')
    tags.add(TMCL(encoding=3,people=credit))
    tags.add(TXXX(encoding=3,desc='VENUE',text=[VENUE]))
    tags.add(COMM(encoding=3,lang='eng',desc='',text=[note]))
    tags.delall('APIC')
    tags.add(APIC(encoding=3,mime='image/jpeg',type=3,desc='Front cover',data=cover))
    if wav:
        audio.save()
    else:
        tags.save(dest)
    check = WAVE(dest).tags if wav else ID3(dest)
    if (str(check['TALB'])!=album or str(check['TDRC'])!=DATE or
            check.getall('APIC')[0].data!=cover or digest(dest)!=digest(path)):
        raise ValueError(f'Could not verify {path}')
    dest.replace(path)
    print('Tagged and verified',path.name,flush=True)


def main():
    rows = tracks()
    with tempfile.TemporaryDirectory(dir=OUT) as directory:
        tmp = Path(directory)
        ff('-i',ROOT/'artwork/cover.png','-frames:v','1','-q:v','3',tmp/'cover.jpg')
        cover = (tmp/'cover.jpg').read_bytes()
        for row in rows:
            for folder,ext in [('wav','.wav'),('listen','.mp3')]:
                tag(OUT/folder/(row['name']+ext),row,cover,tmp)
        package(rows,tmp,OUT,LIVE)


def package(rows,tmp,folder,album):
    name = f'{ARTIST} - {album}'
    archive = folder/(name+'.zip')
    with zipfile.ZipFile(tmp/archive.name,'w') as z:
        for r in rows:
            rel = 'listen/'+r['name']+'.mp3'
            z.write(folder/rel,name+'/'+rel)
        z.write(folder/'Play.m3u8',name+'/Play.m3u8')
        z.write(ROOT/'artwork/cover.png',name+'/cover.png')
    with zipfile.ZipFile(tmp/archive.name) as z:
        if z.testzip() is not None:
            raise ValueError('Live archive verification failed')
    (tmp/archive.name).replace(archive)
def studio():
    rows = tracks()
    folder = OUT/'studio'
    album = ALBUM+' (Studio Edition)'
    with tempfile.TemporaryDirectory(dir=folder) as directory:
        tmp = Path(directory)
        ff('-i',ROOT/'artwork/cover.png','-frames:v','1','-q:v','3',tmp/'cover.jpg')
        cover = (tmp/'cover.jpg').read_bytes()
        for row in rows:
            for sub,ext in [('wav','.wav'),('listen','.mp3')]:
                tag(folder/sub/(row['name']+ext),row,cover,tmp,album)
        package(rows,tmp,folder,album)


if __name__ == '__main__':
    main()
    studio()
