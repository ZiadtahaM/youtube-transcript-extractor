# YouTube transcript extractor

Pulls the caption track for a video, playlist or channel and writes one plain-text
transcript per video. Manual captions are preferred, then auto-generated ones.
Timestamps are removed, consecutive duplicate lines are collapsed, and each file is
named `<upload date> - <title> [<video id>].txt` with a three-line header
(title, source URL, blank line) above the text.

## Requirements

- Python 3.8 or newer
- `yt-dlp` on your PATH: `pip install yt-dlp`

## Run it

One video:

```
python3 yt_transcripts.py "https://www.youtube.com/watch?v=VIDEO_ID" --out ./transcripts
```

A channel, first 25 videos:

```
python3 yt_transcripts.py "https://www.youtube.com/@handle" --out ./transcripts --limit 25
```

Arabic captions first, English second:

```
python3 yt_transcripts.py URL --out ./transcripts --langs "ar.*,en.*"
```

Options: `--out` (output folder, default `transcripts`), `--langs` (subtitle language
preference, default `en.*,ar.*`), `--limit` (max videos per channel, 0 = all).

It shells out to `yt-dlp --skip-download --write-subs --write-auto-subs`, converts the
captions to `.srt` in `<out>/_subs/`, then flattens each one to text.

## Known limit: YouTube's bot check

YouTube now answers many machines with "Sign in to confirm you're not a bot" for every
player client, and then no caption track is written. The script is not at fault and it
says so: it exits with `no subtitle track found for any input`. Two ways through:

1. Export the cookies from a browser signed in to YouTube (any "Get cookies.txt"
   extension) and add `--cookies cookies.txt` to the `yt-dlp` call in the script.
2. Run it from a machine or network where YouTube does not ask for the check.

`run-output-2026-12-07.log` is a real run that hit exactly this, kept as the honest
record of the failure mode.
