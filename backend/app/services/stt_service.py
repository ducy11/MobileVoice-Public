"""
MobileVoice Backend - Speech-to-Text Service
Uses PhoWhisper via faster-whisper for Vietnamese speech recognition.

Supports multiple loading strategies:
1. Pre-converted CTranslate2 model (fastest startup)
2. Auto-convert from HuggingFace PhoWhisper
3. Fallback to standard Whisper model (still decent for Vietnamese)
"""
import ctypes.util
import time
import tempfile
import subprocess
from pathlib import Path
from typing import Optional, Tuple

from app.core.config import settings
from app.core.logging import logger

# Directory to store converted models
MODELS_DIR = Path(__file__).parent.parent.parent / "models"


class STTService:
    """Speech-to-Text service using PhoWhisper (faster-whisper)."""

    def __init__(self):
        self._model = None
        self._model_loaded = False

    def _detect_device_and_compute(self) -> Tuple[str, str]:
        """Detect the best device and compute type for inference."""
        device = settings.STT_DEVICE
        compute_type = settings.STT_COMPUTE_TYPE

        if device == "auto":
            cuda_available = False
            try:
                import torch

                cuda_available = torch.cuda.is_available()
            except ImportError:
                cuda_available = False

            if cuda_available and self._cuda_runtime_available():
                device = "cuda"
            else:
                if cuda_available:
                    logger.warning(
                        "CUDA device detected, but required CUDA runtime libraries "
                        "for CTranslate2 were not found. Falling back to CPU."
                    )
                device = "cpu"

        # CPU doesn't support float16
        if device == "cpu" and compute_type == "float16":
            compute_type = "int8"
            logger.info("Adjusted compute type to int8 for CPU")

        return device, compute_type

    def _cuda_runtime_available(self) -> bool:
        """Return whether CTranslate2's required CUDA libraries are visible."""
        return ctypes.util.find_library("cublas") is not None

    def _find_ct2_model(self) -> Optional[str]:
        """Check if a pre-converted CTranslate2 model exists locally."""
        ct2_dir = MODELS_DIR / f"PhoWhisper-{settings.STT_MODEL_SIZE}-ct2"
        if (ct2_dir / "model.bin").exists():
            logger.info(f"Found pre-converted CT2 model: {ct2_dir}")
            return str(ct2_dir)
        return None

    def _try_convert_model(self, compute_type: str) -> Optional[str]:
        """Attempt to convert PhoWhisper from HuggingFace to CTranslate2 format."""
        model_name = f"vinai/PhoWhisper-{settings.STT_MODEL_SIZE}"
        ct2_dir = MODELS_DIR / f"PhoWhisper-{settings.STT_MODEL_SIZE}-ct2"
        ct2_dir.mkdir(parents=True, exist_ok=True)

        try:
            # Check if converter is available
            converter_path = subprocess.run(
                ["which", "ct2-transformers-converter"],
                capture_output=True, text=True
            )
            if converter_path.returncode != 0:
                logger.info("ct2-transformers-converter not found in PATH, trying venv...")
                venv_converter = Path(__file__).parent.parent.parent.parent / "venv" / "bin" / "ct2-transformers-converter"
                if not venv_converter.exists():
                    return None
                converter_cmd = str(venv_converter)
            else:
                converter_cmd = "ct2-transformers-converter"

            quantization = "int8" if compute_type in ("int8", "auto") else "float16"
            cmd = [
                converter_cmd,
                "--model", model_name,
                "--output_dir", str(ct2_dir),
                "--copy_files", "tokenizer_config.json",
                "--quantization", quantization,
                "--force",
            ]

            logger.info(f"Converting model: {' '.join(cmd)}")
            logger.info("This may take several minutes on first run (downloading ~1GB model)...")

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=1200,  # 20 minute timeout
            )

            if result.returncode == 0 and (ct2_dir / "model.bin").exists():
                logger.info(f"✅ Model converted successfully: {ct2_dir}")
                return str(ct2_dir)
            else:
                logger.warning(f"Conversion failed (exit={result.returncode}): {result.stderr[:500]}")
                return None

        except Exception as e:
            logger.warning(f"Model conversion error: {e}")
            return None

    def load_model(self):
        """
        Load STT model with the following priority:
        1. Pre-converted CT2 model in ./models/
        2. Auto-convert PhoWhisper from HuggingFace
        3. Fallback to standard Whisper (openai/whisper-small)
        """
        try:
            from faster_whisper import WhisperModel

            device, compute_type = self._detect_device_and_compute()

            # Strategy 1: Check for pre-converted model
            model_source = self._find_ct2_model()

            # Strategy 2: Try auto-conversion
            if not model_source:
                logger.info("No pre-converted model found. Attempting auto-conversion...")
                model_source = self._try_convert_model(compute_type)

            # Strategy 3: Fallback to standard Whisper
            if not model_source:
                model_source = settings.STT_MODEL_SIZE  # e.g., "small"
                logger.warning(
                    f"⚠️  Using standard Whisper '{model_source}' as fallback. "
                    f"For best Vietnamese accuracy, convert PhoWhisper manually:\n"
                    f"  ct2-transformers-converter --model vinai/PhoWhisper-{settings.STT_MODEL_SIZE} "
                    f"--output_dir ./models/PhoWhisper-{settings.STT_MODEL_SIZE}-ct2 "
                    f"--quantization {compute_type}"
                )

            logger.info(f"Loading STT model: {model_source} (device={device}, compute={compute_type})")

            self._model = WhisperModel(
                model_source,
                device=device,
                compute_type=compute_type,
            )
            self._model_loaded = True
            logger.info(f"✅ STT model loaded: {model_source}")

        except Exception as e:
            logger.error(f"Failed to load STT model: {e}")
            self._model_loaded = False
            raise

    @property
    def is_loaded(self) -> bool:
        return self._model_loaded

    async def transcribe(
        self,
        audio_data: bytes,
        filename: str = "audio.wav",
    ) -> Tuple[str, float]:
        """
        Transcribe audio data to Vietnamese text.

        Args:
            audio_data: Raw audio bytes (WAV, M4A, MP3, etc.)
            filename: Original filename for format detection

        Returns:
            Tuple of (transcribed_text, audio_duration_seconds)
        """
        if not self._model_loaded:
            raise RuntimeError("STT model not loaded. Call load_model() first.")

        start_time = time.time()

        # Write audio to temp file (faster-whisper needs a file path)
        suffix = Path(filename).suffix or ".wav"
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=True) as tmp:
            tmp.write(audio_data)
            tmp.flush()

            logger.debug(f"Transcribing audio: {filename} ({len(audio_data)} bytes)")

            # Run transcription
            segments, info = self._model.transcribe(
                tmp.name,
                language="vi",
                beam_size=5,
                best_of=3,
                condition_on_previous_text=False,
                initial_prompt="Cải lương, đờn ca tài tử, miền Tây Nam Bộ, di sản văn hóa, nghệ thuật truyền thống Việt Nam.",
                no_speech_threshold=0.5,
                vad_filter=True,
                vad_parameters=dict(
                    min_silence_duration_ms=300,
                    speech_pad_ms=200,
                    threshold=0.35,
                ),
            )

            # Collect all segments
            text_parts = []
            for segment in segments:
                text_parts.append(segment.text.strip())

            full_text = " ".join(text_parts).strip()
            duration = info.duration

        elapsed = time.time() - start_time
        logger.info(
            f"STT completed in {elapsed:.2f}s | "
            f"Duration: {duration:.1f}s | "
            f"Text: {full_text[:100]}..."
        )

        return full_text, duration


# Singleton instance
stt_service = STTService()
