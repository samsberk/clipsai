#!/usr/bin/env python3
"""
ClipsAI - YouTube Clip Generator
Automatically generates video clips from YouTube URLs
"""

import sys
import os
from pathlib import Path

# Add ClipsAI to path
sys.path.insert(0, '/Users/samsberk/dev/clipsai')

from clipsai import Transcriber, ClipFinder, YouTubeHandler, MediaEditor
import json
from datetime import datetime

class YouTubeClipGenerator:
    def __init__(self, output_dir="/tmp/clipsai_videos"):
        """Initialize the YouTube clip generator"""
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.yt_handler = YouTubeHandler(output_dir=str(self.output_dir))
        self.transcriber = Transcriber(device="cpu")  # Use CPU (no GPU needed)
        self.clip_finder = ClipFinder()

        print("=" * 70)
        print("🎬 ClipsAI - YouTube Clip Generator")
        print("=" * 70)
        print(f"Output directory: {self.output_dir}")
        print()

    def generate_clips_from_youtube(self, youtube_url):
        """
        Generate clips from a YouTube video URL

        Steps:
        1. Validate YouTube URL
        2. Download video
        3. Transcribe audio
        4. Find clip-worthy segments
        5. Output clip timings
        """

        print("📋 Starting Clip Generation Pipeline")
        print("-" * 70)

        # Step 1: Validate URL
        print("\n📌 Step 1: Validating YouTube URL")
        print("-" * 70)

        if not self.yt_handler.is_youtube_url(youtube_url):
            print(f"✗ Not a valid YouTube URL: {youtube_url}")
            return None

        print(f"✓ Valid YouTube URL detected")
        video_id = self.yt_handler.extract_video_id(youtube_url)
        print(f"✓ Video ID: {video_id}")

        # Step 2: Download video
        print("\n📌 Step 2: Downloading YouTube video")
        print("-" * 70)
        print(f"URL: {youtube_url}")

        try:
            video_path = self.yt_handler.download(youtube_url)
            if not video_path:
                print("✗ Failed to download video")
                return None
            print(f"✓ Video downloaded successfully")
            print(f"✓ Location: {video_path}")
        except Exception as e:
            print(f"✗ Download error: {e}")
            print("  Note: yt-dlp might not be installed")
            print("  Install with: pip install yt-dlp")
            return None

        # Step 3: Transcribe audio
        print("\n📌 Step 3: Transcribing audio with WhisperX")
        print("-" * 70)
        print("Processing audio... (this may take several minutes)")

        try:
            transcription = self.transcriber.transcribe(audio_file_path=video_path)
            print(f"✓ Transcription complete")
            print(f"✓ Sentences detected: {len(transcription.sentences)}")

            # Show first few sentences
            print("\n  Sample transcription:")
            for i, sentence in enumerate(transcription.sentences[:3], 1):
                duration = sentence.end_time - sentence.start_time
                text_preview = sentence.text[:60] + "..." if len(sentence.text) > 60 else sentence.text
                print(f"    {i}. [{sentence.start_time:.1f}s-{sentence.end_time:.1f}s] {text_preview}")

            if len(transcription.sentences) > 3:
                print(f"    ... and {len(transcription.sentences) - 3} more sentences")

        except Exception as e:
            print(f"✗ Transcription error: {e}")
            print("  Make sure WhisperX is installed: pip install git+https://github.com/m-bain/whisperx.git")
            return None

        # Step 4: Find clip-worthy segments
        print("\n📌 Step 4: Finding clip-worthy segments")
        print("-" * 70)
        print("Analyzing transcript for engaging segments...")

        try:
            clips = self.clip_finder.find_clips(transcription=transcription)
            print(f"✓ Found {len(clips)} clip(s)")
        except Exception as e:
            print(f"✗ Clip finding error: {e}")
            return None

        # Step 5: Output clip information
        print("\n📌 Step 5: Clip Details")
        print("-" * 70)

        if not clips:
            print("No clips found in this video")
            return None

        clip_data = {
            "video_url": youtube_url,
            "video_id": video_id,
            "video_path": str(video_path),
            "transcription_sentences": len(transcription.sentences),
            "total_duration": transcription.sentences[-1].end_time if transcription.sentences else 0,
            "clips_found": len(clips),
            "clips": []
        }

        for i, clip in enumerate(clips, 1):
            duration = clip.end_time - clip.start_time
            clip_info = {
                "clip_number": i,
                "start_time": clip.start_time,
                "end_time": clip.end_time,
                "duration": duration,
                "start_char": clip.start_char,
                "end_char": clip.end_char,
            }
            clip_data["clips"].append(clip_info)

            # Print clip info
            print(f"\n🎬 Clip {i}:")
            print(f"   Start: {clip.start_time:.2f}s")
            print(f"   End: {clip.end_time:.2f}s")
            print(f"   Duration: {duration:.2f}s ({int(duration)}s)")
            print(f"   Transcription span: chars {clip.start_char}-{clip.end_char}")

        # Step 6: Save results
        print("\n📌 Step 6: Saving Results")
        print("-" * 70)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_file = self.output_dir / f"clips_{video_id}_{timestamp}.json"

        with open(results_file, 'w') as f:
            json.dump(clip_data, f, indent=2)

        print(f"✓ Results saved to: {results_file}")

        return clip_data

    def print_summary(self, clip_data):
        """Print a summary of the generated clips"""
        print("\n" + "=" * 70)
        print("📊 SUMMARY")
        print("=" * 70)
        print(f"Video URL: {clip_data['video_url']}")
        print(f"Video ID: {clip_data['video_id']}")
        print(f"Total duration: {clip_data['total_duration']:.2f}s")
        print(f"Sentences: {clip_data['transcription_sentences']}")
        print(f"Clips found: {clip_data['clips_found']}")

        if clip_data['clips']:
            print(f"\nClip durations:")
            total_clip_duration = 0
            for clip in clip_data['clips']:
                total_clip_duration += clip['duration']
                print(f"  • Clip {clip['clip_number']}: {clip['duration']:.2f}s")
            print(f"\nTotal clip duration: {total_clip_duration:.2f}s ({total_clip_duration/clip_data['total_duration']*100:.1f}% of video)")

        print("\n" + "=" * 70)

def main():
    """Main entry point"""

    # Check if URL provided as argument
    if len(sys.argv) < 2:
        print("Usage: python youtube-clip-generator.py <YOUTUBE_URL>")
        print("\nExample:")
        print("  python youtube-clip-generator.py 'https://www.youtube.com/watch?v=...'")
        print("\nSupported URL formats:")
        print("  • https://www.youtube.com/watch?v=VIDEO_ID")
        print("  • https://youtu.be/VIDEO_ID")
        print("  • https://youtube.com/watch?v=VIDEO_ID")
        sys.exit(1)

    youtube_url = sys.argv[1]

    # Create generator and process
    try:
        generator = YouTubeClipGenerator()
        clip_data = generator.generate_clips_from_youtube(youtube_url)

        if clip_data:
            generator.print_summary(clip_data)
            print("\n✅ Clip generation complete!")
        else:
            print("\n✗ Clip generation failed")
            sys.exit(1)

    except KeyboardInterrupt:
        print("\n\n⚠ Operation cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
