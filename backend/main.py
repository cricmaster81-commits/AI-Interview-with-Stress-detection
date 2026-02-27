from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import shutil
import os

# ---------- OUR MODULES ----------
from transcribe import transcribe_audio
from stress.text import analyze_text_stress
from stress.voice import analyze_voice_stress
from stress.final import aggregate_stress

# ---------- AUTH MODULE ----------
from auth import router as auth_router

# ---------- APP ----------
app = FastAPI(title="AI Interviewer with Stress Detection")

# ---------- CORS ----------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- REGISTER AUTH ROUTES ----------
app.include_router(
    auth_router,
    prefix="/auth",
    tags=["Authentication"]
)

# ---------- UPLOAD DIRECTORY ----------
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ---------- ROOT ----------
@app.get("/")
def root():
    return {"message": "Backend is running successfully"}

# ---------- AUDIO UPLOAD ----------
@app.post("/upload-audio/")
async def upload_audio(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {
        "status": "success",
        "filename": file.filename,
        "path": file_path
    }

# ---------- TRANSCRIBE AUDIO ----------
@app.post("/transcribe-audio/")
async def transcribe_audio_api(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    text = transcribe_audio(file_path)

    return {
        "status": "success",
        "transcription": text
    }

# ---------- TEXT STRESS ANALYSIS ----------
@app.post("/analyze-text-stress/")
async def analyze_text_api(text: str):
    analysis = analyze_text_stress(text)

    return {
        "status": "success",
        "analysis": analysis
    }

# ---------- VOICE STRESS ANALYSIS ----------
@app.post("/analyze-voice-stress/")
async def analyze_voice_api(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    analysis = analyze_voice_stress(file_path)

    return {
        "status": "success",
        "analysis": analysis
    }

# ---------- FINAL INTERVIEW FEEDBACK ----------
@app.post("/final-interview-feedback/")
async def final_interview_feedback(
    text_result: dict,
    voice_result: dict
):
    final_result = aggregate_stress(text_result, voice_result)

    return {
        "status": "success",
        "final_analysis": final_result
    }
