#!/usr/bin/env python3
"""
ClipsAI Simple Demo
Demonstrates core functionality without external dependencies
"""

import sys
sys.path.insert(0, '/Users/samsberk/dev/clipsai')

from clipsai import (
    Transcription, Sentence, Word, Character,
    Clip, ClipFinder, YouTubeHandler
)
from clipsai.clip.clipfinder import ClipFinderConfigManager

print("=" * 70)
print("🎬 ClipsAI Library Demo")
print("=" * 70)

# Demo 1: Create a sample transcription
print("\n📝 Demo 1: Creating Sample Transcription")
print("-" * 70)

# Create sample words with timing information
words = [
    Word(text="Hello", start_time=0.0, end_time=0.5),
    Word(text="everyone", start_time=0.6, end_time=1.2),
    Word(text="today", start_time=1.3, end_time=1.8),
    Word(text="we're", start_time=1.9, end_time=2.3),
    Word(text="talking", start_time=2.4, end_time=3.0),
    Word(text="about", start_time=3.1, end_time=3.5),
    Word(text="artificial", start_time=3.6, end_time=4.2),
    Word(text="intelligence", start_time=4.3, end_time=5.0),
]

# Create a sentence from words
sentence = Sentence(
    text="Hello everyone today we're talking about artificial intelligence",
    start_time=0.0,
    end_time=5.0,
    words=words
)

# Create a transcription
transcription = Transcription(
    sentences=[sentence],
    language="en"
)

print(f"✓ Created transcription: {len(transcription.sentences)} sentence")
print(f"  Text: '{transcription.sentences[0].text}'")
print(f"  Duration: {transcription.sentences[0].start_time}s - {transcription.sentences[0].end_time}s")
print(f"  Words: {len(transcription.sentences[0].words)} words")

# Demo 2: Create clips from transcription
print("\n📌 Demo 2: Finding Clips from Transcription")
print("-" * 70)

try:
    clipfinder = ClipFinder()
    clips = clipfinder.find_clips(transcription=transcription)

    print(f"✓ Found {len(clips)} clip(s):")
    for i, clip in enumerate(clips, 1):
        duration = clip.end_time - clip.start_time
        print(f"  Clip {i}: {clip.start_time:.1f}s - {clip.end_time:.1f}s (Duration: {duration:.1f}s)")
        if hasattr(clip, 'text') and clip.text:
            print(f"          Text: \"{clip.text[:50]}...\"" if len(clip.text) > 50 else f"          Text: \"{clip.text}\"")
except Exception as e:
    print(f"⚠️  Clip finding requires additional configuration: {type(e).__name__}")
    print(f"   This is expected in demo mode without full setup")

# Demo 3: YouTube Handler
print("\n🎥 Demo 3: YouTubeHandler API")
print("-" * 70)

yt_handler = YouTubeHandler(output_dir="/tmp/clipsai_downloads")

# Test URL validation
test_urls = [
    "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "https://youtu.be/dQw4w9WgXcQ",
    "not-a-valid-url"
]

for url in test_urls:
    is_valid = yt_handler.is_youtube_url(url)
    status = "✓" if is_valid else "✗"
    print(f"{status} {url}: {is_valid}")

# Demo 4: Library Info
print("\n📚 Demo 4: ClipsAI Library Information")
print("-" * 70)

from clipsai import __all__
print(f"✓ Available exports from clipsai:")
for item in __all__:
    print(f"  • {item}")

# Demo 5: Clip Finder Configuration
print("\n⚙️  Demo 5: ClipFinder Configuration")
print("-" * 70)

config_manager = ClipFinderConfigManager()
print(f"✓ ClipFinder configuration loaded:")
print(f"  Config keys: {list(vars(config_manager).keys())[:5]}...")

print("\n" + "=" * 70)
print("✅ Demo Complete!")
print("=" * 70)
print("\nNext Steps:")
print("1. Try the YouTube example: python /Users/samsberk/dev/clipsai/sandbox/youtube_example.py")
print("2. Run tests: pytest /Users/samsberk/dev/clipsai/tests/")
print("3. Explore notebooks: Jupyter notebooks in /clipsai/sandbox/")
print("\n")
