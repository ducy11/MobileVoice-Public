import os
import sys
import asyncio
from pathlib import Path

venv_site_packages = Path(__file__).parent / "backend" / ".venv" / "lib" / "python3.10" / "site-packages"
cublas_dir = str(venv_site_packages / "nvidia" / "cublas" / "lib")
cudnn_dir = str(venv_site_packages / "nvidia" / "cudnn" / "lib")

if os.path.exists(cublas_dir):
    current_ld = os.environ.get("LD_LIBRARY_PATH", "")
    os.environ["LD_LIBRARY_PATH"] = f"{cublas_dir}:{cudnn_dir}:{current_ld}"

try:
    from dotenv import load_dotenv
    backend_env_path = Path(__file__).parent / "backend" / ".env"
    load_dotenv(dotenv_path=backend_env_path, override=True)
except ImportError:
    print("[Warning] python-dotenv is not installed.")

sys.path.append(str(Path(__file__).parent / "backend"))

from backend.app.core.config import settings
from backend.app.services.knowledge_service import knowledge_service
from backend.app.services.stt_service import stt_service
from backend.app.services.tts_service import tts_service
from backend.app.services.llm_service import llm_service

async def run_full_voice_pipeline(mock_audio_path: str):
    print("=== STARTING FULL VOICE PIPELINE INTEGRATION TEST ===")

    print("\n[STEP 1/5] Initializing local models and databases.")
    knowledge_service.load()
    llm_service.initialize()

    if hasattr(stt_service, "load_model"):
        stt_service.load_model()

    print("\n[STEP 2/5] Running Speech-to-Text (STT) via PhoWhisper.")
    with open(mock_audio_path, "rb") as audio_file:
        audio_bytes = audio_file.read()

    print(f"    -> Debug: {len(audio_bytes)} bytes from file {mock_audio_path}")

    stt_result = await stt_service.transcribe(audio_bytes, filename=mock_audio_path)

    if isinstance(stt_result, (tuple, list)):
        user_transcription = stt_result[0]
    else:
        user_transcription = stt_result

    print(f"   -> STT Output (Transcribed Text): '{user_transcription}'")

    if not user_transcription.strip():
        print("[ERROR] STT Transcription resulted in empty string. Aborting pipeline.")
        return
    
    print("\n[STEP 3/5] Extracting facts from Upgraded Knowledge Graph.")
    retrieved_context = knowledge_service.get_context_for_prompt(user_transcription)
    print("   -> Retrieved Context Text Block:")
    print(retrieved_context.context_text)


    print("\n[STEP 4/5] Sending enriched context payload to Local LLM.")
    system_prompt = f"{settings.SYSTEM_PROMPT}\n\nDỮ LIỆU THAM KHẢO:\n{retrieved_context.context_text}"

    llm_response = await llm_service.generate_response(
        user_message=user_transcription,
        conversation_history=None,
        system_prompt=system_prompt 
    );
    print(f"   -> LLM Answer: '{llm_response}'")

    print("\n[STEP 5/5] Synthesizing LLM response to speech audio output via Piper.")
    output_filename = "pipeline_voice_output.wav"
    output_audio_path = os.path.join(settings.TTS_OUTPUT_DIR, output_filename)

    os.makedirs(settings.TTS_OUTPUT_DIR, exist_ok=True)

    tts_service.synthesize(text=llm_response, output_audio_path=output_audio_path)
    print(f"   -> [SUCCESS] Final voice response synthesized cleanly to: {output_audio_path}")
    print("\n=== FULL VOICE PIPELINE INTEGRATION TEST COMPLETE ===")

if __name__ == "__main__":
    sample_input_audio = "./test/test_input_speech.m4a"
    asyncio.run(run_full_voice_pipeline(sample_input_audio))