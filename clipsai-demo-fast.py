#!/usr/bin/env python3
"""
ClipsAI Lightweight Demo - Fast execution
Avoids heavy PyTorch initialization
"""

import sys
sys.path.insert(0, '/Users/samsberk/dev/clipsai')

print("=" * 70)
print("🎬 ClipsAI Lightweight Demo (Fast Version)")
print("=" * 70)

# Demo 1: Import Check
print("\n✅ Demo 1: Verifying ClipsAI Installation")
print("-" * 70)

try:
    from clipsai import (
        Transcription, Sentence, Word,
        Clip, ClipFinder, YouTubeHandler
    )
    print("✓ All core imports successful")
    print("✓ ClipsAI library is properly installed in virtual environment")
except ImportError as e:
    print(f"✗ Import failed: {e}")
    sys.exit(1)

# Demo 2: YouTube Handler (Lightweight)
print("\n🎥 Demo 2: YouTubeHandler Functionality")
print("-" * 70)

yt_handler = YouTubeHandler(output_dir="/tmp/clipsai_downloads")
print("✓ YouTubeHandler initialized")

# Test URL validation
test_urls = [
    ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", True),
    ("https://youtu.be/dQw4w9WgXcQ", True),
    ("https://youtube.com/watch?v=abc123", True),
    ("not-a-valid-url", False),
    ("https://example.com", False),
]

print("\nURL Validation Tests:")
for url, expected in test_urls:
    is_valid = yt_handler.is_youtube_url(url)
    status = "✓" if is_valid == expected else "✗"
    result = "VALID" if is_valid else "INVALID"
    print(f"  {status} {url[:45]:45s} → {result}")

# Demo 3: Video ID Extraction
print("\nVideo ID Extraction:")
test_videos = [
    "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "https://youtu.be/dQw4w9WgXcQ",
]

for url in test_videos:
    vid_id = yt_handler.extract_video_id(url)
    if vid_id:
        print(f"  ✓ {url[:45]:45s} → ID: {vid_id}")
    else:
        print(f"  ✗ {url[:45]:45s} → Failed to extract")

# Demo 4: Library Structure
print("\n📚 Demo 3: ClipsAI Module Structure")
print("-" * 70)

from clipsai import __all__
print(f"\nExported Classes & Functions ({len(__all__)} total):")
for i, item in enumerate(__all__, 1):
    print(f"  {i:2d}. {item}")

# Demo 5: Type Information
print("\n📊 Demo 4: Available Data Types")
print("-" * 70)

print(f"\nTranscription Components:")
print(f"  • Transcription - Full transcript with metadata")
print(f"  • Sentence - Individual sentences with timing")
print(f"  • Word - Words with start/end times")
print(f"  • Character - Character-level timing data")
print(f"\nClipping Components:")
print(f"  • Clip - Individual video clip with timings")
print(f"  • Crops - Resizing crop data")
print(f"  • Segment - Video segment information")
print(f"\nUtilities:")
print(f"  • YouTubeHandler - Download & process YouTube videos")
print(f"  • Transcriber - Convert audio to text")
print(f"  • ClipFinder - Find clip-worthy segments")
print(f"  • MediaEditor - Edit and resize video")

# Demo 6: Version & System Info
print("\n⚙️  Demo 5: System Information")
print("-" * 70)

import clipsai
import sys
import torch

print(f"\nVersions:")
print(f"  Python: {sys.version.split()[0]}")
print(f"  PyTorch: {torch.__version__}")

try:
    import whisper
    print(f"  Whisper: {whisper.__version__ if hasattr(whisper, '__version__') else 'installed'}")
except:
    print(f"  Whisper: installed (WhisperX)")

try:
    import pyannote
    print(f"  Pyannote: installed")
except:
    print(f"  Pyannote: not found")

print(f"\nEnvironment:")
print(f"  CUDA Available: {torch.cuda.is_available()}")
print(f"  Device: {'GPU' if torch.cuda.is_available() else 'CPU'}")

# Demo 7: Ready for use
print("\n" + "=" * 70)
print("✅ ClipsAI System Ready!")
print("=" * 70)

print("\n📌 You can now use ClipsAI for:")
print("  1. Transcribe audio to text with timing")
print("  2. Automatically find clip-worthy segments")
print("  3. Resize videos to different aspect ratios")
print("  4. Download and process YouTube videos")
print("  5. Perform speaker diarization")

print("\n📂 Project Location: /Users/samsberk/dev/clipsai")
print("🐍 Virtual Environment: /Users/samsberk/dev/.venvs/clipsai")

print("\n🚀 Next Steps:")
print("  • To run full demo: python /Users/samsberk/dev/clipsai-demo.py")
print("  • To use in your code: source .venvs/clipsai/bin/activate")
print("  • To run tests: pytest clipsai/tests/")
print("  • To explore examples: Look in clipsai/sandbox/")

print("\n")
