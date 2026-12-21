"""Replace only front artwork in the finished editions, without rendering audio."""
import shutil
import tempfile
from pathlib import Path
from mutagen.id3 import APIC, ID3
from mutagen.wave import WAVE
from render import ROOT, OUT, ALBUM, tracks
from tag_live import digest, package

WEB = ROOT/'docs/album'
JPG = WEB/'cover.jpg'
EDITIONS = [('live',OUT,'Live'), ('studio',OUT/'studio','Studio Edition'),
            ('remix',OUT/'studio-ii','Studio II')]


def apply_cover(path,tmp):
    cover = JPG.read_bytes()
    target = tmp/path.name
    shutil.copyfile(path,target)
    wav = path.suffix=='.wav'
    file = WAVE(target) if wav else ID3(target)
    tags = file.tags if wav else file
    if tags is None:
        file.add_tags()
        tags = file.tags
    if len(tags.getall('APIC'))==1 and tags.getall('APIC')[0].data==cover:
        return
    tags.delall('APIC')
    tags.add(APIC(encoding=3,mime='image/jpeg',type=3,desc='Front cover',data=cover))
    if wav:
        file.save()
    else:
        file.save(target)
    check = WAVE(target).tags if wav else ID3(target)
    if check.getall('APIC')[0].data!=cover or digest(path)!=digest(target):
        raise ValueError(f'Artwork or audio mismatch in {path}')
    target.replace(path)
    print('Verified audio and cover',path.relative_to(ROOT),flush=True)


def main():
    rows = tracks()
    with tempfile.TemporaryDirectory(dir=ROOT) as folder:
        tmp = Path(folder)
        for key,base,edition in EDITIONS:
            for row in rows:
                web = WEB/(row['number']+'-'+key+'.mp3')
                if (base/'listen').is_dir():
                    mp3 = base/'listen'/(row['name']+'.mp3')
                    if digest(mp3)!=digest(web):
                        raise ValueError(f'Different mixes at {web} and {mp3}')
                    apply_cover(mp3,tmp)
                    shutil.copyfile(mp3,web)
                    apply_cover(base/'wav'/(row['name']+'.wav'),tmp)
                else:
                    apply_cover(web,tmp)
            if (base/'listen').is_dir():
                package(rows,tmp,base,f'{ALBUM} ({edition})')
        for row in rows:
            for mic in ('voice','bass'):
                apply_cover(WEB/(row['number']+'-'+mic+'.mp3'),tmp)
        comparison = OUT/'studio/Live then Studio.mp3'
        if comparison.exists():
            apply_cover(comparison,tmp)


if __name__=='__main__':
    main()
