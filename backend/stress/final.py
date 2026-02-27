def aggregate_stress(text_result: dict, voice_result: dict) -> dict:
    text_score = text_result.get("stress_score", 0)
    voice_score = voice_result.get("stress_score", 0)

    final_score = int((0.5 * text_score) + (0.5 * voice_score))

    if final_score >= 60:
        level = "High"
    elif final_score >= 30:
        level = "Medium"
    else:
        level = "Low"

    feedback = []

    if level == "High":
        feedback.append("High stress detected during the interview.")
        feedback.append("Work on slowing down speech and structuring answers.")
    elif level == "Medium":
        feedback.append("Moderate stress detected.")
        feedback.append("Practice mock interviews to improve confidence.")
    else:
        feedback.append("Low stress detected.")
        feedback.append("You appeared calm and confident.")

    return {
        "final_stress_score": final_score,
        "final_stress_level": level,
        "feedback": feedback
    }
