import json
import re
import subprocess
import sys

import imageio_ffmpeg

path = sys.argv[-1]
res = subprocess.run(
    [imageio_ffmpeg.get_ffmpeg_exe(), "-i", path],
    capture_output=True,
    text=True,
    errors="replace",
)

streams = []
duration = "0"
video_info = {}
audio_info = {}

for line in res.stderr.splitlines():
    if "Duration:" in line:
        parts = line.split("Duration:", 1)[1].split(",", 1)[0].strip()
        if ":" in parts:
            try:
                h, m, s = parts.split(":")
                duration = str(float(h) * 3600 + float(m) * 60 + float(s))
            except ValueError:
                pass
    if "Stream #" in line:
        if "Video:" in line:
            stream = {"codec_type": "video", "disposition": {"attached_pic": 0}}
            dim_match = re.search(r"\b(\d{2,5})x(\d{2,5})\b", line)
            if dim_match:
                video_info["width"] = dim_match.group(1)
                video_info["height"] = dim_match.group(2)
                stream["width"] = int(dim_match.group(1))
                stream["height"] = int(dim_match.group(2))
            fps_match = re.search(r"(\d+(?:\.\d+)?)\s*fps", line)
            if fps_match:
                fps_val = float(fps_match.group(1))
                if fps_val.is_integer():
                    r_fps = f"{int(fps_val)}/1"
                else:
                    r_fps = f"{int(round(fps_val * 1000))}/1000"
                video_info["r_frame_rate"] = r_fps
                stream["r_frame_rate"] = r_fps
            br_match = re.search(r"(\d+)\s*kb/s", line)
            if br_match:
                video_info["bit_rate"] = str(int(br_match.group(1)) * 1000)
            streams.append(stream)
        elif "Audio:" in line:
            stream = {"codec_type": "audio", "disposition": {"attached_pic": 0}}
            br_match = re.search(r"(\d+)\s*kb/s", line)
            if br_match:
                audio_info["bit_rate"] = str(int(br_match.group(1)) * 1000)
            streams.append(stream)

if "-show_entries" in sys.argv:
    idx = sys.argv.index("-show_entries")
    entry = sys.argv[idx + 1] if idx + 1 < len(sys.argv) else ""
    if entry == "format=duration":
        print(duration)
    elif entry.startswith("stream="):
        field = entry.split("=", 1)[1]
        select_stream = ""
        if "-select_streams" in sys.argv:
            s_idx = sys.argv.index("-select_streams")
            select_stream = sys.argv[s_idx + 1] if s_idx + 1 < len(sys.argv) else ""
        info = audio_info if select_stream.startswith("a") else video_info
        if field == "duration":
            print(duration)
        else:
            print(info.get(field, ""))
    else:
        print(duration)
else:
    print(json.dumps({"streams": streams}))
sys.stdout.flush()
