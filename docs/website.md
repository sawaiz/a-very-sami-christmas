# The interactive album

[Listen on GitHub Pages](https://sawaizsyed.com/a-very-sami-christmas/) · [Live sessions](README.md) · [Studio notes](studio.md)

Select any of nine performances, then switch between **Live**, **Studio**, **[Studio II](studio-ii.md)**, **Voice mic** and **Bass mic**. The first three buttons play finished mixes. The last two play the individual microphone perspectives, including the spill from the room and other instruments. The strap and bridge recordings have 4 dB of attenuation and short edge fades for playback. They follow the longer live timeline.

The waveform is a seek bar. Click or drag it to move through a recording. The speed control cycles through 1×, 0.75×, 0.5× and 1.25×. Use the repeat button to stay on one song. With focus outside buttons, links and the slider, Space toggles playback and the left and right cursor keys move five seconds. The track list follows the selected recording.

## Score and lyrics

The two staves scroll past a fixed red cursor. The treble staff follows the vocal melody. The bass staff uses double bass notation, written one octave higher than the sound. The fingerboard below labels the sounding pitch. Time runs in seconds. Horizontal strokes give estimated duration, so the spacing follows rubato, held notes and spoken pauses. This is a listening guide with proportional notation. It does not assign a meter, key signature, beat values or bar lines.

Tap the score to move within the visible window. Select the current lyric to restart it or use the arrows to change lines. **All lyrics** shows time-stamped buttons that follow playback. **Loop line** repeats the current passage up to the following cue at the selected speed. Seeking, changing tracks or switching versions clears the loop. The speed and play buttons in both sections control one audio element.

[lines.txt](album/lines.txt) contains 325 cues transcribed by ear from these performances. Each section starts with a two-digit track ID preceded by `#`. Each subsequent row begins with a time in live seconds followed by the words or a bracketed action. Start each track at zero and keep times increasing. The medley, spoken comments, explicit lyric changes and parody reflect this show. Some words and boundaries are uncertain. Cues are line-level. Edit this text file to correct them, then rerun the checker. If a spoken passage moves, adjust its exclusion in [score.js](score.js) too.

The [vocal tracker](../scripts/vocal_guide.py) analyzes the isolated vocal estimate using 70 ms windows every 20 ms. It combines autocorrelation with energy in the first four harmonics, then finds a continuous path through candidate pitches and silence. [guide.json](album/guide.json) stores MIDI pitches in tenths, with zero for unvoiced frames. The red contour shows estimated pitch, including slides and vibrato. The readout shows the nearest note and approximate frequency at original speed. The score groups stable pitches lasting at least 140 ms. Short syllables can disappear, repeated notes can merge and strong upper harmonics can produce octave jumps. Spoken, instrumental and cut passages have no intended lead line. Both guides refer to the same performance across all five recordings.

## Interpreting the diagram

The bridge mic provides 3,116 estimated attacks across the nine live windows. During playback the dot shows where to stop the string, while a pulse near the bridge marks the estimated pluck. A hollow circle represents an open string. The strip beneath the instrument gives nearby notes at sounding pitch. Select one to hear that passage. The first note and upcoming notes during gaps are previews.

The [analysis script](../scripts/analyze_bass.py) resamples the aligned TX02 cut to 2,400 Hz, analyzes 160 ms windows every 20 ms and detects positive spectral changes in the bass range. It scores candidate pitches between E1 and D3 against up to six harmonics. A pitch gets more weight when the measured peaks stand out above their neighbors. This helps when the second harmonic is stronger than the fundamental. The detector merges some closely spaced repetitions and estimates approximate sustain from energy.

The display uses standard tuning E1, A1, D2, G2. It picks the highest open string at or below the note to keep the stop near the nut. The first three semitones use fingers 1, 2 and 4, then the hand shifts for higher notes. The guides are schematic. Positions use equal-tempered spacing stretched to fit the visible neck. The bass has no frets.

**Limits.** Many notes can be played in multiple places. The string and finger are suggestions. The pulse estimates timing only, with no attempt to identify a right-hand finger. The short phone clip cannot establish exact technique throughout the show. Voice leakage, knocks, room resonances, slides and ringing strings can cause octave errors, false attacks and missed notes. Use the solo bass mic and slower speeds to check a passage by ear.

## Comparing the recordings

The player maps studio time back to live time before switching sources. Track 08 places the 220 ms crossfade at 59.20 seconds on the studio timeline. After that point add 11.38 seconds to get live time. A live position inside the removed break goes to the splice. If a studio fade has removed the requested tail, the player selects the last 1.6 seconds instead. Each new stream can take a moment to load.

When Studio II is selected the chart compares it with Live. Otherwise the chart compares Studio with Live. The waveform uses 580 evenly spaced blocks of mean-square energy with a display curve. For the mix chart, Welch averaging uses 8,192-sample blocks and integrates power in eight frequency bands from 35 Hz to 11.2 kHz. Each label is the lower band edge in Hz. Hover for both measurements. The figures under the chart come from the WAV loudness reports. The analysis reflects the different edits and overall gains as well as filtering. A band difference alone cannot isolate audience noise.

## Cover photograph

The [photographic sleeve](../artwork/README.md) uses IMG_4231 from the concert. The player, sharing card, icons and compatible system media controls use the same JPEG as the 45 public streams. To update just the cover, use the artwork refresh instructions. When changing the JPEG, increment the artwork, player script and audio query versions in `index.html` and `player.js` so clients fetch the new files.

## Rebuild

A public checkout already contains everything needed to run the player. From the repository root, serve the directory over HTTP and open http://127.0.0.1:8417/ in a browser.

```sh
ruby -run -e httpd docs -b 127.0.0.1 -p 8417
```

The preview command uses Ruby with WEBrick. Use a server supporting HTTP byte ranges for audio seeking. Simple servers without range support can restart playback at zero.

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
.venv/bin/python scripts/studio_two.py
.venv/bin/python scripts/check_album.py
```

The tagging pass writes front-cover ID3 artwork, track title and number, disc number, edition, artist, album artist, concert date, venue, genre, musician credits and notes to both WAV and MP3 editions. WAV also includes common RIFF fields for players that ignore ID3. Some WAV readers do not display embedded images. The tagger compares the audio packet hashes before replacing files and rebuilds both MP3 ZIPs. The studio and live packages contain their own playlist and PNG. Track 06 credits Anna on banjo based on the introduction. No surname was supplied. Track 09 credits Samantha's parody lyrics.

The web preparation script copies both sets of tagged MP3s and exports only the matching song windows from the individual microphones. Studio II adds nine remixes and generates the vocal guide. The final checker verifies 45 public streams, ordered cues, the edited timeline, pitch coverage, durations, tags, covers, local stem formats and playable note positions. It can also run on a public checkout with the dependencies above. Without the private exports it skips local WAV and copy comparisons.
