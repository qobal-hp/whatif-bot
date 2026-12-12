"""Append the app promo to the end of a finished video without re-encoding the video itself.

usage: python biblia/append_promo.py <video.mp4> <promo.mp4>
The promo is re-encoded to match the video's size, frame rate and audio format, then joined with a
stream copy, so even a 2-hour reading only costs the few seconds of the promo.
"""
import json
import subprocess
import sys
from pathlib import Path

video, promo = Path(sys.argv[1]), Path(sys.argv[2])


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return {s["codec_type"]: s for s in json.loads(out)["streams"]}


s = probe(video)
v, a = s["video"], s["audio"]
w, h = v["width"], v["height"]
fps = v["r_frame_rate"]
work = video.parent
fixed = work / "promo_fixed.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(promo), "-vf",
                f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,fps={fps},format=yuv420p,setsar=1",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                "-video_track_timescale", str(int(v.get("time_base", "1/15360").split("/")[1])),
                "-c:a", "aac", "-ar", a["sample_rate"], "-ac", str(a["channels"]), "-b:a", "160k", str(fixed)], check=True)
lst = work / "promo_concat.txt"
lst.write_text(f"file '{video.resolve()}'\nfile '{fixed.resolve()}'\n")
joined = work / f"{video.stem}_promo.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                "-movflags", "+faststart", str(joined)], check=True)
joined.replace(video)
print(f"Promo appended to {video.name}")
