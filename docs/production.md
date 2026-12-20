# From the DJI files to nine tracks

[Project overview](../README.md) · [Listening notes](README.md) · [Render script](../scripts/render.py) · [Verification script](../scripts/check.py)

## 1. Inventory the originals

Every WAV contains one channel of little-endian 24-bit integer PCM at 48,000 samples per second. Together the files contain two microphone perspectives. Each transmitter split the show into two files around 30 minutes. The two much shorter TX01 recordings are separate tests. The JPEG in the import provides the event title and venue.

| File prefix | Recorder time | Samples | Duration | Full-scale samples | Use |
|---|---:|---:|---:|---:|---|
| TX01_MIC001 | 08:38:38 | 364,320 | 0:07.590 | 0 | Very quiet handling test |
| TX01_MIC002 | 08:38:45 | 242,880 | 0:05.060 | 0 | Short sound and speech test |
| TX01_MIC003 | 14:04:13 | 86,407,363 | 30:00.153 | 10,160 | Vocal, first part |
| TX01_MIC004 | 14:34:13 | 28,269,120 | 9:48.940 | 9,220 | Vocal, continuation |
| TX02_MIC001 | 14:04:07 | 86,407,583 | 30:00.158 | 1,780 | Upright bass, first part |
| TX02_MIC002 | 14:34:08 | 26,220,480 | 9:06.260 | 3,853 | Upright bass, continuation |

The BWF time reference on each continuation equals the exact number of samples in the preceding performance file. The first performance files each start their own counter at zero. Append the two parts within each mic without a gap, overlap or fade. Using the displayed wall clock to place the parts can introduce an audible error.

**Why these mic assignments?** TX01 has a close, clear voice, breaths and coughs. TX02 emphasizes plucks and low notes. As a cross-check, in the first 15 minutes of the separate 16 kHz analysis copies, the 30–140 Hz band measured about −24.6 dBFS RMS on TX01 and −20.9 on TX02. In the 350–3000 Hz band the readings were −19.6 and −26.3 respectively. These observations and the supplied placement description support the assignments. The recordist later confirmed the left top strap and a stand near the bass bridge. See the [photo and timing analysis](studio.md).

## 2. Establish one clock

The renderer keeps all **114,676,483 TX01 samples** and uses TX01 MIC003 as time zero. The following recipe reproduces the alignment manually.

1. Append TX01 MIC004 at sample 86,407,363 of the TX01 timeline.
2. Append TX02 MIC002 at sample 86,407,583 of the unshifted TX02 timeline.
3. Move that whole TX02 assembly **earlier by 279,537 samples**, or **5.8236875 seconds**. In a DAW that disallows negative time, trim that much pre-roll from TX02 and place its new start at zero. Leave TX01 untouched.
4. The TX02 file change now occurs at **29:54.3343**, while TX01 changes at **30:00.1534**. Check both joins in the talk before track 08. There is no reason to split a song at either location.
5. The common recording ends at **39:00.5943**. The renderer fills the final **48.4991 seconds** of the bass file with digital silence to match TX01's **39:49.0934** duration. All nine cuts finish before this point. The omitted TX02 pre-roll is still in the original file. The two short tests have no place on this timeline.

### How the offset was chosen

A broad search on downsampled excerpts put shared sound near a 5.82 s lag. Filtering to 1.6–6.5 kHz revealed a repeatable, strongly negative peak near 93,179 samples at 16 kHz. At 48 kHz the strongest matches from the per-song check span **279,534–279,540 samples**, within three samples of the chosen value across the set. There is no clear need to stretch either file.

The [audit](audit.csv) uses one-second windows every three seconds inside each cut, searches ±20 ms around the working position and reports the strongest absolute normalized match per cut. A negative sign describes the common sound in those windows. The raw DAW pair retains the recorded polarity. **The listening mix flips TX02** to reinforce common vocal sound at the chosen delay.

Low notes can favor a different delay. The 60–160 Hz correlation often gives a negative peak around 5.815 s and has competing peaks a cycle apart. The room, instrument and voice reach each capsule differently. One shift cannot perfectly align everything. Keep the vocal reference fixed, compare the polarity switch at matched volume and listen for hollow vowels or uneven low notes. Avoid stretching the whole set to chase individual bass cycles.

## 3. Start a DAW session

Create a 48 kHz project. Import both files from `exports/daw/` at the same origin. Skip the shift above if using these files. Route both down the center into a mono bus with enough headroom. Start the bus low. Adding two full-scale recordings at unity can overload it.

Import `exports/daw/regions.txt` as a label track in Audacity or use [the same times in seconds](regions.txt) to make regions in another editor. In a DAW with grouped edits, link the two audio items so a trim or splice affects both. Preserve an unprocessed copy of the session.

| Source | Primary job | Secondary use | What to watch |
|---|---|---|---|
| TX01 | Vocal, spoken introductions, articulation | Crowd responses and upper banjo detail | Clothing, breaths, coughs, overloaded belts |
| TX02 | Bass fundamental, body and attack | Banjo feature, room tone and alternate vocal at damaged syllables | Nearby conversations, thumps, vocal spill |
| Both together | Focused mono live performance | Continuous concert edit with the introductions | Phase changes, doubled vocal and excess low end |
| Short tests | Check the import and handling sounds | Archive with originals | Different time and acoustic conditions make them poor noise references |

There are no independent left, right, audience, banjo or safety channels. Hard panning these mics separates the singer from her instrument and puts different conversations in each ear. For an optional stereo version, keep the direct sound centered and audition a quiet, short stereo room return. Check the fold-down to mono.

## 4. Recreate the review mix

The values below describe what [render.py](../scripts/render.py) actually applies. Treat them as a starting point for the final mix.

- **Vocal.** High-pass at 125 Hz. Cut 1.5 dB at 320 Hz with Q 1. Compress at 2.2:1, threshold 0.16 linear, 15 ms attack and 160 ms release. In track 08, reduce the vocal to 22% during the cough break, with short ramps inside 31:13.6–31:23.4.
- **Bass.** High-pass at 34 Hz and low-pass at 1.1 kHz to reduce competing speech and vocal spill. Compress at 2.5:1, threshold 0.18 linear, 24 ms attack and 175 ms release. Apply the per-song trim in [tracks.csv](../tracks.csv), then invert polarity. Try opening the low-pass on the guest solo if the banjo needs more pick detail.
- **Bus.** Add both signals in floating point. Fade in for 160 ms and out over the final two seconds. Measure integrated loudness, apply constant gain toward −17 LUFS and use a sample limiter at 0.79 linear with 5 ms attack, 90 ms release and latency compensation. The post-render true-peak measurement checks intersample peaks separately.
- **Delivery.** Write a 24-bit, 48 kHz mono WAV and a 192 kb/s mono MP3 per song. The MP3s come from the WAVs. The uninterrupted, unfiltered DAW pair remains the starting point for further production.

To tighten an edit, adjust the CSV boundaries and listen from several seconds before each start to several seconds after each ending in the full pair. Change both channels together. For a live album with continuous applause, render a continuous bus first, then split at adjacent markers without fading every song. The review cuts deliberately omit most stage talk.

## 5. Review overloads and verify exports

A full-scale hit is a raw 24-bit sample at +8,388,607 or −8,388,608. Individual hits alone cannot establish audible distortion. Repeated flat runs and a rough sound deserve attention. The whole-file counts above include setup and handling after the performance. The [per-song audit](audit.csv) limits counts to the chosen regions. Each worst-time field is the start of the one-second bin with the most hits, counted from the region in point and expressed in session seconds. Empty means zero hits.

| Cut | TX01 hits | TX02 hits | First place to check |
|---|---:|---:|---|
| 01 | 3 | 5 | Low priority, useful balance reference |
| 02 | 864 | 73 | 07:48.5, both channels |
| 03 | 184 | 0 | 11:25.7, compare TX02 |
| 04 | 5,855 | 879 | 15:26.8–15:31, crowd and vocal |
| 05 | 0 | 23 | 19:33.3, bass |
| 06 | 461 | 36 | 24:01, vocal |
| 07 | 9 | 0 | 28:15.3, low priority |
| 08 | 7,144 | 202 | 32:08.6, vocal |
| 09 | 583 | 0 | 36:59.7, vocal |

Zoom in on the worst sections and listen at reduced volume. If only one mic sounds damaged, test a short, gain-matched blend from the other with crossfades into the original. If the alternate contains too much room, try a de-clip tool on a duplicate before compression. Compare against bypass. The renderer makes no attempt to reconstruct missing peaks or eliminate the audience. Heavy gating can cut off bass decay and make the room pulse.

The [level report](levels.csv) gives duration, integrated loudness, loudness range and maximum true peak for each WAV and decoded MP3. The first WAV pass measured −17.0 LUFS throughout, with peaks from −2.0 to −1.1 dBTP. MP3s measured −17.3 to −17.2 LUFS with a highest peak of −1.4 dBTP. These are playback choices for this project. Check the requirements of any eventual release separately.

The optional checker compares aligned PCM bytes with the original files, verifies tail padding, checks sample counts and fade edges, repeats the sync measurement and scans both output formats for levels. Run it with Python assertions enabled. A failed sync check after changing cuts calls for a listening check of the new region, especially if it contains mostly speech. The original run used FFmpeg 9.0.1, NumPy 2.5.3 and SciPy 1.18.1.
