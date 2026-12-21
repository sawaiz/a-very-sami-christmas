# A Very Sami Christmas

**[Play the interactive album](https://sawaizsyed.com/a-very-sami-christmas/)** · [Score, lyrics and analysis guide](docs/website.md)

Switch between Live, Studio, **Studio II**, Voice mic and Bass mic on all nine songs. Open **Score & lyrics** to follow the vocal pitch, scroll through both staves or loop a line at half speed. Select the first lyric of “Last Christmas” to skip the bass intro. For a quieter comparison, try the opening of “Have Yourself a Merry Little Christmas”.

**[Studio II production notes](docs/studio-ii.md)** · [Measured loudness and peaks](docs/studio-ii-levels.csv)

Studio II combines two separately processed stems with a light acoustic master. The full local album is in `exports/studio-ii/Play.m3u8`. The timing, pitch and fingering guides are estimates drawn from the performance. The lyrics include the live jokes, explicit variations and closing parody.

<img src="artwork/cover.png" width="360" alt="Concert photograph of Samantha singing and playing upright bass on the A Very Sami Christmas cover">

**[Studio edition](docs/studio.md)** · **[Cover photograph and layout](artwork/README.md)** · **[Live mix notes](docs/README.md)**

The studio experiment uses the original performance with stronger isolation and tighter tails. Start with `exports/studio/Live then Studio.mp3` for four direct comparisons. Open `exports/studio/Play.m3u8` for all nine mastered cuts, totaling 25:50.83. The MP3s include the front cover. Keep the studio and live playlists in their respective folders.

## Original live edition

Samantha Bank on voice and upright bass, with Anna on banjo on “Mele Kalikimaka.” Two DJI Mic 3 transmitters captured the set in a busy room. This project turns the six recorder files into **nine live cuts totaling 26:52.95**, plus a pair of aligned, unprocessed tracks for further editing.

**Start with [the listening notes](docs/README.md)** for the medley, guest solo, spoken moments and suggested repairs. [Production instructions](docs/production.md) cover sync, level choices, DAW setup and export checks. These are review mixes. Audience conversation, some adult language and occasional source overloads remain audible.

## Listen locally

- Open `exports/Play.m3u8` in a player that supports M3U8, or open the numbered files in `exports/listen/`. The MP3s have artist, album, title and sequence tags.
- `exports/wav/` holds the corresponding 48 kHz, 24-bit mono WAV mixes.
- `exports/daw/` holds TX01-vocal.wav, TX02-bass.wav and a tab-separated region file. Drop both WAVs at zero. They preserve the welcome, applause and stage talk between songs. Keep playback private when reviewing the offstage conversation at either end.

The renderer creates these paths under `exports/` locally. GitHub hosts the player, song-length MP3s, artwork and production files. Source recordings, original photos, video, poster, WAV masters, full-session audio and ZIPs remain local.

## Running order

Times start at the first sample of TX01 MIC003, also zero in both DAW files. In and out points include short handles for the fades. The medley weaves back and forth between two songs.

| # | Performance | In | Out | Length |
|---|---|---:|---:|---:|
| 01 | Last Christmas | 02:21.50 | 06:14.00 | 3:52.50 |
| 02 | Santa Claus Is Comin' to Town | 06:33.50 | 08:29.00 | 1:55.50 |
| 03 | I Saw Mommy Kissing Santa Claus | 08:52.65 | 11:35.50 | 2:42.85 |
| 04 | Rudolph the Red-Nosed Reindeer / Rockin' Around the Christmas Tree | 12:53.80 | 16:40.50 | 3:46.70 |
| 05 | I'll Be Home for Christmas | 17:29.30 | 20:14.20 | 2:44.90 |
| 06 | Mele Kalikimaka | 22:06.00 | 24:23.80 | 2:17.80 |
| 07 | Have Yourself a Merry Little Christmas | 25:31.30 | 28:51.30 | 3:20.00 |
| 08 | All I Want for Christmas Is You | 30:12.60 | 34:33.00 | 4:20.40 |
| 09 | I'll Be High for Christmas (parody, working title) | 35:29.70 | 37:22.00 | 1:52.30 |

I identified the songs from the recorded performances and announcements. Samantha introduces the finale as a parody she wrote. The parody title and spelling of Anna's first name are inferred from the audio. The stage photos and phone video date the show to December 19, 2026, consistent with the flyer. The DJI headers say September 2, 2026. Both editions carry the concert date after the metadata pass.

## Rebuild from the original import

Use Python 3.11 or newer and FFmpeg with libmp3lame. Run these commands from the repository root. The renderer verifies every input against [the original checksums and paths](docs/sources.sha256) before it writes audio. Copy the original `source/` tree into place when working from another checkout. Allow about 1.1 GB of free space for the outputs.

```sh
python3 scripts/render.py
```

This rewrites the named files under `exports/`. Keep any hand edits elsewhere. Change [tracks.csv](tracks.csv) to adjust the in and out times or the bass balance in dB. Rerender after a change. If a title changes, the old file remains on disk and the regenerated playlist points to the new one.

For an independent check of the raw sample copies, synchronization, fades, levels and peaks, run the optional audit with NumPy and SciPy installed.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install numpy scipy mutagen
.venv/bin/python scripts/check.py
```

The audit writes `exports/audit.csv`. The renderer writes `exports/levels.csv` and `exports/daw/regions.txt`. The checked-in [audit](docs/audit.csv), [levels](docs/levels.csv) and [region labels](docs/regions.txt) record this first pass. Refresh them after approving any revised cuts.

**Archive separately.** Keep a second copy of the complete source directory, including the poster and short tests. A clone alone cannot restore the performance.

## Refresh the three editions and the website

After preparing the aligned live files above, follow the [studio workflow](docs/studio.md), then run the [tagging and web build steps](docs/website.md#rebuild). The mastering scripts produce intermediate tags. Finish with the tagging pass to restore all credits, artwork and the first two ZIPs after a rerender. Studio II tags and packages its own files.
