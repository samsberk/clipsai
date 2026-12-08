"""
Tests for YouTubeHandler utility.
"""
import pytest
import os
from unittest.mock import patch, MagicMock

from clipsai.utils.youtube_handler import YouTubeHandler


class TestYouTubeHandler:
    """Test cases for YouTubeHandler class."""

    def test_youtube_url_detection_long_form(self):
        """Test detection of standard YouTube URL."""
        url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        assert YouTubeHandler.is_youtube_url(url) is True

    def test_youtube_url_detection_short_form(self):
        """Test detection of shortened YouTube URL (youtu.be)."""
        url = "https://youtu.be/dQw4w9WgXcQ"
        assert YouTubeHandler.is_youtube_url(url) is True

    def test_youtube_url_detection_embed(self):
        """Test detection of embedded YouTube URL."""
        url = "https://www.youtube.com/embed/dQw4w9WgXcQ"
        assert YouTubeHandler.is_youtube_url(url) is True

    def test_youtube_url_detection_no_https(self):
        """Test detection of YouTube URL without https."""
        url = "www.youtube.com/watch?v=dQw4w9WgXcQ"
        assert YouTubeHandler.is_youtube_url(url) is True

    def test_youtube_url_detection_invalid(self):
        """Test that non-YouTube URLs are detected as invalid."""
        url = "https://example.com/video"
        assert YouTubeHandler.is_youtube_url(url) is False

    def test_youtube_url_detection_local_path(self):
        """Test that local file paths are detected as invalid."""
        path = "/path/to/video.mp4"
        assert YouTubeHandler.is_youtube_url(path) is False

    def test_extract_video_id_long_form(self):
        """Test extraction of video ID from standard URL."""
        url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        video_id = YouTubeHandler.extract_video_id(url)
        assert video_id == "dQw4w9WgXcQ"

    def test_extract_video_id_short_form(self):
        """Test extraction of video ID from shortened URL."""
        url = "https://youtu.be/dQw4w9WgXcQ"
        video_id = YouTubeHandler.extract_video_id(url)
        assert video_id == "dQw4w9WgXcQ"

    def test_extract_video_id_invalid_url(self):
        """Test that invalid URLs return None."""
        url = "https://example.com/video"
        video_id = YouTubeHandler.extract_video_id(url)
        assert video_id is None

    def test_youtube_handler_init(self):
        """Test YouTubeHandler initialization."""
        handler = YouTubeHandler(output_dir="/tmp/test_clipsai")
        assert handler._output_dir == "/tmp/test_clipsai"

    def test_youtube_handler_init_default_dir(self):
        """Test YouTubeHandler initialization with default directory."""
        handler = YouTubeHandler()
        assert handler._output_dir == os.getcwd()

    @patch("clipsai.utils.youtube_handler.yt_dlp.YoutubeDL")
    def test_download_success(self, mock_yt_dlp):
        """Test successful video download."""
        # Mock yt-dlp
        mock_ydl_instance = MagicMock()
        mock_ydl_instance.extract_info.return_value = {"id": "dQw4w9WgXcQ"}
        mock_ydl_instance.prepare_filename.return_value = "/tmp/video.mp4"
        mock_yt_dlp.return_value.__enter__.return_value = mock_ydl_instance

        with patch("os.path.exists", return_value=True):
            handler = YouTubeHandler(output_dir="/tmp")
            result = handler.download("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
            assert result == "/tmp/video.mp4"

    def test_download_invalid_url(self):
        """Test download with invalid URL."""
        handler = YouTubeHandler(output_dir="/tmp")
        result = handler.download("https://example.com/video")
        assert result is None

    def test_process_input_youtube_url(self):
        """Test process_input with YouTube URL."""
        with patch.object(YouTubeHandler, "download", return_value="/tmp/video.mp4"):
            handler = YouTubeHandler()
            result = handler.process_input("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
            assert result == "/tmp/video.mp4"

    def test_process_input_local_file(self):
        """Test process_input with local file path."""
        with patch("os.path.exists", return_value=True):
            with patch("os.path.abspath", return_value="/absolute/path/video.mp4"):
                handler = YouTubeHandler()
                result = handler.process_input("/path/to/video.mp4")
                assert result == "/absolute/path/video.mp4"

    def test_process_input_local_file_not_found(self):
        """Test process_input with non-existent local file."""
        with patch("os.path.exists", return_value=False):
            handler = YouTubeHandler()
            with pytest.raises(FileNotFoundError):
                handler.process_input("/nonexistent/video.mp4")

    def test_process_input_youtube_download_fails(self):
        """Test process_input when YouTube download fails."""
        with patch.object(YouTubeHandler, "download", return_value=None):
            handler = YouTubeHandler()
            with pytest.raises(ValueError):
                handler.process_input("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
