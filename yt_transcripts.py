#!/usr/bin/env python3
"""yt_transcripts.py - pull YouTube transcripts to plain text.


Uses yt-dlp for the download of subtitle tracks (manual captions first, then
auto-generated), then flattens the .srt into readable text with timestamps
removed and consecutive duplicate lines collapsed.


Examples
  python3 yt_transcripts.py "https://www.youtube.com/watch?v=VIDEO_ID" --out ./out
  python3 yt_transcripts.py "https://www.youtube.com/@channel" --out ./out --limit 5
  python3 yt_transcripts.py URL --out ./out --langs "ar.*,en.*"


Output: one .txt per video, named "<upload date> - <title> [<id>].txt", with a
three line header (title, url, duration) and then the transcript text.
"""
import argparse
import glob
import os
import re
import shutil
import subprocess
import sys


SRT_TIME = re.compile(r"^\d{2}:\d{2}:\d{2}[,.]\d{3} --> ")
TAGS = re.compile(r"<[^>]+>")




def srt_to_text(path):
    out, seen_last = [], None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            line = TAGS.sub("", raw).strip()
            if not line or line.isdigit() or SRT_TIME.match(line):
                continue
            if line == seen_last:
                continue
            seen_last = line
            out.append(line)
    return " ".join(out)




def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("urls", nargs="+", help="video or channel URLs")
    ap.add_argument("--out", default="transcripts")
    ap.add_argument("--langs", default="en.*,ar.*")
    ap.add_argument("--limit", type=int, default=0, help="max videos per channel (0 = all)")
    args = ap.parse_args()


    if not shutil.which("yt-dlp"):
        sys.exit("yt-dlp not found on PATH")
    os.makedirs(args.out, exist_ok=True)
    work = os.path.join(args.out, "_subs")
    os.makedirs(work, exist_ok=True)


    for url in args.urls:
        cmd = [
            "yt-dlp", "--skip-download", "--write-subs", "--write-auto-subs",
            "--sub-langs", args.langs, "--sub-format", "srt/vtt/best",
            "--convert-subs", "srt", "--no-warnings", "--ignore-errors",
            "--no-progress", "-o",
            os.path.join(work, "%(upload_date>%Y-%m-%d)s - %(title).80s [%(id)s].%(ext)s"),
            url,
        ]
        if args.limit:
            cmd[1:1] = ["--playlist-end", str(args.limit)]
        subprocess.run(cmd, check=False)


    written = 0
    for srt in sorted(glob.glob(os.path.join(work, "*.srt"))):
        stem = os.path.splitext(os.path.basename(srt))[0]
        vid = re.search(r"\[([^\[\]]+)\]$", stem)
        vid = vid.group(1) if vid else ""
        text = srt_to_text(srt)
        if not text:
            continue
        title = stem.rsplit(" [", 1)[0]
        dest = os.path.join(args.out, stem + ".txt")
        with open(dest, "w", encoding="utf-8") as fh:
            fh.write(f"{title}\nhttps://www.youtube.com/watch?v={vid}\n\n{text}\n")
        written += 1
        print(f"{len(text):>7} chars  {dest}")
    print(f"\n{written} transcripts written to {args.out}")
    if not written:
        sys.exit("no subtitle track found for any input")




if __name__ == "__main__":
    main()
