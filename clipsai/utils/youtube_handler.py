"""
YouTube video downloader utility.

Handles downloading YouTube videos and converting URLs to local file paths.
Uses yt-dlp for robust YouTube video downloading.
"""
# standard library imports
import glob
import logging
import os
import re
import shutil
from pathlib import Path

# local package imports
from clipsai.filesys.manager import FileSystemManager

try:
    import yt_dlp
except ImportError:
    yt_dlp = None


def _detect_js_runtimes() -> dict:
    runtimes = {}
    deno_path = shutil.which("deno")
    if deno_path:
        runtimes["deno"] = {"path": deno_path}
    node_path = shutil.which("node")
    if not node_path:
        nvm_nodes = sorted(glob.glob(os.path.expanduser("~/.nvm/versions/node/*/bin/node")))
        if nvm_nodes:
            node_path = nvm_nodes[-1]
    if node_path:
        runtimes["node"] = {"path": node_path}
    return runtimes


class YouTubeHandler:
    """
    A utility class for handling YouTube video URLs and downloading them locally.
    """

    # Regex patterns for YouTube URL detection
    YOUTUBE_REGEX_PATTERNS = [
        r'(?:https?://)?(?:www\.|m\.)?youtube\.com/watch\?(?:[^#\s]*&)?v=([a-zA-Z0-9_-]{11})',
        r'(?:https?://)?(?:www\.)?youtu\.be/([a-zA-Z0-9_-]{11})',
        r'(?:https?://)?(?:www\.|m\.)?youtube\.com/(?:embed|shorts|live)/([a-zA-Z0-9_-]{11})',
    ]

    def __init__(self, output_dir: str = None) -> None:
        """
        Initialize YouTubeHandler.

        Parameters
        ----------
        output_dir: str
            Directory to store downloaded videos. Default is current working directory.
        """
        self._filesys_manager = FileSystemManager()
        self._output_dir = output_dir or os.getcwd()

        # Ensure output directory exists
        Path(self._output_dir).mkdir(parents=True, exist_ok=True)

    @staticmethod
    def is_youtube_url(url: str) -> bool:
        """
        Check if a given string is a YouTube URL.

        Parameters
        ----------
        url: str
            The URL to check

        Returns
        -------
        bool
            True if the URL is a YouTube URL, False otherwise
        """
        for pattern in YouTubeHandler.YOUTUBE_REGEX_PATTERNS:
            if re.match(pattern, url):
                return True
        return False

    @staticmethod
    def extract_video_id(url: str) -> str or None:
        """
        Extract the video ID from a YouTube URL.

        Parameters
        ----------
        url: str
            The YouTube URL

        Returns
        -------
        str or None
            The video ID if found, None otherwise
        """
        for pattern in YouTubeHandler.YOUTUBE_REGEX_PATTERNS:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return None

    def download(
        self,
        youtube_url: str,
        video_format: str = "best[ext=mp4]",
        filename: str = None,
    ) -> str or None:
        """
        Download a YouTube video to a local file.

        Parameters
        ----------
        youtube_url: str
            The YouTube URL to download
        video_format: str
            The video format to download (yt-dlp format string)
        filename: str
            Custom filename for the downloaded video. Default uses video title.

        Returns
        -------
        str or None
            Absolute path to the downloaded video if successful, None if failed
        """
        if yt_dlp is None:
            logging.error(
                "yt-dlp is not installed. Install it with: pip install yt-dlp"
            )
            return None

        # Validate YouTube URL
        if not self.is_youtube_url(youtube_url):
            logging.error(f"'{youtube_url}' is not a valid YouTube URL")
            return None

        try:
            # Set up yt-dlp options
            if filename:
                output_template = os.path.join(self._output_dir, filename)
            else:
                output_template = os.path.join(self._output_dir, "%(title)s.%(ext)s")

            ydl_opts = {
                "format": video_format,
                "merge_output_format": "mp4",
                "outtmpl": output_template,
                "quiet": False,
                "no_warnings": False,
                "postprocessors": [],
                "remote_components": ["ejs:github"],
            }
            js_runtimes = _detect_js_runtimes()
            if js_runtimes:
                ydl_opts["js_runtimes"] = js_runtimes

            # Download the video
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                logging.info(f"Downloading YouTube video: {youtube_url}")
                info = ydl.extract_info(youtube_url, download=True)
                downloaded_file = ydl.prepare_filename(info)
                if not os.path.exists(downloaded_file):
                    mp4_candidate = os.path.splitext(downloaded_file)[0] + ".mp4"
                    if os.path.exists(mp4_candidate):
                        downloaded_file = mp4_candidate

                if os.path.exists(downloaded_file):
                    logging.info(f"Successfully downloaded to: {downloaded_file}")
                    return downloaded_file
                else:
                    logging.error("Download succeeded but file not found")
                    return None

        except Exception as e:
            logging.error(f"Failed to download YouTube video: {str(e)}")
            return None

    def process_input(self, input_path: str) -> str:
        """
        Process input that can be either a YouTube URL or a local file path.

        If input is a YouTube URL, downloads it and returns the local path.
        If input is a local file path, returns it as-is.

        Parameters
        ----------
        input_path: str
            Either a YouTube URL or a local file path

        Returns
        -------
        str
            Absolute path to a local video file

        Raises
        ------
        ValueError
            If input is a YouTube URL but download fails
        FileNotFoundError
            If input is a local path but file doesn't exist
        """
        if self.is_youtube_url(input_path):
            logging.info("Detected YouTube URL, downloading...")
            downloaded_path = self.download(input_path)
            if downloaded_path is None:
                raise ValueError(f"Failed to download YouTube video: {input_path}")
            return downloaded_path
        else:
            # Assume it's a local file path
            if not os.path.exists(input_path):
                raise FileNotFoundError(f"Local file not found: {input_path}")
            return os.path.abspath(input_path)
