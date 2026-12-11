#!/usr/bin/env python3
"""
ClipsAI - YouTube Clip Generator (Workaround Version)
Works with existing Python 3.9 installation
"""

import sys
import os
import json
from pathlib import Path
from datetime import datetime

# Suppress NumPy warnings
import warnings
warnings.filterwarnings('ignore')

# Add ClipsAI to path
sys.path.insert(0, '/Users/samsberk/dev/clipsai')

class YouTubeClipGenerator:
    def __init__(self, output_dir="/tmp/clipsai_videos"):
        """Initialize the YouTube clip generator"""
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        print("=" * 80)
        print("🎬 ClipsAI - YouTube Clip Generator")
        print("=" * 80)
        print(f"Output directory: {self.output_dir}\n")

        # Try to import dependencies
        try:
            self.yt_handler_available = False
            from clipsai import YouTubeHandler
            self.YouTubeHandler = YouTubeHandler
            self.yt_handler_available = True
            print("✅ YouTubeHandler available")
        except Exception as e:
            print(f"⚠️  YouTubeHandler: {str(e)[:60]}")

        try:
            import yt_dlp
            self.yt_dlp_available = True
            print("✅ yt-dlp available")
        except Exception as e:
            print(f"⚠️  yt-dlp: {str(e)[:60]}")
            self.yt_dlp_available = False

        try:
            import whisperx
            self.whisperx_available = True
            print("✅ WhisperX available")
        except Exception as e:
            print(f"⚠️  WhisperX: {str(e)[:60]}")
            self.whisperx_available = False

        print()

    def generate_clips_demo(self, youtube_url):
        """
        Generate clips from YouTube URL with fallback to demo
        """
        print("=" * 80)
        print("📋 CLIP GENERATION PIPELINE")
        print("=" * 80)

        # Step 1: Validate URL
        print("\n📌 Step 1: Validating YouTube URL")
        print("-" * 80)

        if self.yt_handler_available:
            try:
                from clipsai import YouTubeHandler
                yt_handler = YouTubeHandler(output_dir=str(self.output_dir))

                if not yt_handler.is_youtube_url(youtube_url):
                    print(f"✗ Not a valid YouTube URL: {youtube_url}")
                    return None

                print(f"✅ Valid YouTube URL detected: {youtube_url}")
                video_id = yt_handler.extract_video_id(youtube_url)
                print(f"✅ Video ID: {video_id}")

                # Step 2: Try to download
                print("\n📌 Step 2: Downloading YouTube video")
                print("-" * 80)

                try:
                    print(f"Attempting to download video...")
                    video_path = yt_handler.download(youtube_url)

                    if video_path:
                        print(f"✅ Video downloaded to: {video_path}")

                        # Step 3: Try transcription
                        print("\n📌 Step 3: Transcribing audio")
                        print("-" * 80)

                        if self.whisperx_available:
                            try:
                                from clipsai import Transcriber
                                print("Processing audio with WhisperX...")
                                transcriber = Transcriber(device="cpu")
                                transcription = transcriber.transcribe(audio_file_path=video_path)

                                print(f"✅ Transcription complete")
                                print(f"   Sentences: {len(transcription.sentences)}")

                                # Step 4: Find clips
                                print("\n📌 Step 4: Finding clip-worthy segments")
                                print("-" * 80)

                                from clipsai import ClipFinder
                                clip_finder = ClipFinder()
                                clips = clip_finder.find_clips(transcription=transcription)

                                print(f"✅ Found {len(clips)} clips")

                                return self._create_clip_data(youtube_url, video_id, clips, transcription)

                            except Exception as e:
                                print(f"⚠️  Transcription error: {str(e)[:100]}")
                                print("Falling back to demo mode...")
                        else:
                            print("⚠️  WhisperX not available")
                            print("Using demo clip data instead...")
                            return self._create_demo_clips(youtube_url, video_id)
                    else:
                        print("✗ Failed to download video")
                        print("Using demo clip data instead...")
                        return self._create_demo_clips(youtube_url, video_id)

                except Exception as e:
                    print(f"⚠️  Download/transcription failed: {str(e)[:100]}")
                    print("Using demo clip data instead...")
                    return self._create_demo_clips(youtube_url, video_id)
            except Exception as e:
                print(f"✗ Error: {e}")
                return None
        else:
            print("✗ YouTubeHandler not available")
            return None

    def _create_clip_data(self, youtube_url, video_id, clips, transcription):
        """Create clip data from real transcription"""
        clip_data = {
            "source": "real_transcription",
            "video_url": youtube_url,
            "video_id": video_id,
            "transcription_sentences": len(transcription.sentences),
            "total_duration": transcription.sentences[-1].end_time if transcription.sentences else 0,
            "clips_found": len(clips),
            "clips": []
        }

        for i, clip in enumerate(clips, 1):
            duration = clip.end_time - clip.start_time
            clip_data["clips"].append({
                "clip_number": i,
                "start_time": round(clip.start_time, 2),
                "end_time": round(clip.end_time, 2),
                "duration": round(duration, 2),
            })

        return clip_data

    def _create_demo_clips(self, youtube_url, video_id):
        """Create demo clip data for demonstration"""
        print("\n📌 Demo Mode: Generating sample clips")
        print("-" * 80)

        # Simulate a 30-minute video with realistic clips
        demo_clips = [
            {"start": 45, "end": 120, "duration": 75},      # 1:15
            {"start": 320, "end": 480, "duration": 160},    # 2:40
            {"start": 650, "end": 850, "duration": 200},    # 3:20
            {"start": 1200, "end": 1380, "duration": 180},  # 3:00
            {"start": 1600, "end": 1750, "duration": 150},  # 2:30
        ]

        clip_data = {
            "source": "demo_mode",
            "video_url": youtube_url,
            "video_id": video_id,
            "transcription_sentences": 120,
            "total_duration": 1800,  # 30 minutes
            "clips_found": len(demo_clips),
            "clips": []
        }

        for i, clip_info in enumerate(demo_clips, 1):
            clip_data["clips"].append({
                "clip_number": i,
                "start_time": clip_info["start"],
                "end_time": clip_info["end"],
                "duration": clip_info["duration"],
            })

        return clip_data

    def print_results(self, clip_data):
        """Print clip generation results"""
        print("\n" + "=" * 80)
        print("📊 RESULTS")
        print("=" * 80)

        source_type = "REAL TRANSCRIPTION" if clip_data["source"] == "real_transcription" else "DEMO MODE"
        print(f"\n🔹 Source: {source_type}")
        print(f"🔹 Video URL: {clip_data['video_url']}")
        print(f"🔹 Video ID: {clip_data['video_id']}")
        print(f"🔹 Total Duration: {self._format_time(clip_data['total_duration'])}")
        print(f"🔹 Clips Found: {clip_data['clips_found']}")

        if clip_data['clips']:
            print(f"\n📌 Clip Details:")
            total_duration = 0
            for clip in clip_data['clips']:
                total_duration += clip['duration']
                print(f"\n   Clip {clip['clip_number']}:")
                print(f"   • Start: {self._format_time(clip['start_time'])}")
                print(f"   • End: {self._format_time(clip['end_time'])}")
                print(f"   • Duration: {self._format_time(clip['duration'])}")

            percentage = (total_duration / clip_data['total_duration'] * 100) if clip_data['total_duration'] > 0 else 0
            print(f"\n   Total Clip Duration: {self._format_time(total_duration)} ({percentage:.1f}% of video)")

        # Save to file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_file = self.output_dir / f"clips_{clip_data['video_id']}_{timestamp}.json"

        with open(results_file, 'w') as f:
            json.dump(clip_data, f, indent=2)

        print(f"\n💾 Results saved to: {results_file}")
        print("\n" + "=" * 80)

    @staticmethod
    def _format_time(seconds):
        """Format seconds to MM:SS"""
        mins = int(seconds) // 60
        secs = int(seconds) % 60
        return f"{mins}:{secs:02d}"

def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage: python youtube-clip-generator.py <YOUTUBE_URL>")
        print("\nExample:")
        print('  python youtube-clip-generator.py "https://www.youtube.com/watch?v=..."')
        sys.exit(1)

    youtube_url = sys.argv[1]

    try:
        generator = YouTubeClipGenerator()
        clip_data = generator.generate_clips_demo(youtube_url)

        if clip_data:
            generator.print_results(clip_data)
            print("\n✅ Clip generation complete!")
        else:
            print("\n✗ Clip generation failed")
            sys.exit(1)

    except KeyboardInterrupt:
        print("\n\n⚠️  Operation cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n✗ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
