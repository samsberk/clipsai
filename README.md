# ClipsAI — YouTube Clip Generator

An open-source Python library that automatically converts long videos into engaging clips using transcripts and YouTube engagement heatmaps.

## 🚀 Quick Setup & Usage (From Scratch)

Follow these short and sweet steps to clone, set up, and run clip generation locally:

### 1. Clone & Enter Project
```bash
git clone https://github.com/samsberk/clipsai.git
cd clipsai
```

### 2. Create & Activate Virtual Environment
```bash
python3 -m venv .venvs/clipsai
source .venvs/clipsai/bin/activate
```

### 3. Install Dependencies
```bash
pip install --upgrade pip
pip install -e .
pip install whisperx@git+https://github.com/m-bain/whisperx.git yt-dlp imageio-ffmpeg
```

### 4. Run YouTube Clip Generator
Every time you open a new terminal, activate the virtual environment and pass any YouTube video URL:

```bash
source .venvs/clipsai/bin/activate
python clipsai-local/youtube_clip_generator.py "https://www.youtube.com/watch?v=SibDd7dxRzs"
```

---

## 📁 Output Directory Structure

Generated assets are stored neatly inside your Downloads folder:

```text
~/Downloads/clipsai/<video-id>/
├── video.mp4          # Downloaded source video
├── metadata.json      # Video metadata & YouTube heatmap
├── transcript.txt     # Plain text transcript
├── transcript.json    # Full word/sentence timestamp data
├── clips.json         # Selected clip timestamps & scores
└── clips/
    ├── clip_01.mp4    # 30-90s MP4 clip
    ├── clip_02.mp4
    ├── clip_03.mp4
    ├── clip_04.mp4
    └── clip_05.mp4
```

---

## 💡 Key Features
- **Zero System Pollution:** All isolated runtimes and caches are neatly contained.
- **Transcript Caching:** Subsequent runs on the same video skip transcription entirely.
- **Smart Clip Selection:** Combines YouTube most-replayed heatmaps with sentence-boundary awareness.
