"""Stage only the approved song windows and sleeve for GitHub Pages."""
import shutil
from tag_live import COVER_JPEG
from render import ROOT, OUT, RATE, tracks, ff

WEB = ROOT/'docs/album'


def main():
    WEB.mkdir(exist_ok=True,parents=True)
    for r in tracks():
        for key,d in [('live',OUT),('studio',OUT/'studio')]:
            shutil.copyfile(d/'listen'/(r['name']+'.mp3'),WEB/(r['number']+'-'+key+'.mp3'))
        for key,src in [('voice','TX01-vocal.wav'),('bass','TX02-bass.wav')]:
            ff('-ss',str(r['a']/RATE),'-t',str((r['b']-r['a'])/RATE),
               '-i',OUT/'daw'/src,'-i',COVER_JPEG,'-map','0:a','-map','1:v',
               '-c:v','copy','-disposition:v','attached_pic','-metadata:s:v','comment=Cover (front)',
               '-map_metadata','-1','-af','volume=-4dB,afade=t=in:d=0.025,'
               f"afade=t=out:st={(r['b']-r['a'])/RATE-1.6}:d=1.6",
               '-c:a','libmp3lame','-b:a','112k',WEB/(r['number']+'-'+key+'.mp3'))
        print('Staged',r['number'],flush=True)


if __name__ == '__main__':
    main()
