# The interactive album

[Listen on GitHub Pages](https://sawaizsyed.com/a-very-sami-christmas/) · [Live sessions](README.md) · [Studio notes](studio.md)

Select any of nine performances, then switch between **Live**, **Studio**, **Voice mic** and **Bass mic**. The first two buttons play finished mixes. The last two play the individual microphone perspectives, including the spill from the room and other instruments. The strap and bridge recordings have 4 dB of attenuation and short edge fades for playback. They follow the longer live timeline.

The waveform is a seek bar. Click or drag it to move through a recording. The speed control cycles through 1×, 0.75×, 0.5× and 1.25×. Use the repeat button to stay on one song. With focus outside buttons, links and the slider, Space toggles playback and the left and right cursor keys move five seconds. The track list follows the selected recording.

## Interpreting the diagram

The bridge mic provides 3,116 estimated attacks across the nine live windows. During playback the dot shows where to stop the string, while a pulse near the bridge marks the estimated pluck. A hollow circle represents an open string. The strip beneath the instrument gives nearby notes at sounding pitch. Select one to hear that passage. The first note and upcoming notes during gaps are previews.

The [analysis script](../scripts/analyze_bass.py) resamples the aligned TX02 cut to 2,400 Hz, analyzes 160 ms windows every 20 ms and detects positive spectral changes in the bass range. It scores candidate pitches between E1 and D3 against up to six harmonics. A pitch gets more weight when the measured peaks stand out above their neighbors. This helps when the second harmonic is stronger than the fundamental. The detector merges some closely spaced repetitions and estimates approximate sustain from energy.

The display uses standard tuning E1, A1, D2, G2. It picks the highest open string at or below the note to keep the stop near the nut. The first three semitones use fingers 1, 2 and 4, then the hand shifts for higher notes. The guides are schematic. Positions use equal-tempered spacing stretched to fit the visible neck. The bass has no frets.

**Limits.** Many notes can be played in multiple places. The string and finger are suggestions. The pulse estimates timing only, with no attempt to identify a right-hand finger. The short phone clip cannot establish exact technique throughout the show. Voice leakage, knocks, room resonances, slides and ringing strings can cause octave errors, false attacks and missed notes. Use the solo bass mic and slower speeds to check a passage by ear.

## Comparing the recordings

The player maps studio time back to live time before switching sources. Track 08 places the 220 ms crossfade at 59.20 seconds on the studio timeline. After that point add 11.38 seconds to get live time. A live position inside the removed break goes to the splice. If a studio fade has removed the requested tail, the player selects the last 1.6 seconds instead. Each new stream can take a moment to load.

The waveform uses 580 evenly spaced blocks of mean-square energy with a display curve. For the mix chart, Welch averaging uses 8,192-sample blocks and integrates power in eight frequency bands from 35 Hz to 11.2 kHz. Each label is the lower band edge in Hz. Hover for both measurements. The figures under the chart come from the WAV loudness reports. The analysis reflects the different edits and overall gains as well as filtering. A band difference alone cannot isolate audience noise.

## Rebuild

A public checkout already contains everything needed to run the player. From the repository root, serve the directory over HTTP and open http://127.0.0.1:8417/ in a browser.

```sh
python3 -m http.server 8417 --bind 127.0.0.1 --directory docs
```

GitHub Pages publishes the **master** branch's **/docs** directory using the account's existing domain. The page uses relative paths and requires no build service. Changes to the website and audio become public after a push and Pages build. Keep raw recordings and session exports outside this directory.

For an audio rebuild use the original source tree and cover, Python 3.11+, FFmpeg and ffprobe. Use the environment from the [project setup](../README.md). Run the render and studio scripts only when regenerating those mixes. The following sequence also regenerates the full session.

```sh
.venv/bin/python -m pip install numpy scipy mutagen
.venv/bin/python scripts/render.py
.venv/bin/python scripts/check.py
.venv/bin/python scripts/studio.py
.venv/bin/python scripts/studio_check.py
.venv/bin/python scripts/tag_live.py
.venv/bin/python scripts/web_audio.py
.venv/bin/python scripts/analyze_bass.py
.venv/bin/python scripts/check_album.py
```

The tagging pass writes front-cover ID3 artwork, track title and number, disc number, edition, artist, album artist, concert date, venue, genre, musician credits and notes to both WAV and MP3 editions. WAV also includes common RIFF fields for players that ignore ID3. Some WAV readers do not display embedded images. The tagger compares the audio packet hashes before replacing files and rebuilds both MP3 ZIPs. The studio and live packages contain their own playlist and PNG. Track 06 credits Anna on banjo based on the introduction. No surname was supplied. Track 09 credits Samantha's parody lyrics.

The web preparation script copies both sets of tagged MP3s and exports only the matching song windows from the individual microphones. The final checker verifies file counts, durations, tags, covers and playable note positions. It can also run on a public checkout with the dependencies above. Without the private exports it skips local WAV and copy comparisons.
