# ClipsAI — YouTube Clip Generator

An open-source Python library that automatically converts long videos into engaging clips using transcripts and YouTube engagement heatmaps.

## What It Does

ClipsAI provides four main pipelines:

- **Transcription** — WhisperX-powered speech-to-text with character/word/sentence-level timestamps
- **Clip Finding** — Embedding-based TextTiling (SentenceTransformer + cosine-similarity depth scoring) to find topically coherent segments
- **Speaker Diarization & Resizing** — pyannote diarization, scene detection, face tracking (MTCNN + MediaPipe), and intelligent aspect-ratio cropping (e.g., 16:9 → 9:16)
- **Media Editing** — ffmpeg wrappers for trim, crop, concatenate, transcode, and watermark

The standalone YouTube Clip Generator combines YouTube "Most Replayed" heatmaps with sentence-boundary-aware selection to produce five 30–90 second clips from any YouTube video.

## 🚀 Quick Setup & Usage (From Scratch)

### 1. Clone & Enter Project

```bash
git clone https://github.com/samsberk/clipsai.git
cd clipsai
```

### 2. Create & Activate Virtual Environment

Requires Python 3.11 or later:

```bash
python3 -m venv .venvs/clipsai
source .venvs/clipsai/bin/activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -e .
pip install whisperx yt-dlp imageio-ffmpeg
```

> **Optional but recommended:** Install a JavaScript runtime ([Node.js](https://nodejs.org/) or [Deno](https://deno.land/)). yt-dlp requires a JS runtime for full YouTube format extraction on newer YouTube endpoints.

### 4. Run YouTube Clip Generator

Every time you open a new terminal, activate the virtual environment and pass any YouTube video URL:

```bash
source .venvs/clipsai/bin/activate && python clipsai-local/youtube_clip_generator.py "https://www.youtube.com/watch?v=eHQWaFDZvn4"
```

#### Optional: Burn Captions into Video

Generate `.srt` caption files AND burn them into the video pixels:

```bash
source .venvs/clipsai/bin/activate && python clipsai-local/youtube_clip_generator.py "https://www.youtube.com/watch?v=eHQWaFDZvn4" --burn-captions
```

This creates `clip_XX_with_captions.mp4` files with professionally styled captions (white text, black outline, bottom-centered).

#### Optional: Resize to Vertical (9:16)

Convert 16:9 clips to 9:16 vertical for Shorts/Reels/TikTok:

```bash
source .venvs/clipsai/bin/activate && python clipsai-local/youtube_clip_generator.py "https://www.youtube.com/watch?v=eHQWaFDZvn4" --resize-mode center
```

Resize modes:
- `center` — Static center crop (fast, no dependencies, loses ~30% horizontal)
- `fit` — Letterbox: scale to fit within 9:16 with black bars top/bottom (keeps all content)
- `pad` — Same as `fit` (alias)
- `smart` — Speaker/face-tracked crop via ClipsAI Resizer (requires Pyannote HF token)

Combine both for fully vertical captioned clips:

```bash
source .venvs/clipsai/bin/activate && python clipsai-local/youtube_clip_generator.py "https://www.youtube.com/watch?v=eHQWaFDZvn4" --burn-captions --resize-mode center
```

---

## 📺 YouTube Auto-Uploader

Automatically upload your generated clips to your YouTube channel.

### 1. Setup Authentication (One-time)

1. Go to [Google Cloud Console](https://console.cloud.google.com/).
2. Create a project and enable **YouTube Data API v3**.
3. Create **OAuth 2.0 Client ID** (Type: Desktop App) and download the JSON.
4. Save the JSON file as `clipsai-local/client_secret.json`.
5. Run the authentication script:

   ```bash
   source .venvs/clipsai/bin/activate && python3 clipsai-local/setup_oauth.py
   ```

6. Follow the browser prompts to select your channel and grant permission.

### 2. Upload a Clip

Once authenticated, you can upload any clip with a single command:

```bash
source .venvs/clipsai/bin/activate && python3 clipsai-local/youtube_uploader.py --clip-path "/Users/samsberk/Downloads/clipsai/T9DHkk_C6yo/clips/clip_01.mp4"
```

**Options:**

- `--clip-path` — Path to the `.mp4` file (Required)
- `--title` — Custom title (Optional)
- `--description` — Custom description (Optional)
- `--privacy` — `public`, `private`, or `unlisted` (Default: `unlisted`)

---

## 📁 Output Directory Structure

Generated assets are stored neatly inside your Downloads folder:

```text
~/Downloads/clipsai/<video-id>/
├── video.mp4              # Downloaded source video
├── metadata.json          # Video metadata & YouTube heatmap
├── transcript.txt         # Plain text transcript
├── transcript.json        # Full word/sentence timestamp data
├── clips.json             # Selected clip timestamps & scores
└── clips/
    ├── clip_01.mp4        # 30-90s MP4 clip (original 16:9)
    ├── clip_01.srt        # Caption file (always generated)
    ├── clip_01_vertical.mp4    # Resized 9:16 (if --resize-mode used)
    ├── clip_01_with_captions.mp4  # Burned captions (if --burn-captions used)
    ├── clip_02.mp4
    ├── clip_02.srt
    └── ...
```

---

## 💡 Key Features

- **Zero System Pollution:** All isolated runtimes and caches are neatly contained.
- **Transcript Caching:** Subsequent runs on the same video skip transcription entirely.
- **Smart Clip Selection:** Combines YouTube most-replayed heatmaps with sentence-boundary awareness.

## How It Works (Pipeline)

1. **Download** — `yt-dlp` fetches the video + YouTube engagement heatmap. Already-downloaded videos are reused.
2. **Transcribe** — WhisperX (`small`, CPU, float32, single-threaded) transcribes and aligns characters/words/sentences. Results are cached.
3. **Score** — Candidate windows are placed around heatmap peaks, aligned to sentence boundaries, and scored by heatmap overlap.
4. **Select** — Top 5 non-overlapping clips are chosen. If fewer than 5 are found, the embedding-based `ClipFinder` (TextTiling) fills the gap.
5. **Cut** — `MediaEditor.trim` produces each clip with `libx264` + `aac` encoding.

## Local Environment Isolation

All caches and runtime artifacts stay inside the project:

- `clipsai-local/cache/` — HuggingFace models, Torch, NLTK data, matplotlib, numba, yt-dlp
- `clipsai-local/media-tools/` — Self-contained `ffmpeg` / `ffprobe` shims backed by `imageio-ffmpeg` (no system install required)

## Library API

```python
from clipsai import Transcriber, ClipFinder, MediaEditor, YouTubeHandler, resize

# Download + transcribe
yt = YouTubeHandler(output_dir="/tmp/videos")
path = yt.process_input("https://www.youtube.com/watch?v=...")

t = Transcriber(model_size="small", device="cpu", precision="float32")
transcription = t.transcribe(path)

# Find clips
finder = ClipFinder(min_clip_duration=30, max_clip_duration=90)
clips = finder.find_clips(transcription)

# Cut
editor = MediaEditor()
editor.trim(media_file=..., start_time=clips[0].start_time, end_time=clips[0].end_time, trimmed_media_file_path="clip.mp4")

# Resize to vertical (requires pyannote auth token)
# crops = resize(video_file_path=path, pyannote_auth_token="hf_...", aspect_ratio=(9, 16))
```

## Demos & Tests

```bash
python clipsai-demo.py              # Full demo (use --with-embeddings to run ClipFinder)
python clipsai-demo-fast.py         # Quick import + utility check
pytest tests/                       # Full test suite
```
