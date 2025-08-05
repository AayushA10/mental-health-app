# mood_analysis/rules.py

NEGATIVE_KEYWORDS = [
    "worthless", "hopeless", "fail", "alone", "anxious", "tired", "scared", 
    "useless", "suicidal", "depressed", "angry", "cry", "pain", "sad", "lost"
]

def detect_spiral(text):
    text = text.lower()
    matches = [word for word in NEGATIVE_KEYWORDS if word in text]
    return len(matches) >= 2  # You can tweak this threshold
