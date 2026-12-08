"""
Example: Using ClipsAI with YouTube Videos

This script demonstrates how to use ClipsAI with YouTube URLs instead of local files.
"""

from clipsai import Transcriber, ClipFinder, YouTubeHandler

# Method 1: Download YouTube video first, then use it
print("=" * 60)
print("Method 1: Download YouTube video, then process")
print("=" * 60)

# Initialize YouTube handler
yt_handler = YouTubeHandler(output_dir="/tmp/clipsai_downloads")

# YouTube URL examples
youtube_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"  # Replace with actual URL

# Check if it's a YouTube URL
if yt_handler.is_youtube_url(youtube_url):
    print(f"✓ Valid YouTube URL detected")

    # Download the video
    video_path = yt_handler.download(youtube_url)

    if video_path:
        print(f"✓ Video downloaded to: {video_path}")

        # Now use it with ClipsAI as normal
        transcriber = Transcriber(device="cpu")  # Use "cuda" if you have GPU
        transcription = transcriber.transcribe(audio_file_path=video_path)

        clipfinder = ClipFinder()
        clips = clipfinder.find_clips(transcription=transcription)

        print(f"✓ Found {len(clips)} clips:")
        for i, clip in enumerate(clips, 1):
            duration = clip.end_time - clip.start_time
            print(f"  Clip {i}: {clip.start_time:.1f}s - {clip.end_time:.1f}s ({duration:.1f}s)")
    else:
        print("✗ Failed to download video")
else:
    print("✗ Not a valid YouTube URL")


# Method 2: Use process_input() for seamless handling
print("\n" + "=" * 60)
print("Method 2: Seamless input handling (URL or local file)")
print("=" * 60)

yt_handler = YouTubeHandler(output_dir="/tmp/clipsai_downloads")

# This can be either a YouTube URL or a local file path
input_source = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"  # or "/path/to/local/video.mp4"

try:
    # Process input - automatically handles YouTube URLs or local paths
    video_path = yt_handler.process_input(input_source)
    print(f"✓ Video path: {video_path}")

    # Use with ClipsAI
    transcriber = Transcriber(device="cpu")
    transcription = transcriber.transcribe(audio_file_path=video_path)
    print(f"✓ Transcription complete: {len(transcription.sentences)} sentences")

except (ValueError, FileNotFoundError) as e:
    print(f"✗ Error: {e}")


# Method 3: Extract video ID for custom processing
print("\n" + "=" * 60)
print("Method 3: Extract video ID")
print("=" * 60)

yt_handler = YouTubeHandler()

youtube_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
video_id = yt_handler.extract_video_id(youtube_url)

if video_id:
    print(f"✓ Video ID: {video_id}")
else:
    print("✗ Could not extract video ID")


# Method 4: Batch processing multiple YouTube videos
print("\n" + "=" * 60)
print("Method 4: Batch processing multiple videos")
print("=" * 60)

yt_handler = YouTubeHandler(output_dir="/tmp/clipsai_downloads")

youtube_urls = [
    "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    # Add more YouTube URLs here
]

for url in youtube_urls:
    try:
        print(f"\nProcessing: {url}")
        video_path = yt_handler.process_input(url)

        # You can now process the video with ClipsAI
        print(f"  Downloaded to: {video_path}")

    except Exception as e:
        print(f"  Error: {e}")
