#!/usr/bin/env python3
"""
ClipsAI Lightweight Demo - Fast execution
Avoids heavy model downloads while verifying core imports and utilities.
"""

from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO_ROOT))

print("=" * 70)
print("ClipsAI Lightweight Demo (Fast Version)")
print("=" * 70)

# Demo 1: Import Check
print("\nDemo 1: Verifying ClipsAI Installation")
print("-" * 70)

try:
    from clipsai import (
        Clip,
        ClipFinder,
        Sentence,
        Transcription,
        Word,
        YouTubeHandler,
    )
    print("All core imports successful")
    print("ClipsAI library is properly installed in virtual environment")
except ImportError as e:
    print(f"Import failed: {e}")
    sys.exit(1)

# Demo 2: YouTube Handler (Lightweight)
print("\nDemo 2: YouTubeHandler Functionality")
print("-" * 70)

yt_handler = YouTubeHandler(output_dir="/tmp/clipsai_downloads")
print("YouTubeHandler initialized")

test_urls = [
    ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", True),
    ("https://youtu.be/dQw4w9WgXcQ", True),
    ("https://youtube.com/watch?v=dQw4w9WgXcQ", True),
    ("not-a-valid-url", False),
    ("https://example.com", False),
]

print("\nURL Validation Tests:")
for url, expected in test_urls:
    is_valid = yt_handler.is_youtube_url(url)
    status = "OK" if is_valid == expected else "FAIL"
    result = "VALID" if is_valid else "INVALID"
    print(f"  [{status}] {url[:45]:45s} -> {result}")

print("\nVideo ID Extraction:")
test_videos = [
    "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "https://youtu.be/dQw4w9WgXcQ",
]

for url in test_videos:
    vid_id = yt_handler.extract_video_id(url)
    if vid_id:
        print(f"  [OK] {url[:45]:45s} -> ID: {vid_id}")
    else:
        print(f"  [FAIL] {url[:45]:45s} -> Failed to extract")

# Demo 3: Library Structure
print("\nDemo 3: ClipsAI Module Structure")
print("-" * 70)

from clipsai import __all__

print(f"\nExported Classes & Functions ({len(__all__)} total):")
for i, item in enumerate(__all__, 1):
    print(f"  {i:2d}. {item}")

# Demo 4: System Information
print("\nDemo 4: System Information")
print("-" * 70)

import torch

print("\nVersions:")
print(f"  Python: {sys.version.split()[0]}")
print(f"  PyTorch: {torch.__version__}")

try:
    import whisperx
    print("  WhisperX: installed")
except ImportError:
    print("  WhisperX: not installed")

try:
    import pyannote.audio
    print("  Pyannote: installed")
except ImportError:
    print("  Pyannote: not installed")

print("\nEnvironment:")
print(f"  CUDA Available: {torch.cuda.is_available()}")
print(f"  Device: {'GPU' if torch.cuda.is_available() else 'CPU'}")

print("\n" + "=" * 70)
print("ClipsAI System Ready!")
print("=" * 70)

print(f"\nProject Location: {REPO_ROOT}")
print(f"Python Executable: {sys.executable}")

print("\nNext Steps:")
print("  - Run full demo: python clipsai-demo.py")
print("  - Run YouTube clip generator: python clipsai-local/youtube_clip_generator.py \"https://www.youtube.com/watch?v=otawyZaOxvs\"")
print("  - Run tests: pytest tests/\n")
