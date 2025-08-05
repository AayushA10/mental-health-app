# 🧠 Mental Health Journal App

A full-stack journaling platform that helps users track mood, record voice-based entries, analyze tone, and reflect on mental well-being.

![banner](https://img.shields.io/badge/status-active-success) ![license](https://img.shields.io/badge/license-MIT-blue)  
![tech](https://img.shields.io/badge/built%20with-Python%20%7C%20Streamlit%20%7C%20SpeechRecognition-blueviolet)

---

## ✨ Features

- 📝 **Text + Voice Journal Entry**
  - Type or speak your mood directly.
  - All voice logs saved as `.wav` files for playback.

- 🔊 **Voice Tone Detection** *(Coming Soon)*
  - Emotion prediction from audio tone using energy and pitch.

- 🧠 **Sentiment & Spiral Detection**
  - Real-time mood labeling (positive, neutral, negative)
  - Warns if negative patterns persist.

- 📊 **Mood Quiz + Score Tracking**
  - Quick 5-question check-in with line chart visual.

- ☁️ **Word Cloud & Trend Analytics**
  - Visualize most-used words and overall mood trends over time.

- 🗣️ **Voice Playback**
  - “Play My Voice Log” button for audio-based reflection.

- 🔐 **Secure Login System**
  - Password-protected access using hashed `.env` credentials.

---

## 📸 Screenshots

> Add your screenshots here after deployment

---

## 🚀 Getting Started

### 🔧 Local Setup

1. **Clone the repo**

```bash
git clone https://github.com/AayushA10/mental-health-app.git
cd mental-health-app

Install dependencies
pip install -r requirements.txt

Set environment variables
APP_USERNAME=your_username
APP_PASSWORD=your_password

Run the app
streamlit run main.py

💾 Project Structure
mental-health-app/
├── main.py
├── data/
│   └── entries.json
├── audio_logs/
├── mood_analysis/
│   ├── sentiment.py
│   └── rules.py
├── utils/
│   └── recommender.py
└── .env

📦 Tech Stack
Python + Streamlit
SpeechRecognition for voice
Matplotlib + WordCloud + Pandas
nltk, dotenv, hashlib, base64


