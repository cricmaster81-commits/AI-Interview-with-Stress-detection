import re

# Common filler words that appear in real speech
FILLER_WORDS = [
    "uh", "um", "umm", "ah", "er",
    "like", "you know", "actually", "basically",
    "so", "well", "okay", "right", "hmm"
]

# Mild uncertainty / hesitation (soft signals)
UNCERTAINTY_PHRASES = [
    "i think", "i believe", "maybe", "probably",
    "approximately", "around", "kind of", "sort of",
    "as far as i know", "in my opinion",
    "to some extent", "possibly"
]

# Strong confidence loss (hard signals)
NEGATIVE_CONFIDENCE = [
    "i don't know", "i am not sure", "not sure",
    "i am unsure", "i have no idea",
    "i cannot recall", "i don't remember",
    "i guess"
]

def analyze_text_stress(text: str) -> dict:
    text = text.lower().strip()
    words = text.split()
    word_count = len(words)

    # Guard: very short transcription
    if word_count < 5:
        return {
            "stress_score": 0,
            "stress_level": "Low",
            "reasons": ["Text too short for reliable analysis"]
        }

    # Counts
    filler_count = sum(text.count(w) for w in FILLER_WORDS)
    uncertainty_count = sum(text.count(p) for p in UNCERTAINTY_PHRASES)
    negative_conf_count = sum(text.count(p) for p in NEGATIVE_CONFIDENCE)

    repetition_count = len(re.findall(r"\b(\w+)\s+\1\b", text))

    stress_score = 0
    reasons = []

    # Filler words (light stress)
    if filler_count >= 2:
        score = min(filler_count * 6, 20)
        stress_score += score
        reasons.append("Frequent filler words detected")

    # Uncertainty phrases (medium stress)
    if uncertainty_count >= 1:
        score = min(uncertainty_count * 10, 30)
        stress_score += score
        reasons.append("Uncertainty in language")

    # Strong confidence loss (heavy stress)
    if negative_conf_count >= 1:
        score = min(negative_conf_count * 18, 40)
        stress_score += score
        reasons.append("Low confidence statements detected")

    # Repetition (nervous speech)
    if repetition_count >= 1:
        stress_score += 15
        reasons.append("Word repetition detected")

    # Very short answer penalty
    if word_count < 25:
        stress_score += 10
        reasons.append("Short or incomplete response")

    # Clamp score
    stress_score = min(stress_score, 100)

    # Stress level mapping
    if stress_score >= 65:
        stress_level = "High"
    elif stress_score >= 30:
        stress_level = "Medium"
    else:
        stress_level = "Low"

    return {
        "stress_score": stress_score,
        "stress_level": stress_level,
        "reasons": reasons
    }
