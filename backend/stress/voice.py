import librosa
import numpy as np

def analyze_voice_stress(audio_path: str) -> dict:
    # ⏱ Load only first 60 seconds for speed + consistency
    y, sr = librosa.load(audio_path, sr=22050, duration=60)
    duration = librosa.get_duration(y=y, sr=sr)

    if duration < 1:
        return {
            "stress_score": 0,
            "stress_level": "Low",
            "emotion": "Calm",
            "pitch_variation": "Low",
            "energy_variation": "Low",
            "analysis_summary": "Audio too short to analyze voice stress reliably."
        }

    # ===============================
    # 1️⃣ Pitch variation
    # ===============================
    pitches, magnitudes = librosa.piptrack(y=y, sr=sr)
    pitch_values = pitches[pitches > 0]

    pitch_std = np.std(pitch_values) if len(pitch_values) else 0
    pitch_norm = min(pitch_std / 90, 1.0)   # normalized

    # ===============================
    # 2️⃣ Energy variation
    # ===============================
    rms = librosa.feature.rms(y=y)[0]
    energy_std = np.std(rms)
    energy_norm = min(energy_std / 0.06, 1.0)

    # ===============================
    # 3️⃣ Silence ratio
    # ===============================
    non_silent = librosa.effects.split(y, top_db=28)
    voiced_duration = sum((end - start) for start, end in non_silent) / sr
    silence_ratio = max(0, 1 - (voiced_duration / duration))
    silence_norm = min(silence_ratio / 0.5, 1.0)

    # ===============================
    # 4️⃣ Speaking rate proxy
    # ===============================
    zero_cross_rate = np.mean(librosa.feature.zero_crossing_rate(y))
    rate_norm = min(zero_cross_rate / 0.18, 1.0)

    # ===============================
    # 🎯 Stress score (0–100)
    # ===============================
    stress_score = (
        0.30 * pitch_norm +
        0.30 * energy_norm +
        0.25 * silence_norm +
        0.15 * rate_norm
    ) * 100

    stress_score = int(round(stress_score))

    # ===============================
    # Stress level
    # ===============================
    if stress_score >= 70:
        stress_level = "High"
    elif stress_score >= 35:
        stress_level = "Medium"
    else:
        stress_level = "Low"

    # ===============================
    # Emotion detection
    # ===============================
    if pitch_norm < 0.3 and energy_norm < 0.3:
        emotion = "Calm"
    elif pitch_norm > 0.6 and energy_norm < 0.6:
        emotion = "Anxious"
    elif energy_norm > 0.6 and silence_norm > 0.35:
        emotion = "Tense"
    else:
        emotion = "Neutral"

    # ===============================
    # Human-readable labels
    # ===============================
    pitch_label = (
        "High" if pitch_norm > 0.6 else
        "Medium" if pitch_norm > 0.35 else
        "Low"
    )

    energy_label = (
        "High" if energy_norm > 0.6 else
        "Medium" if energy_norm > 0.35 else
        "Low"
    )

    summary = (
        f"The speaker sounds {emotion.lower()} with a {stress_level.lower()} stress level. "
        f"Pitch variation is {pitch_label.lower()}, energy variation is {energy_label.lower()}, "
        f"and speech flow is {'hesitant' if silence_norm > 0.4 else 'stable'}."
    )

    return {
        "stress_score": stress_score,
        "stress_level": stress_level,
        "emotion": emotion,
        "pitch_variation": pitch_label,
        "energy_variation": energy_label,
        "analysis_summary": summary
    }
