# mental-health-app/main.py

import streamlit as st
from mood_analysis.sentiment import analyze_sentiment
from mood_analysis.rules import detect_spiral
from utils.recommender import get_recommendation
import json
import os
from datetime import datetime
import pandas as pd
import matplotlib.pyplot as plt
from wordcloud import WordCloud, STOPWORDS
import nltk
from nltk.corpus import stopwords
from dotenv import load_dotenv
import hashlib
import speech_recognition as sr

# Page config
st.set_page_config(page_title="Mental Health Journal", layout="centered")

# Setup
nltk.download("stopwords")
load_dotenv()

# --- Login Config ---
USERNAME = os.getenv("APP_USERNAME")
PASSWORD = os.getenv("APP_PASSWORD")

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def login():
    st.sidebar.title("🔐 Login")
    input_user = st.sidebar.text_input("Username")
    input_pass = st.sidebar.text_input("Password", type="password")
    if st.sidebar.button("Login"):
        if input_user == USERNAME and hash_password(input_pass) == hash_password(PASSWORD):
            st.session_state.logged_in = True
            st.sidebar.success("✅ Logged in")
        else:
            st.sidebar.error("Invalid credentials")

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

login()
if not st.session_state.logged_in:
    st.warning("Please log in using the sidebar to access your journal.")
    st.stop()

# --- Constants ---
DATA_FILE = "data/entries.json"
AUDIO_DIR = "audio_logs"
MOOD_SCORES = {"positive": 1, "neutral": 0, "negative": -1}
EMOTION_TAGS = [
    "Happy", "Anxious", "Stressed", "Hopeful", 
    "Tired", "Angry", "Lonely", "Grateful", "Sad", "Excited"
]

# --- Ensure Audio Folder ---
def ensure_audio_folder():
    if not os.path.exists(AUDIO_DIR):
        os.makedirs(AUDIO_DIR)

# --- Load & Save ---
def load_entries():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_entry(entry):
    entries = load_entries()
    entries.append(entry)
    with open(DATA_FILE, "w") as f:
        json.dump(entries, f, indent=2)

# --- Voice Transcription ---
def transcribe_voice():
    recognizer = sr.Recognizer()
    mic = sr.Microphone()
    ensure_audio_folder()

    with mic as source:
        st.info("🎙 Listening... Please speak your journal entry.")
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source)

    # Save to audio_logs/audio_YYYYMMDD_HHMMSS.wav
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    audio_path = os.path.join(AUDIO_DIR, f"audio_{timestamp}.wav")
    with open(audio_path, "wb") as f:
        f.write(audio.get_wav_data())
    st.success(f"🎧 Voice saved: {audio_path}")

    try:
        st.info("⏳ Transcribing...")
        text = recognizer.recognize_google(audio)
        st.success("✅ Transcription complete!")
        return text
    except sr.UnknownValueError:
        st.error("😕 Couldn't understand audio.")
    except sr.RequestError:
        st.error("❌ Could not connect to recognition service.")
    return ""

# --- Title ---
st.title("🧠 Your Personal Mental Health Journal")

# --- Mood Input ---
if "user_input" not in st.session_state:
    st.session_state.user_input = ""

user_input = st.text_area("How are you feeling today?", value=st.session_state.user_input, height=150)

if st.button("🎤 Use Voice Instead"):
    voice_text = transcribe_voice()
    if voice_text:
        st.session_state.user_input = voice_text
        st.experimental_rerun()

selected_emotions = st.multiselect("What emotions are you feeling right now?", EMOTION_TAGS)

if st.button("Analyze My Mood"):
    if user_input.strip() == "":
        st.warning("Please enter something.")
    else:
        sentiment = analyze_sentiment(user_input)
        spiral_flag = detect_spiral(user_input)
        recommendation = get_recommendation(sentiment)

        entry = {
            "text": user_input,
            "sentiment": sentiment,
            "tags": selected_emotions,
            "timestamp": datetime.now().isoformat()
        }
        save_entry(entry)

        st.subheader("📝 Analysis")
        st.write(f"**Mood:** {sentiment.capitalize()}")

        if spiral_flag:
            st.error("⚠️ You seem to be struggling recently.")
            with st.expander("🧘‍♂️ Try Breathing Exercise"):
                st.markdown("Breathe in... hold... breathe out... repeat 🌬️")
                st.image("https://media.giphy.com/media/26ufdipQqU2lhNA4g/giphy.gif", width=300)
        else:
            st.success("✅ Entry saved.")

        st.markdown("### 💡 Recommendation")
        st.info(recommendation)

# --- Mood History ---
st.markdown("## 📊 Your Mood History")
entries = load_entries()
if entries:
    for e in reversed(entries[-7:]):
        date = e['timestamp'].split('T')[0]
        tags = ", ".join(e.get("tags", []))
        st.write(f"**{date}** → {e['sentiment'].capitalize()} — *{e['text'][:50]}...*")
        if tags:
            st.caption(f"🏷 Tags: {tags}")
else:
    st.info("No entries yet.")

# --- Mood Trend ---
st.markdown("## 📈 Mood Trend")
def plot_mood_trend(entries):
    df = pd.DataFrame(entries)
    df["date"] = pd.to_datetime(df["timestamp"]).dt.date
    df["score"] = df["sentiment"].map(MOOD_SCORES)
    trend = df.dropna().groupby("date")["score"].mean()
    fig, ax = plt.subplots()
    ax.plot(trend.index, trend.values, marker="o", color="purple")
    ax.set_title("Mood Trend Over Time")
    ax.set_ylabel("Mood Score (-1 = Negative, 0 = Neutral, 1 = Positive)")
    ax.set_xlabel("Date")
    ax.grid(True)
    st.pyplot(fig)
plot_mood_trend(entries)

# --- Download CSV ---
st.markdown("## ⬇️ Download Your Mood Log")
if entries:
    df = pd.DataFrame(entries)
    df["date"] = pd.to_datetime(df["timestamp"]).dt.strftime("%Y-%m-%d %H:%M")
    if "tags" not in df.columns:
        df["tags"] = ""
    df = df[["date", "sentiment", "tags", "text"]]
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("Download as CSV", csv, "mood_journal.csv", "text/csv")
else:
    st.info("Nothing to download yet.")

# --- Word Cloud ---
st.markdown("## ☁️ Word Cloud of Your Journal")
def generate_wordcloud(entries):
    text = " ".join([e["text"] for e in entries]).lower()
    if not text.strip():
        st.info("No entries to analyze.")
        return
    stop_words = set(stopwords.words("english")).union(STOPWORDS)
    wc = WordCloud(width=800, height=400, background_color="white",
                   stopwords=stop_words, colormap='viridis').generate(text)
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.imshow(wc, interpolation="bilinear")
    ax.axis("off")
    st.pyplot(fig)
generate_wordcloud(entries)

# --- Mood Quiz ---
st.markdown("## 🧠 Quick Mood Quiz")
with st.expander("📝 Take a 5-question mood check"):
    questions = [
        {"q": "How did you sleep last night?", "options": ["Great", "Okay", "Poor"], "scores": [1, 0, -1]},
        {"q": "How's your energy today?", "options": ["High", "Moderate", "Low"], "scores": [1, 0, -1]},
        {"q": "How's your motivation?", "options": ["Very motivated", "Somewhat motivated", "Not motivated"], "scores": [1, 0, -1]},
        {"q": "Have you felt anxious or overwhelmed today?", "options": ["Not at all", "A little", "Yes, a lot"], "scores": [1, 0, -1]},
        {"q": "How would you rate your mood right now?", "options": ["Good", "Meh", "Bad"], "scores": [1, 0, -1]}
    ]
    total_score = 0
    for i, q in enumerate(questions):
        st.markdown(f"**{i+1}. {q['q']}**")
        response = st.radio("Select an option:", q["options"], key=f"quiz_q{i}", label_visibility="collapsed")
        score = q["scores"][q["options"].index(response)]
        total_score += score
    if st.button("Submit Quiz"):
        st.subheader("🎯 Your Mood Check Result:")
        if total_score >= 3:
            st.success("😊 You're doing great! Keep it up.")
        elif total_score >= 0:
            st.info("😐 You're hanging in there. Try a break or something fun.")
        else:
            st.error("😟 You're probably feeling low.")
        st.caption(f"**Score:** {total_score} out of 5")
        save_entry({
            "text": "[Mood Quiz]",
            "sentiment": "quiz",
            "tags": [],
            "quiz_score": total_score,
            "timestamp": datetime.now().isoformat()
        })
        if st.button("🔁 Retake Quiz"):
            for i in range(len(questions)):
                st.session_state.pop(f"quiz_q{i}", None)
            st.experimental_rerun()

# --- Quiz Trend ---
st.markdown("## 📉 Quiz Score Trend Over Time")
def plot_quiz_scores(entries):
    quiz_entries = [e for e in entries if e.get("sentiment") == "quiz" and "quiz_score" in e]
    if not quiz_entries:
        st.info("No quiz data to show.")
        return
    df = pd.DataFrame(quiz_entries)
    df["date"] = pd.to_datetime(df["timestamp"]).dt.date
    df = df[["date", "quiz_score"]].groupby("date").mean()
    fig, ax = plt.subplots()
    ax.plot(df.index, df["quiz_score"], marker="o", linestyle="--", color="teal")
    ax.set_title("Mood Quiz Score Trend")
    ax.set_ylabel("Score (out of 5)")
    ax.set_xlabel("Date")
    ax.grid(True)
    st.pyplot(fig)
plot_quiz_scores(entries)
