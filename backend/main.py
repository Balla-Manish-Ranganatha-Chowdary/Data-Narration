"""
CSV Analysis Engine - FastAPI Backend
Orchestrates: CSV analysis → narration → video assembly
"""
import os
import uuid
import glob
import shutil
import logging
from typing import Annotated, Optional

from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

# ── Bootstrap ────────────────────────────────────────────────────────
# Explicit .env path relative to this file's parent (project root)
_env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
load_dotenv(_env_path)
logger_boot = logging.getLogger("boot")
logger_boot.info(f"Loaded .env from: {_env_path}")
logger_boot.info(f"GOOGLE_API_KEY present: {os.environ.get('GOOGLE_API_KEY')}")
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)
logger = logging.getLogger("backend")

from .analysis_engine import analyze_and_plot
from .narration_engine import generate_narration
from .video_engine import create_video

# ── App setup ────────────────────────────────────────────────────────
app = FastAPI(title="CSV Analysis Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

TEMP_DIR = "temp"
os.makedirs(TEMP_DIR, exist_ok=True)


# ── Routes ───────────────────────────────────────────────────────────
@app.get("/")
def health():
    return {"status": "ok"}


@app.delete("/cleanup")
def cleanup_files():
    """Delete generated files in temp/. Never touches assets/."""
    try:
        if os.path.exists(TEMP_DIR):
            shutil.rmtree(TEMP_DIR)
        os.makedirs(TEMP_DIR, exist_ok=True)
        for csv_file in glob.glob("*.csv"):
            try:
                os.remove(csv_file)
            except OSError:
                pass
        return {"status": "cleaned"}
    except Exception as e:
        return {"error": str(e)}


@app.post("/upload")
async def upload_file(
    file: Annotated[UploadFile, File()],
    target_column: Annotated[str, Form()],
    language: Annotated[Optional[str], Form()] = "English",
):
    logger.info("=" * 60)
    logger.info(f"UPLOAD: file={file.filename}, target={target_column}, lang={language}")

    try:
        # ── File-size check (2 MB) ───────────────────────────────────
        contents = await file.read()
        if len(contents) > 2 * 1024 * 1024:
            return {"error": f"File too large ({len(contents)/(1024*1024):.1f} MB). Max 2 MB."}
        await file.seek(0)

        # ── Step 1: Analyse ──────────────────────────────────────────
        logger.info("Step 1 – Analysing CSV...")
        top_feats, img_bytes = analyze_and_plot(file.file, target_column)
        if not top_feats:
            return {"error": "Analysis failed. Check CSV format / column name."}
        logger.info(f"Features: {top_feats}")

        chart_path = os.path.join(TEMP_DIR, f"chart_{uuid.uuid4().hex[:8]}.png")
        with open(chart_path, "wb") as f:
            f.write(img_bytes.getbuffer())

        # ── Step 2: Narration ────────────────────────────────────────
        logger.info("Step 2 – Generating narration...")
        audio_path, script_text = generate_narration(
            top_feats, target_column, language, output_dir=TEMP_DIR
        )
        logger.info(f"Narration → audio={audio_path}, script_len={len(script_text) if script_text else 0}")

        # ── Step 3: Video ────────────────────────────────────────────
        video_path = None
        warning = None
        if audio_path and os.path.exists(audio_path):
            audio_size = os.path.getsize(audio_path)
            logger.info(f"Step 3 – Assembling video (audio={audio_size} bytes)...")
            video_path = create_video(chart_path, audio_path, output_dir=TEMP_DIR)
            if not video_path:
                warning = "Video rendering failed."
        else:
            warning = f"Audio generation failed (audio_path={audio_path}). Script was: {script_text[:100] if script_text else 'None'}"
            logger.error(warning)

        # ── Build response ───────────────────────────────────────────
        result = {
            "analysis": top_feats,
            "script_text": script_text,
            "audio_filename": os.path.basename(audio_path) if audio_path else None,
            "video_filename": os.path.basename(video_path) if video_path else None,
            "warning": warning,
        }
        logger.info(f"RESULT: {result}")
        return result

    except Exception as e:
        logger.error(f"Upload failed: {e}", exc_info=True)
        return {"error": f"Server error: {e}"}


# ── Static file serving (AFTER routes) ───────────────────────────────
app.mount("/temp", StaticFiles(directory=TEMP_DIR), name="temp")
