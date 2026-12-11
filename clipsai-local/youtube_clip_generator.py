import argparse
import functools
import json
import os
from pathlib import Path

RUNTIME_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = Path.home() / "Downloads" / "clipsai"

os.environ["HF_HOME"] = str(RUNTIME_DIR / "cache" / "huggingface")
os.environ["TORCH_HOME"] = str(RUNTIME_DIR / "cache" / "torch")
os.environ["XDG_CACHE_HOME"] = str(RUNTIME_DIR / "cache")
os.environ["NLTK_DATA"] = str(RUNTIME_DIR / "cache" / "nltk_data")
os.environ["MPLCONFIGDIR"] = str(RUNTIME_DIR / "cache" / "matplotlib")
os.environ["NUMBA_CACHE_DIR"] = str(RUNTIME_DIR / "cache" / "numba")
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["PATH"] = (
    f"{RUNTIME_DIR / 'media-tools' / 'ffmpeg'}:"
    f"{RUNTIME_DIR / 'media-tools' / 'ffprobe'}:"
    f"/usr/local/bin:/usr/bin:/bin:"
    f"{os.environ['PATH']}"
)

import imageio_ffmpeg
FFMPEG_BIN = imageio_ffmpeg.get_ffmpeg_exe()

ffmpeg_wrapper = RUNTIME_DIR / 'media-tools' / 'ffmpeg' / 'ffmpeg'
ffprobe_wrapper = RUNTIME_DIR / 'media-tools' / 'ffprobe' / 'ffprobe'
ffmpeg_wrapper.write_text(f"#!/bin/sh\nexec {FFMPEG_BIN} \"$@\"\n")

ffprobe_py = RUNTIME_DIR / 'media-tools' / 'ffprobe_script.py'
ffprobe_py.write_text('''import sys, json, subprocess, imageio_ffmpeg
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
''')

VENV_PYTHON = Path(__file__).resolve().parent.parent.parent / ".venvs" / "clipsai" / "bin" / "python"
ffprobe_wrapper.write_text(f"#!/bin/sh\nexec {VENV_PYTHON} {ffprobe_py} \"$@\"\n")
os.chmod(ffmpeg_wrapper, 0o755)
os.chmod(ffprobe_wrapper, 0o755)

import yt_dlp
import whisperx
from clipsai import ClipFinder, MediaEditor, Transcriber, Transcription, AudioVideoFile


def download_video(url):
    # Extract video ID first
    video_id = None
    for pattern in [
        r'(?:https?://)?(?:www\.)?youtube\.com/watch\?v=([a-zA-Z0-9_-]{11})',
        r'(?:https?://)?(?:www\.)?youtu\.be/([a-zA-Z0-9_-]{11})',
    ]:
        import re
        match = re.search(pattern, url)
        if match:
            video_id = match.group(1)
            break

    if not video_id:
        raise ValueError(f"Could not extract video ID from {url}")

    VIDEO_ROOT = OUTPUT_DIR / video_id
    VIDEO_ROOT.mkdir(parents=True, exist_ok=True)
    video_path = VIDEO_ROOT / "video.mp4"
    info_path = VIDEO_ROOT / "metadata.json"

    if video_path.is_file() and info_path.is_file():
        print(f"Video already downloaded: {video_path}", flush=True)
        info = json.loads(info_path.read_text(encoding="utf-8"))
        return video_path, info

    options = {
        "format": "mp4/best",
        "merge_output_format": "mp4",
        "outtmpl": str(VIDEO_ROOT / "download_temp.%(ext)s"),
        "noplaylist": True,
    }
    with yt_dlp.YoutubeDL(options) as downloader:
        info = downloader.extract_info(url, download=True)
        temp_path = Path(downloader.prepare_filename(info))
    if not temp_path.is_file():
        raise RuntimeError("YouTube download did not produce a video file")

    temp_path.rename(video_path)

    metadata = {
        "id": info.get("id"),
        "title": info.get("title"),
        "duration": info.get("duration"),
        "heatmap": info.get("heatmap"),
    }
    info_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"Video: {video_path}", flush=True)
    return video_path, info


def load_or_create_transcript(video_path):
    video_root = video_path.parent
    transcript_path = video_root / "transcript.json"
    text_path = video_root / "transcript.txt"
    if transcript_path.is_file():
        print(f"Loading cached transcript: {transcript_path}", flush=True)
        transcription = Transcription(json.loads(transcript_path.read_text()))
    else:
        print("Transcribing video (this result will be cached)...", flush=True)
        whisperx.load_model = functools.partial(whisperx.load_model, threads=1)
        transcriber = Transcriber(
            model_size="small", device="cpu", precision="float32"
        )
        transcription = transcriber.transcribe(str(video_path), batch_size=1)
        transcription.store_as_json_file(str(transcript_path))
    text_path.write_text(transcription.text or "", encoding="utf-8")
    return transcription


def cut_clips(video_path, selected, ranking_source):
    video_root = video_path.parent
    clips_dir = video_root / "clips"
    clips_dir.mkdir(parents=True, exist_ok=True)
    editor = MediaEditor()
    source = AudioVideoFile(str(video_path))
    manifest = []

    for index, clip in enumerate(selected, start=1):
        output_path = clips_dir / f"clip_{index:02d}.mp4"
        result = editor.trim(
            media_file=source,
            start_time=clip["start"],
            end_time=clip["end"],
            trimmed_media_file_path=str(output_path),
            video_codec="libx264",
            audio_codec="aac",
            preset="veryfast",
            num_threads="2",
        )
        if result is None:
            raise RuntimeError(f"ffmpeg failed to create {output_path}")
        manifest.append({**clip, "file": f"clips/{output_path.name}"})
        print(
            f"Created {output_path} | {clip['start']:.1f}s-{clip['end']:.1f}s "
            f"| score {clip['score']:.4f}",
            flush=True,
        )

    (video_root / "clips.json").write_text(
        json.dumps({"ranking_source": ranking_source, "clips": manifest}, indent=2),
        encoding="utf-8",
    )
    print(f"Done: {len(selected)} clips saved in {clips_dir}", flush=True)


def heatmap_score(start, end, heatmap):
    overlap_score = 0.0
    for marker in heatmap:
        overlap = max(
            0.0,
            min(end, marker["end_time"]) - max(start, marker["start_time"]),
        )
        overlap_score += overlap * marker["value"]
    return overlap_score / (end - start)


def heatmap_candidates(transcription, heatmap):
    sentences = [
        sentence
        for sentence in transcription.get_sentence_info()
        if sentence["start_time"] is not None and sentence["end_time"] is not None
    ]
    if not sentences:
        return []

    candidates = {}
    duration = transcription.end_time
    for marker in heatmap:
        center = (marker["start_time"] + marker["end_time"]) / 2
        target_start = max(0.0, center - 20)
        target_end = min(duration, center + 40)
        start_index = min(
            range(len(sentences)),
            key=lambda i: abs(sentences[i]["start_time"] - target_start),
        )
        end_index = min(
            range(len(sentences)),
            key=lambda i: abs(sentences[i]["end_time"] - target_end),
        )
        if end_index < start_index:
            start_index, end_index = end_index, start_index

        while (
            sentences[end_index]["end_time"] - sentences[start_index]["start_time"] < 30
            and (start_index > 0 or end_index + 1 < len(sentences))
        ):
            if start_index > 0:
                start_index -= 1
            if end_index + 1 < len(sentences):
                end_index += 1

        start = sentences[start_index]["start_time"]
        end = sentences[end_index]["end_time"]
        if end - start < 30 or end - start > 90:
            start, end = target_start, target_end
        if end - start < 30:
            continue

        key = (round(start, 2), round(end, 2))
        score = heatmap_score(start, end, heatmap)
        if key not in candidates or score > candidates[key]["score"]:
            candidates[key] = {"start": start, "end": end, "score": score}
    return list(candidates.values())


def transcript_candidates(transcription):
    finder = ClipFinder(
        min_clip_duration=30, max_clip_duration=90, cutoff_policy="low"
    )
    return [
        {"start": clip.start_time, "end": clip.end_time, "score": 0.0}
        for clip in finder.find_clips(transcription)
    ]


def select_non_overlapping(candidates):
    selected = []
    for candidate in sorted(candidates, key=lambda item: item["score"], reverse=True):
        if all(
            candidate["end"] <= other["start"]
            or candidate["start"] >= other["end"]
            for other in selected
        ):
            selected.append(candidate)
        if len(selected) == 5:
            break
    return selected


def cut_clips(video_path, selected, ranking_source):
    clips_dir = OUTPUT_DIR / "clips" / video_path.stem
    clips_dir.mkdir(parents=True, exist_ok=True)
    editor = MediaEditor()
    source = AudioVideoFile(str(video_path))
    manifest = []

    for index, clip in enumerate(selected, start=1):
        output_path = clips_dir / f"clip_{index:02d}.mp4"
        result = editor.trim(
            media_file=source,
            start_time=clip["start"],
            end_time=clip["end"],
            trimmed_media_file_path=str(output_path),
            video_codec="libx264",
            audio_codec="aac",
            preset="veryfast",
            num_threads="2",
        )
        if result is None:
            raise RuntimeError(f"ffmpeg failed to create {output_path}")
        manifest.append({**clip, "file": output_path.name})
        print(
            f"Created {output_path} | {clip['start']:.1f}s-{clip['end']:.1f}s "
            f"| score {clip['score']:.4f}",
            flush=True,
        )

    (clips_dir / "clips.json").write_text(
        json.dumps({"ranking_source": ranking_source, "clips": manifest}, indent=2),
        encoding="utf-8",
    )
    print(f"Done: {len(selected)} clips saved in {clips_dir}", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    args = parser.parse_args()

    video_path, info = download_video(args.url)
    transcription = load_or_create_transcript(video_path)
    heatmap = info.get("heatmap") or []

    candidates = heatmap_candidates(transcription, heatmap)
    ranking_source = "youtube_most_replayed"
    selected = select_non_overlapping(candidates)
    if len(selected) < 5:
        candidates.extend(transcript_candidates(transcription))
        ranking_source = "youtube_most_replayed_and_transcript_segments"
        selected = select_non_overlapping(candidates)
    if len(selected) < 5:
        raise RuntimeError(f"Only found {len(selected)} non-overlapping clips; need 5")

    cut_clips(video_path, selected, ranking_source)


if __name__ == "__main__":
    main()
