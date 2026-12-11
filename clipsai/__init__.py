# Functions
from .clip.clipfinder import ClipFinder
from .media.audio_file import AudioFile
from .media.audiovideo_file import AudioVideoFile
from .media.editor import MediaEditor
from .media.video_file import VideoFile
from .resize.resize import resize
from .utils.youtube_handler import YouTubeHandler

# Optional: Transcriber requires WhisperX
try:
    from .transcribe.transcriber import Transcriber
    _transcriber_available = True
except ImportError:
    Transcriber = None
    _transcriber_available = False

# Types
from .clip.clip import Clip
from .resize.crops import Crops
from .resize.segment import Segment
from .transcribe.transcription import Transcription
from .transcribe.transcription_element import Sentence, Word, Character

__all__ = [
    "AudioFile",
    "AudioVideoFile",
    "Character",
    "ClipFinder",
    "Clip",
    "Crops",
    "MediaEditor",
    "Segment",
    "Sentence",
    "Transcription",
    "VideoFile",
    "Word",
    "YouTubeHandler",
    "resize",
]

# Only add Transcriber if available
if _transcriber_available:
    __all__.append("Transcriber")
