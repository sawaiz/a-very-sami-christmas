"""Verify every public song against its edit window, expected tags and bass guide."""
import json
import subprocess
from mutagen.id3 import ID3
from mutagen.wave import WAVE
from render import ROOT, OUT, tracks, ALBUM, ARTIST
from tag_live import DATE, VENUE

D = ROOT/'docs/album'


def check_tags(tags, album, row):
    expected = dict(TIT2=row['title'], TALB=album, TPE1=ARTIST, TPE2=ARTIST,
                    TDRC=DATE, TRCK=f"{int(row['number'])}/9", TPOS='1/1', TCON='Holiday')
    for key,value in expected.items():
        assert str(tags[key])==value, (key,value)
    assert str(tags['TXXX:VENUE'])==VENUE
    assert tags.getall('APIC')[0].type==3
    assert (['banjo','Anna'] in tags['TMCL'].people)==(row['number']=='06')


def check():
    data=json.loads((D/'tracks.json').read_text())
    assert len(data)==len(tracks())==9 and len(list(D.glob('*.mp3')))==36
    for song,row in zip(data,tracks()):
        assert song['id']==row['number'] and song['title']==row['title']
        for key in ('live','studio','voice','bass'):
            audio=D/(song['id']+'-'+key+'.mp3')
            info=song[key]
            duration=subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration',
                                              '-of','csv=p=0',audio])
            assert abs(float(duration)-info['duration'])<.1, audio
            assert len(info['wave'])==580 and len(info['bands'])==8
            if key in ('live','studio'):
                album=ALBUM+(' (Live)' if key=='live' else ' (Studio Edition)')
                check_tags(ID3(audio),album,row)
                base=OUT if key=='live' else OUT/'studio'
                if (base/'wav').is_dir():
                    assert audio.read_bytes()==(base/'listen'/(row['name']+'.mp3')).read_bytes()
                    check_tags(WAVE(base/'wav'/(row['name']+'.wav')).tags,album,row)
        prev=-1
        for t,length,m,s,step,finger in song['notes']:
            assert prev<t<song['live']['duration'] and length>0
            assert m==[28,33,38,43][s]+step and 0<=step<=8
            assert finger in (0,1,2,4) and (step==0)==(finger==0)
            prev=t
        print(row['number'],len(song['notes']),'estimated attacks')


if __name__=='__main__':
    check()
