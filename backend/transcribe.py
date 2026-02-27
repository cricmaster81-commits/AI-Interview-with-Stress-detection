import whisper
import librosa
import numpy as np

model = whisper.load_model("base")

def transcribe_audio(audio_path: str) -> str:
    y, sr = librosa.load(audio_path, sr=16000, duration=30)
    y, _ = librosa.effects.trim(y, top_db=25)

    result = model.transcribe(
        y,
        language="en",
        temperature=0,
        condition_on_previous_text=False
    )

    text = result["text"].strip()

    if len(text.split()) < 3:
        return "Speech was detected, but transcription confidence is low."

    return text
