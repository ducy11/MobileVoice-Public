import os
import sys
import asyncio
import difflib as diff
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

    valid_heritage_keywords = [
        "dạ cổ hoài lang",
        "chợ nổi cái răng",
        "bến nhà rồng",
        "đờn ca tài tử",
        "vọng cổ",
        "đờn kìm"
    ]
    
    clean_transcription = fuzzy_correct_keyword(
        user_text=user_transcription,
        valid_keywords=valid_heritage_keywords,
        threshold=0.55
    )

    retrieved_context = knowledge_service.search(clean_transcription)
    print(f"   -> Retrieved Context Text Block:\n{retrieved_context}")


    print("\n[STEP 4/5] Sending enriched context payload to Local LLM.")
    system_prompt = f"{settings.SYSTEM_PROMPT}\n\nDỮ LIỆU THAM KHẢO:\n{retrieved_context}"
    prompt = f"Câu hỏi: {clean_transcription}\nHãy trả lời dựa trên dữ liệu tham khảo."
    
    llm_response = await llm_service.generate_response(
        user_message=prompt,
        system_prompt=system_prompt 
    );
    print(f"   -> LLM Answer: '{llm_response}'")

    print("\n[STEP 5/5] Synthesizing LLM response to speech audio output via Piper.")
    output_filename = "pipeline_voice_output.wav"
    output_audio_path = os.path.join(settings.TTS_OUTPUT_DIR, output_filename)

    os.makedirs(settings.TTS_OUTPUT_DIR, exist_ok=True)

    if not tts_service.is_loaded:
        tts_service.initialize()

    audio_filename, audio_bytes, duration = await tts_service.synthesize(text=llm_response)
    output_audio_path = tts_service.get_audio_path(audio_filename)
    
    print(f"   -> [SUCCESS] Final voice response synthesized cleanly to: {output_audio_path}")
    print(f"   -> [INFO] Audio Duration: {duration:.1f} seconds")
    print("\n=== FULL VOICE PIPELINE INTEGRATION TEST COMPLETE ===")

def fuzzy_correct_keyword(user_text: str, valid_keywords: list, threshold: float = 0.6) -> str:
    user_text_lower = user_text.lower().strip()
    best_keyword = None
    highest_score = 0.0

    for kw in valid_keywords:
        kw_lower = kw.lower().strip()

        if kw_lower in user_text_lower:
            return user_text_lower.replace(kw_lower, kw_lower)
        
        kw_words = kw_lower.split()
        text_words = user_text_lower.split()
        window_size = len(kw_words)

        if len(text_words) >= window_size:
            for i in range(len(text_words) - window_size + 1):
                sub_phrase = " ".join(text_words[i:i + window_size])
                score = diff.SequenceMatcher(None, kw_lower, sub_phrase).ratio()

                if score > highest_score:
                    highest_score = score
                    best_keyword = kw
    
    if highest_score >= threshold and best_keyword:
        print(f"  [Fuzzy Match] Spelling error detected! Original version: '{user_text}")
        print(f"  [Fuzzy Match] Automatic standardization of system keywords:'{best_keyword}")

        kw_words_len = len(best_keyword.split())
        for i in range(len(text_words) - kw_words_len + 1):
            sub_phrase = " ".join(text_words[i:i + kw_words_len])
            if diff.SequenceMatcher(None, best_keyword.lower(), sub_phrase).ratio() == highest_score:
                text_words[i:i + kw_words_len] = best_keyword.lower().split()
                break
        return " ".join(text_words)
    
    return user_text_lower

if __name__ == "__main__":
    sample_input_audio = "./test/test_input_speech.m4a"
    asyncio.run(run_full_voice_pipeline(sample_input_audio))