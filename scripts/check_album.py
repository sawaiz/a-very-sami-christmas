"""Verify every public song against its edit window, expected tags and bass guide."""
import json
import subprocess
from mutagen.id3 import ID3
from mutagen.wave import WAVE
from render import ROOT, OUT, tracks, ALBUM, ARTIST
from tag_live import DATE, VENUE, COVER_JPEG

D = ROOT/'docs/album'
COVER = COVER_JPEG.read_bytes()


def check_cover(tags):
    pictures = tags.getall('APIC')
    assert len(pictures)==1 and pictures[0].type==3 and pictures[0].data==COVER


def check_tags(tags, album, row):
    expected = dict(TIT2=row['title'], TALB=album, TPE1=ARTIST, TPE2=ARTIST,
                    TDRC=DATE, TRCK=f"{int(row['number'])}/9", TPOS='1/1', TCON='Holiday')
    for key,value in expected.items():
        assert str(tags[key])==value, (key,value)
    assert str(tags['TXXX:VENUE'])==VENUE
    check_cover(tags)
    assert (['banjo','Anna'] in tags['TMCL'].people)==(row['number']=='06')


def check():
    data=json.loads((D/'tracks.json').read_text())
    guide=json.loads((D/'guide.json').read_text())
    sections=(D/'lines.txt').read_text().strip().split('#')[1:]
    assert len(data)==len(guide)==len(sections)==len(tracks())==9
    assert len(list(D.glob('*.mp3')))==45
    for song,row,extra,section in zip(data,tracks(),guide,sections):
        song.update(extra)
        number,*lines=section.strip().splitlines()
        assert number==song['id'] and song['remix']['duration']==song['studio']['duration']
        assert abs(len(song['pitch'])/50-song['remix']['duration']-(11.38 if number=='08' else 0))<.03
        assert all(p==0 or 480<=p<=760 for p in song['pitch']) and any(song['pitch'])
        assert -16.5<=song['remix']['lufs']<=-15.5 and song['remix']['peak']<=-1
        times=[float(line.split(' ',1)[0]) for line in lines]
        assert times[0]==0 and times==sorted(set(times)) and times[-1]<song['live']['duration']
        assert all(line.partition(' ')[2].strip() for line in lines)
        if number=='08':
            assert not any(song['pitch'][2960:3529])
            assert 59.2 in times and 70.58 in times
        stems=OUT/'studio-ii/stems'
        if stems.is_dir():
            for kind in ('vocal','bass'):
                source=stems/(number+'-'+kind+'.wav')
                fmt=subprocess.check_output(['ffprobe','-v','error','-show_entries',
                      'stream=codec_name,sample_rate,channels,duration','-of','json',source])
                stream=json.loads(fmt)['streams'][0]
                assert stream['codec_name']=='pcm_f32le' and stream['sample_rate']=='48000'
                assert stream['channels']==1 and abs(float(stream['duration'])-song['remix']['duration'])<.001
        assert song['id']==row['number'] and song['title']==row['title']
        for key in ('live','studio','remix','voice','bass'):
            audio=D/(song['id']+'-'+key+'.mp3')
            info=song[key]
            duration=subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration',
                                              '-of','csv=p=0',audio])
            assert abs(float(duration)-info['duration'])<.1, audio
            assert len(info['wave'])==580 and len(info['bands'])==8
            if key in ('live','studio','remix'):
                album=ALBUM+{'live':' (Live)','studio':' (Studio Edition)','remix':' (Studio II)'}[key]
                check_tags(ID3(audio),album,row)
                base=OUT/{'live':'','studio':'studio','remix':'studio-ii'}[key]
                if (base/'wav').is_dir():
                    assert audio.read_bytes()==(base/'listen'/(row['name']+'.mp3')).read_bytes()
                    check_tags(WAVE(base/'wav'/(row['name']+'.wav')).tags,album,row)
            else:
                check_cover(ID3(audio))
        prev=-1
        for t,length,m,s,step,finger in song['notes']:
            assert prev<t<song['live']['duration'] and length>0
            assert m==[28,33,38,43][s]+step and 0<=step<=8
            assert finger in (0,1,2,4) and (step==0)==(finger==0)
            prev=t
        print(row['number'],len(song['notes']),'estimated attacks,',len(times),'lines')


if __name__=='__main__':
    check()
