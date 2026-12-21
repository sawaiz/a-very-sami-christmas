# A Very Sami Christmas · Studio edition

Samantha Bank · Nacktkatze 39, Berlin · December 19, 2026

This is a close, dry reinterpretation of the nine live performances. It keeps the jokes in the middle of songs, the banjo feature and the closing parody. The applause tails are shorter and the cough break is cut. Samantha's original singing and playing supply the entire performance. No instruments, voices or backing tracks were generated.

## Hear the difference

Open `exports/studio/Live then Studio.mp3`. Each cue plays twice, **live first**, with a half-second pause between excerpts. The studio excerpt is lowered by 1 dB to compensate for the difference in album targets. The relative dynamics within each excerpt are preserved.

| Moment | Live starts | Studio starts | Listen for |
|---|---:|---:|---|
| Last Christmas | 0:00 | 0:16.5 | Audience voices under the exposed bass, then the first sung phrase |
| I'll Be Home for Christmas | 0:33 | 0:47.5 | Quiet consonants and room spill in the gaps |
| Mele Kalikimaka | 1:02 | 1:14.5 | The guest taking over the melody |
| Have Yourself a Merry Little Christmas | 1:27 | 1:39.5 | The transition from plucks to the softer vocal |

The [comparison measurements](studio-comparison.csv) give the 600–4,000 Hz RMS level of each excerpt, including all singing and playing. In a separate check on track 01 from 0:03 to 0:29, before the vocal enters, this band dropped from −35.2 to −53.8 dBFS with the same 1 dB playback compensation. The 40–140 Hz bass band fell by 4.1 dB. The change includes string noise and percussion as well as chatter. These numbers apply only to that passage.

The complete album is in `exports/studio/Play.m3u8`. The `wav/` folder beside it holds 48 kHz, 24-bit mono WAVs. The `listen/` folder holds 192 kb/s MP3s with the [photographic sleeve](../artwork/cover.png) embedded. Source photos and the full session remain local. The [public player](https://sawaizsyed.com/a-very-sami-christmas/) streams song-length MP3s. The [master report](studio-levels.csv) has the source times, edited durations, loudness ranges and measured true peaks.

## What the camera and venue tell us

The [venue listing](https://share.google/9a8S2Q7uNfNrK37f2) identifies Nacktkatze 39 at Oranienstraße 39, 10999 Berlin. I couldn't verify a floor plan, stage measurements, loudspeaker positions or an audience seating plan from the listing or public searches. The video shows tables facing a low stage. The photographs show a rug, shiny fringe, wall-mounted instruments and a drum kit close behind the performers. They give a useful sense of a compact, occupied performance area. They do not show all the walls or establish an acoustic decay time.

All four HEIC files carry December 19, 2026 timestamps, with local times spanning 21:35:12 to 21:55:12. IMG_4230.MOV is 6.895 seconds long and starts at 21:49:08 local time. Its audio matches the end of track 04 around 16:31.4 on TX01. That implies an approximate TX01 start of 21:32:37 local time and puts the banjo photos around 22:32 on the performance timeline, within track 06. This cross-check supports using 2026 for the studio tags. The phone supplied timing evidence only.

**Placement.** The recordist confirmed the wearable DJI on the left strap of Samantha's top and the other on a stand near the bass bridge. TX01 sounds closest to the vocal and TX02 emphasizes plucks. The red light near the strap is visible in IMG_4231. The wired mic pointing at the bass is easy to see. The precise DJI capsule on that stand is harder to distinguish.

**Scale estimate.** In a 950-pixel-tall preview of IMG_4229 the upright from scroll to floor spans about 830 pixels. The strap to bridge-height stand position spans about 250–300 pixels. Assuming a playing height of roughly 1.8–2.0 m, the projected separation is about **0.54–0.72 m**. The mouth-to-strap projection is roughly 0.2 m. The true separation depends on stand depth, the exact clamp location, instrument angle and movement. A 0.6 m path difference would mean about 1.75 ms at 343 m/s. The **5.8236875 s** adjustment in the [alignment guide](production.md) accounts primarily for separate recording starts. Converting that whole lag into a distance would give a meaningless result.

## Isolation and mastering

1. Start with the unfiltered aligned pair. Use short room samples at TX01 seconds 1323, 1807 and 1872.55 to estimate the local spectrum of audience conversation and room sound on each channel.
2. Analyze overlapping 64 ms windows, stepping every 10.67 ms. Thirteen sung excerpts provide an estimate of how the vocal's phase differs between the two feeds at each frequency. Favor sound that is stronger at the strap, exceeds the room spectrum and is consistent with that phase relationship. Smooth the attenuation across time and frequency to reduce bubbling artifacts.
3. Give TX02 its own mask to preserve the woody low notes while attenuating upper-band conversation. Reverse its polarity for the blend. Open more of that feed around 23:13–23:46 for the banjo solo. Suppress the strap during exposed instrumental openings and apply stronger rejection on the three quieter ballads.
4. Keep both channels together when removing 11.38 seconds of the cough and spoken interruption in track 08. Crossfade for 220 ms at TX01 31:11.80 into 31:23.18. Check the transition at **0:59.2 into the new track**. All other internal timing stays intact.
5. High-pass the voice at 102 Hz and the bass at 36 Hz. Add a little body near 270 Hz and 195 Hz respectively. Use separate compression and center both feeds. Set gain by integrated loudness, limit at 192 kHz and return to 48 kHz. Check the true peaks of both the WAV and decoded MP3.

**What remains.** Both mics recorded the audience, PA and instruments simultaneously. Loud conversations can share the pitch and position cues of the performance. A little cheering still overlaps some final notes. Strong masking can make breaths, quiet syllables or the decay of a pluck sound thin or watery. These trade-offs are most exposed on tracks 05 and 07. The original overloads on 04 and 08 remain a limitation. Use the live edition wherever the natural room or the full tone matters more.

## Rebuild and verify

Run the [original preparation steps](../README.md#rebuild-from-the-original-import) first to create the aligned pair and live WAVs. Use the NumPy and SciPy environment from those instructions and keep the [two cover files](../artwork/README.md) in place. From the project root run

```sh
.venv/bin/python scripts/studio.py
.venv/bin/python scripts/studio_check.py
```

[studio.py](../scripts/studio.py) uses the start times and titles in tracks.csv. Its end markers, cue edits, calibration passages and balances are specific to this running order. Review those constants if changing the show or rearranging the tracks. It overwrites the named studio files only. [studio_check.py](../scripts/studio_check.py) verifies the playlist, PCM lengths, format, integrated loudness, peak headroom, track tags, MP3 durations and cover dimensions. It creates the comparison reel, cue sheet and a verified ZIP of the MP3 album, cover and playlist. Run with assertions enabled.
