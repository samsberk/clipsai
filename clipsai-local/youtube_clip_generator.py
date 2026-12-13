import argparse
import functools
import glob
import json
import os
import re
import shutil
import sys
from pathlib import Path

RUNTIME_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = Path.home() / "Downloads" / "clipsai"

os.environ["HF_HOME"] = str(RUNTIME_DIR / "cache" / "huggingface")
os.environ["TORCH_HOME"] = str(RUNTIME_DIR / "cache" / "torch")
os.environ["XDG_CACHE_HOME"] = str(RUNTIME_DIR / "cache")
os.environ["NLTK_DATA"] = str(RUNTIME_DIR / "cache" / "nltk_data")
os.environ["MPLCONFIGDIR"] = str(RUNTIME_DIR / "cache" / "matplotlib")
os.environ["NUMBA_CACHE_DIR"] = str(RUNTIME_DIR / "cache" / "numba")

os.environ["PATH"] = (
    f"{RUNTIME_DIR / 'media-tools' / 'ffmpeg'}:"
    f"{RUNTIME_DIR / 'media-tools' / 'ffprobe'}:"
    f"/usr/local/bin:/usr/bin:/bin:"
    f"{os.environ['PATH']}"
)

import imageio_ffmpeg

FFMPEG_BIN = imageio_ffmpeg.get_ffmpeg_exe()
os.environ["CLIPSAI_FFMPEG_BIN"] = FFMPEG_BIN
os.environ["CLIPSAI_PYTHON_BIN"] = sys.executable

ffmpeg_wrapper = RUNTIME_DIR / "media-tools" / "ffmpeg" / "ffmpeg"
ffprobe_wrapper = RUNTIME_DIR / "media-tools" / "ffprobe" / "ffprobe"
for wrapper in (ffmpeg_wrapper, ffprobe_wrapper):
    if wrapper.exists():
        os.chmod(wrapper, 0o755)

import whisperx
import yt_dlp
from clipsai import AudioVideoFile, ClipFinder, MediaEditor, Transcriber, Transcription


YOUTUBE_ID_PATTERNS = [
    r"(?:https?://)?(?:www\.|m\.)?youtube\.com/watch\?(?:[^#\s]*&)?v=([a-zA-Z0-9_-]{11})",
    r"(?:https?://)?(?:www\.)?youtu\.be/([a-zA-Z0-9_-]{11})",
    r"(?:https?://)?(?:www\.|m\.)?youtube\.com/(?:embed|shorts|live)/([a-zA-Z0-9_-]{11})",
]


def extract_video_id(url):
    for pattern in YOUTUBE_ID_PATTERNS:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def detect_js_runtimes():
    runtimes = {}
    deno_path = shutil.which("deno")
    if deno_path:
        runtimes["deno"] = {"path": deno_path}
    node_path = shutil.which("node")
    if not node_path:
        nvm_nodes = sorted(glob.glob(os.path.expanduser("~/.nvm/versions/node/*/bin/node")))
        if nvm_nodes:
            node_path = nvm_nodes[-1]
    if node_path:
        runtimes["node"] = {"path": node_path}
    return runtimes


def download_video(url):
    video_id = extract_video_id(url)
    if not video_id:
        raise ValueError(f"Could not extract video ID from {url}")

    video_root = OUTPUT_DIR / video_id
    video_root.mkdir(parents=True, exist_ok=True)
    video_path = video_root / "video.mp4"
    info_path = video_root / "metadata.json"

    if video_path.is_file() and info_path.is_file():
        print(f"Video already downloaded: {video_path}", flush=True)
        info = json.loads(info_path.read_text(encoding="utf-8"))
        return video_path, info

    options = {
        "format": "mp4/bestvideo+bestaudio/best",
        "merge_output_format": "mp4",
        "outtmpl": str(video_root / "download_temp.%(ext)s"),
        "noplaylist": True,
        "remote_components": ["ejs:github"],
    }
    js_runtimes = detect_js_runtimes()
    if js_runtimes:
        options["js_runtimes"] = js_runtimes

    with yt_dlp.YoutubeDL(options) as downloader:
        info = downloader.extract_info(url, download=True)
        temp_path = Path(downloader.prepare_filename(info))
        if not temp_path.is_file():
            requested = info.get("requested_downloads") or []
            for item in requested:
                candidate = item.get("filepath")
                if candidate and Path(candidate).is_file():
                    temp_path = Path(candidate)
                    break
        if not temp_path.is_file():
            mp4_candidate = temp_path.with_suffix(".mp4")
            if mp4_candidate.is_file():
                temp_path = mp4_candidate

    if not temp_path.is_file():
        raise RuntimeError("YouTube download did not produce a video file")

    temp_path.replace(video_path)

    metadata = {
        "id": info.get("id"),
        "title": info.get("title"),
        "duration": info.get("duration"),
        "heatmap": info.get("heatmap"),
    }
    info_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"Video: {video_path}", flush=True)
    return video_path, metadata


def get_optimal_transcribe_config():
    """Determine optimal transcription settings based on available hardware.

    Note: faster-whisper (used by whisperx) only supports cuda and cpu devices.
    MPS is not supported by ctranslate2 backend.
    """
    import torch
    import multiprocessing

    if torch.cuda.is_available():
        return {"device": "cuda", "precision": "float16", "batch_size": 16, "threads": 4}
    else:
        # CPU mode - use float32 for stability on CPU
        # int8 quantization can cause segfaults with certain OpenBLAS configurations
        num_cores = multiprocessing.cpu_count()
        # Use smaller batch size for CPU
        batch_size = min(4, max(2, num_cores // 4))
        # Set OMP_NUM_THREADS to 1 to avoid OpenBLAS segfaults with multiprocessing
        # OpenBLAS threading + Python multiprocessing = memory corruption
        os.environ["OMP_NUM_THREADS"] = "1"
        # Use 1 thread for stability with OpenBLAS
        return {"device": "cpu", "precision": "float32", "batch_size": batch_size, "threads": 1}


def load_or_create_transcript(video_path):
    video_root = video_path.parent
    transcript_path = video_root / "transcript.json"
    text_path = video_root / "transcript.txt"
    if transcript_path.is_file():
        print(f"Loading cached transcript: {transcript_path}", flush=True)
        transcription = Transcription(json.loads(transcript_path.read_text(encoding="utf-8")))
    else:
        print("Transcribing video (this result will be cached)...", flush=True)
        config = get_optimal_transcribe_config()
        print(f"Using config: {config}", flush=True)

        transcriber = Transcriber(
            model_size="small",
            device=config["device"],
            precision=config["precision"],
            threads=config.get("threads", 1),
        )
        transcription = transcriber.transcribe(str(video_path), iso6391_lang_code="en", batch_size=config["batch_size"])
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
            crf="23",
            preset="ultrafast",
            num_threads="0",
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
    return manifest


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


def format_srt_timestamp(seconds: float) -> str:
    """Convert seconds to SRT timestamp format (HH:MM:SS,mmm)."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def extract_clip_captions(transcription: Transcription, clip_start: float, clip_end: float) -> list[str]:
    """Extract caption text that falls within the clip's time range.

    Returns a list of caption text strings with their timestamps.
    """
    sentences = transcription.get_sentence_info()
    captions = []

    for sentence in sentences:
        sent_start = sentence.get("start_time")
        sent_end = sentence.get("end_time")
        text = sentence.get("sentence", "").strip()

        if not text or sent_start is None or sent_end is None:
            continue

        # Check if sentence overlaps with clip
        if sent_start >= clip_end or sent_end <= clip_start:
            continue

        # Clip sentence to clip boundaries
        clip_sent_start = max(sent_start, clip_start)
        clip_sent_end = min(sent_end, clip_end)

        if clip_sent_end > clip_sent_start:
            captions.append({
                "text": text,
                "start": clip_sent_start,
                "end": clip_sent_end
            })

    return captions


def generate_clip_captions(video_path, transcription: Transcription, clips: list, clips_dir, burn: bool = False, resize_mode: str = None) -> None:
    """Generate SRT caption files for each clip, optionally resizing to 9:16.

    Args:
        video_path: Path to the source video
        transcription: Transcription object with sentence/character info
        clips: List of clip dictionaries with 'start', 'end', 'file' keys
        clips_dir: Directory containing the clips
        burn: If True, burn captions into the video pixels (creates *_with_captions.mp4)
        resize_mode: If set, resize clip to 9:16. Options: 'center', 'fit', 'pad', 'smart'.
    """
    for clip in clips:
        clip_start = clip["start"]
        clip_end = clip["end"]
        clip_name = Path(clip["file"]).stem

        # Extract captions for this clip
        captions = extract_clip_captions(transcription, clip_start, clip_end)

        if not captions:
            print(f"No captions found for {clip_name}", flush=True)
            continue

        # Generate SRT content
        srt_lines = []
        for idx, cap in enumerate(captions, start=1):
            start_time = format_srt_timestamp(cap["start"] - clip_start)
            end_time = format_srt_timestamp(cap["end"] - clip_start)
            text = cap["text"]

            srt_lines.append(f"{idx}")
            srt_lines.append(f"{start_time} --> {end_time}")
            srt_lines.append(f"{text}")
            srt_lines.append("")

        srt_path = clips_dir / f"{clip_name}.srt"
        srt_path.write_text("\n".join(srt_lines), encoding="utf-8")
        print(f"Generated captions: {srt_path}", flush=True)

        video_clip_path = clips_dir / f"{clip_name}.mp4"

        if resize_mode:
            # Resize the clip to 9:16 vertical
            if resize_mode == "smart":
                print("Smart resize not yet implemented in pipeline. Use center, fit, or pad.", flush=True)
            else:
                output_resized_path = clips_dir / f"{clip_name}_vertical.mp4"
                resize_video_to_vertical(video_clip_path, output_resized_path, mode=resize_mode)
                # Update clip path for caption burning to use the resized version
                video_clip_path = output_resized_path

        if burn:
            # Burn captions into the video (uses resized version if resize_mode was set)
            output_captioned_path = clips_dir / f"{clip_name}_with_captions.mp4"
            burn_captions_to_video(video_clip_path, srt_path, output_captioned_path)


def burn_captions_to_video(video_path, srt_path, output_path):
    """Burn SRT captions into the video file using FFmpeg.

    Uses a professional style: White text, black outline, bottom-centered.
    """
    import subprocess

    video_path = Path(video_path)
    srt_path = Path(srt_path)
    output_path = Path(output_path)

    # Style definition for FFmpeg subtitles filter
    # Alignment=2: Bottom-center
    # MarginV=30: Vertical margin from bottom
    # Outline=1.5: Thickness of the black border
    # FontSize=12: Base font size (~67% of previous 18)
    style = (
        "FontSize=12,"
        "PrimaryColour=&H00FFFFFF,"  # White
        "OutlineColour=&H00000000,"  # Black
        "BorderStyle=1,"
        "Outline=1.5,"
        "Shadow=0,"
        "Alignment=2,"
        "MarginV=30,"
        "FontName=Arial"
    )

    # Use absolute path for SRT and escape it for FFmpeg
    # FFmpeg subtitles filter requires escaped paths
    abs_srt_path = str(srt_path.absolute()).replace("\\", "/").replace(":", "\\:")

    cmd = [
        os.environ.get("CLIPSAI_FFMPEG_BIN", "ffmpeg"),
        "-y",  # Overwrite
        "-i", str(video_path),
        "-vf", f"subtitles='{abs_srt_path}':force_style='{style}'",
        "-c:a", "copy",  # Keep original audio
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "23",
        str(output_path)
    ]

    print(f"Burning captions into {video_path.name}...", flush=True)
    try:
        subprocess.run(cmd, check=True, capture_output=True)
        print(f"Successfully created: {output_path.name}", flush=True)
    except subprocess.CalledProcessError as e:
        print(f"Failed to burn captions: {e.stderr.decode()}", flush=True)


def resize_video_to_vertical(video_path, output_path, mode="center"):
    """Resize/crop a 16:9 video to 9:16 vertical using FFmpeg.

    Modes:
        center: Static center crop (loses ~30% horizontal, fast, no deps)
        fit:    Scale to fit within 9:16 with black bars top/bottom (keeps all content)
        pad:    Same as fit (alias)
        smart:  Speaker/face-tracked crop via ClipsAI Resizer (requires Pyannote HF token)
    """
    import subprocess

    video_path = Path(video_path)
    output_path = Path(output_path)

    if mode == "smart":
        # Delegate to ClipsAI's speaker-aware resizer (needs Pyannote token)
        raise NotImplementedError(
            "Smart resize requires Pyannote HF token. Use --resize-mode center|fit|pad instead, "
            "or run clipsai.resize.resize() separately with a token."
        )

    # Target 9:16 - we'll scale height to 1080, width will be 607.5 -> 608 (even)
    # FFmpeg needs even dimensions
    target_h = 1080
    target_w = 608  # 1080 * 9 / 16 = 607.5 -> round to even

    if mode == "center":
        # Static center crop: crop the middle 9:16 region, then scale to 1080p vertical
        # For 1920x1080 source: crop 608x1080 from center (x=656, y=0), then scale if needed
        vf = (
            f"crop=ih*9/16:ih:(iw-ow)/2:(ih-oh)/2,"
            f"scale={target_w}:{target_h}:flags=lanczos"
        )
    elif mode in ("fit", "pad"):
        # Letterbox: scale to fit within 9:16, pad with black bars
        vf = (
            f"scale={target_w}:{target_h}:force_original_aspect_ratio=decrease,"
            f"pad={target_w}:{target_h}:(ow-iw)/2:(oh-ih)/2:color=black"
        )
    else:
        raise ValueError(f"Unknown resize mode: {mode}. Use center, fit, pad, or smart.")

    cmd = [
        os.environ.get("CLIPSAI_FFMPEG_BIN", "ffmpeg"),
        "-y",
        "-i", str(video_path),
        "-vf", vf,
        "-c:a", "copy",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "23",
        str(output_path)
    ]

    print(f"Resizing {video_path.name} to 9:16 ({mode})...", flush=True)
    try:
        subprocess.run(cmd, check=True, capture_output=True)
        print(f"Successfully created: {output_path.name}", flush=True)
    except subprocess.CalledProcessError as e:
        print(f"Failed to resize video: {e.stderr.decode()}", flush=True)
        raise


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument(
        "--burn-captions",
        action="store_true",
        help="Burn captions into the video pixels (creates *_with_captions.mp4). "
             "Without this flag, only .srt caption files are generated.",
    )
    parser.add_argument(
        "--resize-mode",
        choices=["center", "fit", "pad", "smart"],
        default=None,
        help="Resize clips to 9:16 vertical. center=static center crop, "
             "fit/pad=letterbox (keeps full frame), smart=speaker-tracked (needs HF token). "
             "Default: no resize.",
    )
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
    if not selected:
        raise RuntimeError("No non-overlapping clips found for this video")
    if len(selected) < 5:
        print(
            f"Warning: only found {len(selected)} non-overlapping clips (target: 5)",
            flush=True,
        )

    # Cut clips and get manifest
    manifest = cut_clips(video_path, selected, ranking_source)

    # Generate captions for each clip (and optionally resize to 9:16)
    clips_dir = video_path.parent / "clips"
    generate_clip_captions(
        video_path, transcription, manifest, clips_dir,
        burn=args.burn_captions, resize_mode=args.resize_mode
    )


if __name__ == "__main__":
    main()
