# utils/recommender.py

def get_recommendation(sentiment):
    if sentiment == "positive":
        return "Keep going! Reflect on what made today good. 😊"
    elif sentiment == "neutral":
        return "Take a small break, do something nice for yourself. 🌿"
    elif sentiment == "negative":
        return "Try a breathing exercise or write out your thoughts. 💙"
    else:
        return "Be kind to yourself. Every feeling is valid. 🌈"
