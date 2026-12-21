# Studio II · Acoustic master

[Play the album](https://sawaizsyed.com/a-very-sami-christmas/) · [Loudness report](studio-ii-levels.csv) · [First studio edition](studio.md) · [Build guide](website.md#rebuild)

Select **Studio II** in the player. Compare the first sung phrase on track 01, the banjo break on 06, the long quiet spaces on 07 and the edit on 08. The Live, Studio and original mic buttons are still available. Switching keeps the corresponding musical position where the edits overlap.

## Session files

Run `.venv/bin/python scripts/studio_two.py` after the original studio and web renders. The script needs the aligned 48 kHz DAW pair, [photographic cover files](../artwork/README.md), edit list, studio playlist and the dependencies in the build guide. It also regenerates the vocal guide. To reanalyze existing stems alone, run `.venv/bin/python scripts/vocal_guide.py`.

| Local path inside `exports/studio-ii/` | Contents |
| --- | --- |
| `stems/NN-vocal.wav`, `stems/NN-bass.wav` | Matched mono 48 kHz float32 estimates after individual EQ and compression |
| `wav/` | Nine tagged 24-bit, 48 kHz mono masters |
| `listen/`, `Play.m3u8` | Nine 192 kb/s MP3s and relative playlist |
| `Samantha Bank - A Very Sami Christmas (Studio II).zip` | Playlist, MP3s and cover PNG |
| `levels.csv`, `guide.json` | Loudness results and input data for the pitch guide |

The website receives MP3s, the analysis and the lyric sheet. The floating-point stems and lossless masters stay local. For a DAW session, put both stems at time zero with centered pan. Start the vocal at unity, then set the bass fader using the table. The printed stems precede these faders, master EQ and limiting.

| Track | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Bass gain in dB | −4 | −5 | −4 | −5 | −6 | −3 | −5 | −5 | −5 |

## Separation and balance

1. Reuse the [first isolation pass](../scripts/studio.py) on the aligned strap and bridge recordings. The same fades and the 11.38-second cut on 08 preserve the Studio timeline.
2. Estimate periodic vocal energy every 20 ms. In overlapping spectral windows, reduce matching vocal harmonics in the bridge signal, with less attenuation below 145 Hz. Reduce bass spill in the strap signal while retaining consonants. Open the bridge channel for Anna’s banjo on 06.
3. Filter the vocal below 122 Hz, add 1.5 dB at 310 Hz and a 2.3 dB high shelf at 5.7 kHz. Filter bass below 35 Hz, subtract 1 dB at 83 Hz and add 2 dB at 205 Hz. Control the two levels separately before summing.
4. Apply gentle EQ to the sum. A −1.5 dB shelf at 76 Hz tames deep resonance. A +0.85 dB bell at 212 Hz brings out the body of the bass. A −0.9 dB bell at 880 Hz eases the midrange and a +0.65 dB shelf at 7.2 kHz adds air. RMS compression uses a 1.35 to 1 ratio, 36 ms attack and 230 ms release.
5. Measure the sum, adjust gain toward −16 LUFS integrated per track and catch peaks at 192 kHz before returning to 48 kHz. Recheck both the tagged WAV and decoded MP3. The WAVs measure −16.1 to −16.0 LUFS, with loudness ranges from 3.3 to 7.5 LU. Peak levels stay at or below −2.3 dBTP on WAV and −2.2 dBTP on MP3.

Both microphones hear the room. Strong isolation can thin quiet consonants or soften the upper harmonics of the instrument. Conversation is still audible in some gaps, particularly under the banjo. The bass stem includes the banjo during the solo. These techniques cannot reconstruct clipped peaks or remove every overlapping voice. The performance retains its original timing and tuning.
