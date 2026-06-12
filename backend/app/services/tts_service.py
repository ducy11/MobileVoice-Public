"""
MobileVoice Backend - Text-to-Speech Service
Uses Piper TTS for Vietnamese speech synthesis.
"""
import io
import re
import shutil
import struct
import time
import uuid
import wave
from pathlib import Path
from typing import Any, List, Optional, Tuple

from app.core.config import settings
from app.core.logging import logger


class TTSService:
    """Text-to-Speech service using Piper TTS for Vietnamese."""

    def __init__(self):
        self._piper_available = False
        self._output_dir = Path(settings.TTS_OUTPUT_DIR)
        self._voice_dir = Path(settings.TTS_VOICE_DIR)
        self._voice_cache: dict[str, Any] = {}

    def initialize(self):
        """Check Piper TTS availability and prepare output directory."""
        try:
            # Create output and voice directories
            self._output_dir.mkdir(parents=True, exist_ok=True)
            self._voice_dir.mkdir(parents=True, exist_ok=True)

            self._piper_available = self._has_python_piper() or shutil.which("piper") is not None
            if not self._piper_available:
                logger.warning(
                    "Piper TTS not available. Install via: pip install piper-tts "
                    "or download from https://github.com/rhasspy/piper"
                )
                return

            self._resolve_voice_model(settings.TTS_VOICE)
            logger.info(f"Piper TTS available with voice: {settings.TTS_VOICE}")
        except Exception as e:
            logger.error(f"TTS initialization error: {e}")
            self._piper_available = False

    def _has_python_piper(self) -> bool:
        """Return whether the piper-tts Python package is importable."""
        try:
            import piper  # noqa: F401

            logger.info("Piper TTS available via Python package")
            return True
        except ImportError:
            return False

    def _resolve_voice_model(self, voice: str) -> Path:
        """Resolve a Piper voice name or path to an ONNX model file."""
        voice_path = Path(voice).expanduser()

        if voice_path.suffix == ".onnx":
            model_path = voice_path
        elif voice_path.exists() and voice_path.is_file():
            model_path = voice_path
        else:
            model_path = self._voice_dir / f"{voice}.onnx"
            config_path = Path(f"{model_path}.json")
            if not model_path.exists() or not config_path.exists():
                try:
                    from piper.download_voices import download_voice

                    logger.info(f"Downloading Piper voice '{voice}' to {self._voice_dir}")
                    download_voice(voice, self._voice_dir)
                except Exception as e:
                    raise RuntimeError(
                        f"Piper voice '{voice}' is not installed and could not be downloaded. "
                        f"Run: python -m piper.download_voices {voice} "
                        f"--download-dir {self._voice_dir}. Original error: {e}"
                    ) from e

        config_path = Path(f"{model_path}.json")
        if not model_path.exists() or not config_path.exists():
            raise RuntimeError(
                f"Piper voice files are missing. Expected '{model_path}' and '{config_path}'."
            )

        return model_path

    @property
    def is_loaded(self) -> bool:
        return self._piper_available

    @staticmethod
    def _split_sentences(text: str) -> List[str]:
        """Split Vietnamese text into sentences for reliable TTS synthesis."""
        parts = re.split(r'(?<=[.!?;:])\s+|(?<=\.)\s*\n', text)
        sentences = []
        for part in parts:
            part = part.strip()
            if not part:
                continue
            if len(part) > 200:
                sub = re.split(r'[,\-–—]\s+', part)
                for s in sub:
                    s = s.strip()
                    if s:
                        sentences.append(s)
            else:
                sentences.append(part)
        return sentences if sentences else [text]

    async def synthesize(
        self,
        text: str,
        voice: Optional[str] = None,
        speaker_id: Optional[int] = None,
        length_scale: Optional[float] = None,
        sentence_silence: Optional[float] = None,
    ) -> Tuple[str, bytes, float]:
        """
        Convert text to speech audio.

        Args:
            text: Vietnamese text to synthesize
            voice: Override voice model name
            speaker_id: Override speaker ID
            length_scale: Speaking speed (>1.0 = slower)
            sentence_silence: Pause between sentences in seconds

        Returns:
            Tuple of (audio_filename, audio_bytes, duration_seconds)
        """
        start_time = time.time()
        voice = voice or settings.TTS_VOICE
        speaker_id = speaker_id if speaker_id is not None else settings.TTS_SPEAKER_ID
        length_scale = length_scale or 1.0
        sentence_silence = sentence_silence or 0.3

        audio_id = str(uuid.uuid4())[:8]
        audio_filename = f"tts_{audio_id}.wav"
        audio_path = self._output_dir / audio_filename

        logger.debug(f"TTS synthesizing: {text[:100]}... (voice={voice}, length_scale={length_scale})")

        if self._piper_available:
            audio_bytes = await self._synthesize_with_piper(
                text, str(audio_path), voice, speaker_id,
                length_scale=length_scale,
                sentence_silence=sentence_silence,
            )
        else:
            logger.warning("TTS not available, generating placeholder audio")
            audio_bytes = self._generate_silence(duration_seconds=1.0)
            with open(audio_path, "wb") as f:
                f.write(audio_bytes)

        duration = self._get_wav_duration(audio_bytes)

        elapsed = time.time() - start_time
        logger.info(
            f"TTS completed in {elapsed:.2f}s | "
            f"Duration: {duration:.1f}s | "
            f"File: {audio_filename}"
        )

        return audio_filename, audio_bytes, duration

    async def _synthesize_with_piper(
        self,
        text: str,
        output_path: str,
        voice: str,
        speaker_id: int,
        length_scale: float = 1.0,
        sentence_silence: float = 0.3,
    ) -> bytes:
        """Synthesize using Piper TTS, splitting text into sentences for reliability."""
        try:
            from piper import PiperVoice, SynthesisConfig

            model_path = self._resolve_voice_model(voice)
            cache_key = str(model_path)
            voice_model = self._voice_cache.get(cache_key)
            if voice_model is None:
                voice_model = PiperVoice.load(model_path)
                self._voice_cache[cache_key] = voice_model

            syn_config = SynthesisConfig(
                speaker_id=speaker_id,
                length_scale=length_scale,
                noise_scale=0.667,
                noise_w_scale=0.8,
            )

            sentences = self._split_sentences(text)
            logger.debug(f"TTS split into {len(sentences)} sentence(s)")

            sample_rate = None
            sample_width = None
            sample_channels = None
            all_frames = bytearray()

            for i, sentence in enumerate(sentences):
                if not sentence.strip():
                    continue
                for audio_chunk in voice_model.synthesize(sentence, syn_config):
                    if sample_rate is None:
                        sample_rate = audio_chunk.sample_rate
                        sample_width = audio_chunk.sample_width
                        sample_channels = audio_chunk.sample_channels
                    all_frames.extend(audio_chunk.audio_int16_bytes)

                # Add silence between sentences (not after the last one)
                if i < len(sentences) - 1 and sample_rate and sample_width:
                    silence_samples = int(sample_rate * sentence_silence)
                    silence_bytes = b'\x00' * (silence_samples * sample_width * (sample_channels or 1))
                    all_frames.extend(silence_bytes)

            if not sample_rate:
                logger.warning("TTS produced no audio, generating silence fallback")
                return self._generate_silence(1.0)

            with wave.open(output_path, "wb") as wav_file:
                wav_file.setnchannels(sample_channels or 1)
                wav_file.setsampwidth(sample_width or 2)
                wav_file.setframerate(sample_rate)
                wav_file.writeframes(bytes(all_frames))

            with open(output_path, "rb") as f:
                return f.read()

        except ImportError:
            return await self._synthesize_with_piper_cli(
                text, output_path, voice, speaker_id
            )

    async def _synthesize_with_piper_cli(
        self,
        text: str,
        output_path: str,
        voice: str,
        speaker_id: int,
    ) -> bytes:
        """Synthesize using Piper CLI."""
        import asyncio

        model_path = self._resolve_voice_model(voice)
        cmd = [
            "piper",
            "--model", str(model_path),
            "--speaker", str(speaker_id),
            "--output_file", output_path,
        ]

        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )

        stdout, stderr = await process.communicate(input=text.encode("utf-8"))

        if process.returncode != 0:
            raise RuntimeError(f"Piper TTS failed: {stderr.decode()}")

        with open(output_path, "rb") as f:
            return f.read()

    def _generate_silence(self, duration_seconds: float = 1.0) -> bytes:
        """Generate silent WAV audio (fallback when TTS unavailable)."""
        sample_rate = 22050
        num_samples = int(sample_rate * duration_seconds)

        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(b"\x00\x00" * num_samples)

        return buffer.getvalue()

    def _get_wav_duration(self, audio_bytes: bytes) -> float:
        """Calculate duration of WAV audio."""
        try:
            buffer = io.BytesIO(audio_bytes)
            with wave.open(buffer, "rb") as wav_file:
                frames = wav_file.getnframes()
                rate = wav_file.getframerate()
                return frames / float(rate) if rate > 0 else 0.0
        except Exception:
            return 0.0

    def get_audio_path(self, filename: str) -> Optional[Path]:
        """Get full path to a cached audio file."""
        path = self._output_dir / filename
        return path if path.exists() else None

    def cleanup_old_files(self, max_age_seconds: int = 3600):
        """Remove audio files older than max_age_seconds."""
        import time as _time

        now = _time.time()
        count = 0
        for f in self._output_dir.glob("tts_*.wav"):
            if now - f.stat().st_mtime > max_age_seconds:
                f.unlink()
                count += 1
        if count > 0:
            logger.info(f"Cleaned up {count} old TTS audio files")


# Singleton instance
tts_service = TTSService()
