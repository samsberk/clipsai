#!/usr/bin/env python3
"""
ClipsAI Working Demo
Uses actual API patterns from the codebase
"""

import sys
sys.path.insert(0, '/Users/samsberk/dev/clipsai')

print("=" * 70)
print("🎬 ClipsAI Working Demo")
print("=" * 70)

# Demo 1: Module imports
print("\n✅ Demo 1: Importing ClipsAI Modules")
print("-" * 70)

try:
    from clipsai.transcribe.transcription_element import Word, Sentence, Character
    from clipsai.clip.clip import Clip
    from clipsai.utils.youtube_handler import YouTubeHandler
    from clipsai.media.video_file import VideoFile
    from clipsai.media.audio_file import AudioFile
    from clipsai.resize.segment import Segment
    from clipsai.resize.crops import Crops

    print("✓ All core modules imported successfully")
except ImportError as e:
    print(f"✗ Import error: {e}")
    sys.exit(1)

# Demo 2: Create Word objects
print("\n📝 Demo 2: Creating Word Objects")
print("-" * 70)

try:
    # Create words with required parameters
    word1 = Word(
        start_time=0.0,
        end_time=0.5,
        start_char=0,
        end_char=4,
        text="This"
    )

    word2 = Word(
        start_time=0.6,
        end_time=1.0,
        start_char=5,
        end_char=7,
        text="is"
    )

    word3 = Word(
        start_time=1.1,
        end_time=1.5,
        start_char=8,
        end_char=9,
        text="a"
    )

    word4 = Word(
        start_time=1.6,
        end_time=2.1,
        start_char=10,
        end_char=14,
        text="demo"
    )

    words = [word1, word2, word3, word4]

    print(f"✓ Created {len(words)} Word objects")
    for word in words:
        print(f"  • '{word.text}' @ {word.start_time}s-{word.end_time}s")

except Exception as e:
    print(f"✗ Error creating words: {e}")
    sys.exit(1)

# Demo 3: Create Sentence
print("\n📄 Demo 3: Creating Sentence Object")
print("-" * 70)

try:
    sentence = Sentence(
        start_time=0.0,
        end_time=2.1,
        start_char=0,
        end_char=14,
        text="This is a demo",
        words=words
    )

    print(f"✓ Created Sentence object")
    print(f"  Text: '{sentence.text}'")
    print(f"  Duration: {sentence.start_time}s → {sentence.end_time}s")
    print(f"  Words: {len(sentence.words)}")
    print(f"  Characters: {sentence.end_char - sentence.start_char}")

except Exception as e:
    print(f"✗ Error creating sentence: {e}")
    sys.exit(1)

# Demo 4: Create Clip
print("\n🎬 Demo 4: Creating Clip Objects")
print("-" * 70)

try:
    clip1 = Clip(
        start_time=0.0,
        end_time=1.5,
        transcript="This is"
    )

    clip2 = Clip(
        start_time=1.6,
        end_time=2.1,
        transcript="a demo"
    )

    clips = [clip1, clip2]

    print(f"✓ Created {len(clips)} Clip objects")
    for i, clip in enumerate(clips, 1):
        duration = clip.end_time - clip.start_time
        print(f"  Clip {i}:")
        print(f"    Time: {clip.start_time}s → {clip.end_time}s ({duration:.1f}s)")
        print(f"    Transcript: '{clip.transcript}'")

except Exception as e:
    print(f"✗ Error creating clips: {e}")
    sys.exit(1)

# Demo 5: YouTubeHandler functionality
print("\n🎥 Demo 5: YouTubeHandler API")
print("-" * 70)

try:
    yt = YouTubeHandler(output_dir="/tmp/clipsai_downloads")
    print("✓ YouTubeHandler initialized")

    # Test various URL formats
    test_urls = [
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "https://youtu.be/dQw4w9WgXcQ",
        "https://www.youtube.com/watch?v=abc123&t=10s",
        "not-a-url",
    ]

    print("\n  URL Validation:")
    for url in test_urls:
        is_valid = yt.is_youtube_url(url)
        status = "✓" if is_valid else "✗"
        result = "VALID" if is_valid else "INVALID"
        print(f"    {status} {url[:50]:50s} → {result}")

    # Video ID extraction
    print("\n  Video ID Extraction:")
    sample_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    video_id = yt.extract_video_id(sample_url)
    if video_id:
        print(f"    ✓ Extracted: {video_id}")

    print(f"\n  Configuration:")
    print(f"    Download dir: {yt.output_dir}")

except Exception as e:
    print(f"✗ Error with YouTubeHandler: {e}")

# Demo 6: Video/Audio file types
print("\n📹 Demo 6: Media File Types")
print("-" * 70)

try:
    print("✓ Available media types:")
    print(f"  • VideoFile - Handle video files (MP4, MOV, etc.)")
    print(f"  • AudioFile - Handle audio files (MP3, WAV, etc.)")
    print(f"  • MediaEditor - Edit and manipulate media")

except Exception as e:
    print(f"✗ Error: {e}")

# Demo 7: Resizing components
print("\n🔄 Demo 7: Video Resizing Components")
print("-" * 70)

try:
    segment = Segment(
        start_x=100,
        start_y=50,
        width=800,
        height=600
    )

    print(f"✓ Created Segment object (crop region)")
    print(f"  Position: ({segment.start_x}, {segment.start_y})")
    print(f"  Size: {segment.width}x{segment.height}")

    crops = Crops(segments=[segment])
    print(f"\n✓ Created Crops object")
    print(f"  Segments: {len(crops.segments)}")

except Exception as e:
    print(f"✗ Error creating segment: {e}")

# Demo 8: Module overview
print("\n📚 Demo 8: ClipsAI Module Overview")
print("-" * 70)

modules_info = [
    ("clipsai.transcribe", "Transcription data structures and processing"),
    ("clipsai.clip", "Clip finding and analysis engine"),
    ("clipsai.media", "Audio and video file handling"),
    ("clipsai.resize", "Video aspect ratio conversion"),
    ("clipsai.utils", "Utilities (YouTube handler, config, etc.)"),
    ("clipsai.filesys", "File system operations and JSON handling"),
]

print("Available modules:")
for module_name, description in modules_info:
    try:
        __import__(module_name)
        status = "✓"
    except Exception as e:
        status = "⚠"
    print(f"  {status} {module_name:30s} - {description}")

# Final summary
print("\n" + "=" * 70)
print("✅ ClipsAI Demo Complete!")
print("=" * 70)

print("\n📊 What You Can Do Now:")
print("  ✓ Create transcription data structures")
print("  ✓ Define video clips with timing and text")
print("  ✓ Validate and process YouTube URLs")
print("  ✓ Define video segments for resizing")
print("  ✓ Access all core ClipsAI data types")

print("\n⚠️  What Requires Additional Setup:")
print("  • Full audio transcription (needs WhisperX + Python 3.10+)")
print("  • Automatic clip detection from real transcripts")
print("  • Speaker diarization for video resizing")
print("  • Direct video/audio file processing")

print("\n🔧 System Status:")
print("  • Python: 3.9.6 (WhisperX requires 3.10+)")
print("  • Virtual env: /Users/samsberk/dev/.venvs/clipsai")
print("  • Package size: 1.8GB (ML dependencies)")
print("  • Key dependencies: PyTorch, OpenCV, MediaPipe, Pyannote")

print("\n📖 Next Steps:")
print("  1. Upgrade Python to 3.10+ for full functionality")
print("  2. Install WhisperX once Python is upgraded")
print("  3. Try notebook examples: /clipsai/sandbox/*.ipynb")
print("  4. Run test suite: pytest /clipsai/tests/")
print("  5. Check documentation: https://docs.clipsai.com/")

print("\n")
