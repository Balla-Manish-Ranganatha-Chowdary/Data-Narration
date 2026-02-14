"""
Narration Engine - Generates script + audio for the data analysis video.
Uses Gemini 2.0 Flash for script, Gemini 2.5 Flash Preview TTS for audio.
"""
import os
import uuid
import struct
import logging
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)


def _save_pcm_as_wav(pcm_data: bytes, filepath: str, sample_rate: int = 24000):
    """Wraps raw PCM audio bytes in a WAV header and saves to file."""
    num_channels = 1
    bits_per_sample = 16
    data_size = len(pcm_data)
    with open(filepath, "wb") as f:
        f.write(b'RIFF')
        f.write(struct.pack('<I', 36 + data_size))
        f.write(b'WAVE')
        f.write(b'fmt ')
        f.write(struct.pack('<I', 16))          # chunk size
        f.write(struct.pack('<H', 1))           # PCM format
        f.write(struct.pack('<H', num_channels))
        f.write(struct.pack('<I', sample_rate))
        f.write(struct.pack('<I', sample_rate * num_channels * bits_per_sample // 8))
        f.write(struct.pack('<H', num_channels * bits_per_sample // 8))
        f.write(struct.pack('<H', bits_per_sample))
        f.write(b'data')
        f.write(struct.pack('<I', data_size))
        f.write(pcm_data)


def generate_narration(insights, target_col, language="English", output_dir="."):
    """
    1. Generate a 25-30s narration script using Gemini 2.0 Flash
    2. Convert script to audio using Gemini 2.5 Flash Preview TTS
    Returns: (audio_filepath, script_text) or (None, None) on failure
    """
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        logger.error("GOOGLE_API_KEY not found in environment.")
        return None, None

    client = genai.Client(api_key=api_key)

    # ── Step 1: Generate Script ──────────────────────────────────────
    prompt = (
        f"You are a data analyst presenting a short video.\n"
        f"The user wants to understand what drives '{target_col}'.\n"
        f"Our analysis found these top important features: {insights}.\n"
        f"Write a short, punchy 25-30 second narration script in {language}.\n"
        f"Do not read the exact numbers. Explain the relationship casually.\n"
        f"Start with: 'If you want to predict {target_col}, look at these drivers...'\n"
        f"Keep it under 60 words so it fits in 30 seconds."
    )

    try:
        logger.info("Generating script with gemini-2.0-flash...")
        script_resp = client.models.generate_content(
            model='gemini-2.0-flash',
            contents=prompt
        )
        script_text = script_resp.text
        if not script_text:
            logger.error("Script generation returned empty text.")
            return None, None
        logger.info(f"Script generated: {len(script_text)} chars")
    except Exception as e:
        logger.error(f"Script generation failed: {e}", exc_info=True)
        return None, None

    # ── Step 2: Text-to-Speech ───────────────────────────────────────
    try:
        logger.info("Generating audio with gemini-2.5-flash-preview-tts...")
        tts_resp = client.models.generate_content(
            model='gemini-2.5-flash-preview-tts',
            contents=script_text,
            config=types.GenerateContentConfig(
                response_modalities=['AUDIO'],
                speech_config=types.SpeechConfig(
                    voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(
                            voice_name='Kore'
                        )
                    )
                )
            )
        )

        audio_bytes = None
        mime_type = ""
        if tts_resp.candidates:
            for part in tts_resp.candidates[0].content.parts:
                if part.inline_data:
                    audio_bytes = part.inline_data.data
                    mime_type = part.inline_data.mime_type or ""
                    break

        if not audio_bytes:
            logger.error("Gemini TTS returned no audio data.")
            return None, script_text

        logger.info(f"TTS returned {len(audio_bytes)} bytes, mime={mime_type}")

        # Determine file extension based on mime type
        # Gemini 2.5 TTS returns raw PCM (audio/L16;codec=pcm;rate=24000)
        filename_base = f"narration_{uuid.uuid4().hex[:8]}"
        if 'pcm' in mime_type or 'L16' in mime_type:
            # Extract sample rate from mime type if present
            sample_rate = 24000
            if 'rate=' in mime_type:
                try:
                    sample_rate = int(mime_type.split('rate=')[1].split(';')[0])
                except ValueError:
                    pass
            filepath = os.path.join(output_dir, f"{filename_base}.wav")
            _save_pcm_as_wav(audio_bytes, filepath, sample_rate)
        else:
            # Assume mp3 or other format
            filepath = os.path.join(output_dir, f"{filename_base}.mp3")
            with open(filepath, "wb") as f:
                f.write(audio_bytes)

        logger.info(f"Audio saved to {filepath}")
        return filepath, script_text

    except Exception as e:
        logger.error(f"TTS failed: {e}", exc_info=True)
        # Fallback to gTTS
        logger.info("Falling back to gTTS...")
        try:
            from gtts import gTTS
            lang_map = {
                'telugu': 'te', 'hindi': 'hi', 'spanish': 'es',
                'french': 'fr', 'german': 'de', 'english': 'en'
            }
            lang_code = lang_map.get(language.lower(), 'en')
            tts = gTTS(text=script_text, lang=lang_code, slow=False)
            filepath = os.path.join(output_dir, f"narration_gtts_{uuid.uuid4().hex[:8]}.mp3")
            tts.save(filepath)
            logger.info(f"gTTS fallback saved to {filepath}")
            return filepath, script_text
        except Exception as e2:
            logger.error(f"gTTS fallback also failed: {e2}", exc_info=True)
            return None, script_text
