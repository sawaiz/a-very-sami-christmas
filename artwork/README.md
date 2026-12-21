# A Very Sami Christmas · Photographic sleeve

<img src="cover.png" width="480" alt="Samantha Bank singing into a microphone and playing upright bass under teal and red stage lights">

Samantha is singing with her eyes closed in the concert photograph `IMG_4231.HEIC`. The vertical crop keeps the fingering hand, plucking hand and bridge in view. The green light behind her and the red wood of the bass set the palette. The title sits on a deep teal fade beside the photograph. The original HEIC stays local.

## Files and layout

* [2100 × 2100 PNG](cover.png) for the repository and all three album ZIPs.
* [1500 × 1500 JPEG](../docs/album/cover.jpg) for the web player, sharing previews, icons, media controls, MP3s and tagged WAV masters.

The [layout script](../scripts/cover.sh) converts the photograph from Display P3 to sRGB, crops it, adjusts brightness and saturation, and adds a teal gradient, brush lettering, gold stars and the artist credit. It strips camera metadata from both outputs. The source photograph is unchanged.

## Refreshing the artwork

To recreate the two cover files from the original, use macOS with ImageMagick 7, HEIC support, the system sRGB profile and the Brush Script and Arial Bold fonts. Run from the repository root.

```sh
bash scripts/cover.sh
```

The published image files are sufficient for tagging. With FFmpeg, ffprobe and the project's Python environment installed, use the following commands to update existing releases without rerendering audio.

```sh
.venv/bin/python scripts/refresh_covers.py
.venv/bin/python scripts/check_album.py
```

The refresh script checks audio packet hashes while replacing ID3 front covers. With the local exports available, it updates the Live, Studio and Studio II WAVs, listening copies, ZIPs and the comparison MP3. It also updates the public editions and both microphone streams. The checker compares each embedded picture with the website JPEG. The original DJI recordings, aligned DAW tracks and working stems stay untouched.
