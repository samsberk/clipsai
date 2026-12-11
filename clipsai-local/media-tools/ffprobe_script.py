import sys, json, subprocess, imageio_ffmpeg
path = sys.argv[-1]
res = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-i", path], capture_output=True, text=True)
streams = []
duration = "600"
for line in res.stderr.splitlines():
    if "Stream #" in line:
        if "Video:" in line:
            streams.append({"codec_type": "video", "disposition": {"attached_pic": 0}})
        elif "Audio:" in line:
            streams.append({"codec_type": "audio", "disposition": {"attached_pic": 0}})
    if "Duration:" in line:
        parts = line.split("Duration:")[1].split(",")[0].strip()
        h, m, s = parts.split(":")
        duration = str(float(h) * 3600 + float(m) * 60 + float(s))

if "-show_entries" in sys.argv and "format=duration" in sys.argv:
    print(duration)
else:
    print(json.dumps({"streams": streams}))
sys.stdout.flush()
