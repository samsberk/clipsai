#!/usr/bin/env python3
"""
ClipsAI Simple Demo
Demonstrates core ClipsAI data structures and APIs.
Pass --with-embeddings to also run SentenceTransformer-based ClipFinder.
"""

import argparse
from datetime import datetime
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO_ROOT))

from clipsai import (
    Character,
    Clip,
    ClipFinder,
    Sentence,
    Transcription,
    Word,
    YouTubeHandler,
)
from clipsai.clip.clipfinder import ClipFinderConfigManager


def build_sample_transcription() -> Transcription:
    text = (
        "Hello everyone, today we are talking about artificial intelligence. "
        "Modern speech models align every word and character to exact timestamps. "
        "ClipsAI uses those timestamps to find engaging segments automatically."
    )
    char_info = [
        {
            "char": ch,
            "start_time": round(idx * 0.15, 3),
            "end_time": round((idx + 1) * 0.15, 3),
            "speaker": None,
        }
        for idx, ch in enumerate(text)
    ]
    return Transcription(
        {
            "source_software": "demo",
            "time_created": datetime.now(),
            "language": "en",
            "num_speakers": None,
            "char_info": char_info,
        }
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--with-embeddings",
        action="store_true",
        help="Run ClipFinder with SentenceTransformer embeddings (downloads model if uncached)",
    )
    args = parser.parse_args()

    print("=" * 70)
    print("ClipsAI Library Demo")
    print("=" * 70)

    # Demo 1: Create a sample transcription
    print("\nDemo 1: Creating Sample Transcription")
    print("-" * 70)

    transcription = build_sample_transcription()
    sentences = transcription.sentences
    words = transcription.words
    characters = transcription.characters

    print(f"Created transcription: {len(sentences)} sentences, {len(words)} words, {len(characters)} chars")
    print(f"  Duration: {transcription.start_time:.1f}s - {transcription.end_time:.1f}s")
    for i, sentence in enumerate(sentences, 1):
        print(f"  Sentence {i} [{sentence.start_time:.1f}s-{sentence.end_time:.1f}s]: {sentence.text}")

    # Demo 2: Clip objects & ClipFinder
    print("\nDemo 2: Clips & ClipFinder")
    print("-" * 70)

    sample_clips = [
        Clip(
            start_time=s.start_time,
            end_time=s.end_time,
            start_char=s.start_char,
            end_char=s.end_char,
        )
        for s in sentences
    ]
    print(f"Constructed {len(sample_clips)} Clip object(s) from sentence spans:")
    for i, clip in enumerate(sample_clips, 1):
        duration = clip.end_time - clip.start_time
        print(f"  Clip {i}: {clip.start_time:.1f}s - {clip.end_time:.1f}s (Duration: {duration:.1f}s)")

    if args.with_embeddings:
        clipfinder = ClipFinder(min_clip_duration=5, max_clip_duration=60, cutoff_policy="low")
        found_clips = clipfinder.find_clips(transcription=transcription)
        print(f"ClipFinder returned {len(found_clips)} clip(s)")
    else:
        print("  (Skipping SentenceTransformer download; pass --with-embeddings to run ClipFinder)")

    # Demo 3: YouTube Handler
    print("\nDemo 3: YouTubeHandler API")
    print("-" * 70)

    yt_handler = YouTubeHandler(output_dir="/tmp/clipsai_downloads")
    test_urls = [
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "https://youtu.be/dQw4w9WgXcQ",
        "not-a-valid-url",
    ]
    for url in test_urls:
        is_valid = yt_handler.is_youtube_url(url)
        status = "OK" if is_valid else "NO"
        print(f"  [{status}] {url}: {is_valid}")

    # Demo 4: Library Info
    print("\nDemo 4: ClipsAI Library Information")
    print("-" * 70)

    from clipsai import __all__

    print("Available exports from clipsai:")
    for item in __all__:
        print(f"  - {item}")

    # Demo 5: Clip Finder Configuration
    print("\nDemo 5: ClipFinder Configuration")
    print("-" * 70)

    config_manager = ClipFinderConfigManager()
    default_cfg = config_manager.impute_default_config({})
    print(f"Default ClipFinder config: {default_cfg}")

    print("\n" + "=" * 70)
    print("Demo Complete!")
    print("=" * 70)
    print("\nNext Steps:")
    print("1. Run YouTube clip generator: python clipsai-local/youtube_clip_generator.py \"https://www.youtube.com/watch?v=otawyZaOxvs\"")
    print("2. Run tests: pytest tests/")
    print("3. Explore notebooks: sandbox/*.ipynb\n")


if __name__ == "__main__":
    main()
