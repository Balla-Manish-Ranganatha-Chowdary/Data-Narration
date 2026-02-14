"""
Video Engine - Assembles the final 30-second video.
Overlays chart images on a background video with narration audio.
"""
import os
import uuid
import logging
from moviepy import (
    VideoFileClip, ImageClip, CompositeVideoClip,
    AudioFileClip, ColorClip, vfx
)

logger = logging.getLogger(__name__)

ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")


def create_video(chart_path, audio_path, output_dir="."):
    """
    Creates a ≤30-second video:
      1. Background: video from assets/ (looped) or dark gradient fallback
      2. Chart overlay (centered, with fade-in)
      3. Narration audio
    Returns the output file path, or None on failure.
    """
    output_path = os.path.join(output_dir, f"final_video_{uuid.uuid4().hex[:8]}.mp4")
    logger.info(f"Video creation started → {output_path}")

    try:
        # ── 1. Load Audio (sets duration) ────────────────────────────
        if not os.path.exists(audio_path):
            logger.error(f"Audio file missing: {audio_path}")
            return None

        audio = AudioFileClip(audio_path)
        duration = min(audio.duration + 1.0, 30.0)   # cap at 30s
        if audio.duration > 30.0:
            audio = audio.subclipped(0, 30.0)
        logger.info(f"Audio loaded, duration capped to {duration:.1f}s")

        # ── 2. Background ────────────────────────────────────────────
        bg_clip = _load_background(duration)
        logger.info(f"Background ready: {bg_clip.size}")

        # ── 3. Chart overlay ─────────────────────────────────────────
        layers = [bg_clip]
        if chart_path and os.path.exists(chart_path):
            chart = (
                ImageClip(chart_path)
                .with_duration(duration)
                .resized(height=500)
                .with_position("center")
                .with_effects([vfx.CrossFadeIn(0.5)])
            )
            layers.append(chart)
            logger.info("Chart overlay added")
        else:
            logger.warning(f"Chart file not found: {chart_path}")

        # ── 4. Composite & attach audio ──────────────────────────────
        final = CompositeVideoClip(layers, size=(1280, 720))
        final = final.with_duration(duration)
        final = final.with_audio(audio)

        # ── 5. Render ────────────────────────────────────────────────
        logger.info("Rendering video (this may take 10-20 seconds)...")
        final.write_videofile(
            output_path,
            fps=24,
            codec='libx264',
            preset='ultrafast',
            audio_codec='aac',
            logger=None,          # suppress moviepy progress bar
            threads=2,
        )
        
        # Verify file was actually written
        if os.path.exists(output_path) and os.path.getsize(output_path) > 1000:
            logger.info(f"Video rendered OK: {output_path} ({os.path.getsize(output_path)} bytes)")
            return output_path
        else:
            logger.error(f"Video file is empty or too small: {output_path}")
            return None

    except Exception as e:
        logger.error(f"Video creation failed: {e}", exc_info=True)
        return None


def _load_background(duration: float):
    """Load a background video from assets, or fall back to a solid colour."""
    bg_path = os.path.join(ASSETS_DIR, "bg_corporate.mp4")

    if os.path.exists(bg_path) and os.path.getsize(bg_path) > 10_000:
        try:
            logger.info(f"Loading background video: {bg_path}")
            clip = VideoFileClip(bg_path)
            if clip.duration < duration:
                clip = clip.with_effects([vfx.Loop(duration=duration)])
            clip = clip.with_duration(duration).resized((1280, 720))
            return clip
        except Exception as e:
            logger.warning(f"Background video load failed: {e}")

    # Fallback: dark blue colour clip
    logger.info("Using fallback dark-blue background")
    return ColorClip(size=(1280, 720), color=(10, 15, 40), duration=duration)
