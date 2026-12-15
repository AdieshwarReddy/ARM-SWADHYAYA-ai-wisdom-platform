# ADHI TATTVA — User Manual

## 1. Running ADHI TATTVA Locally (₹0 Cost)

### Web Application (Streamlit — 10 Screens)
```powershell
cd adhi-tattva
python run_app.py
```
Open `http://localhost:8501` in your browser.

### Independent REST API (FastAPI)
```powershell
cd adhi-tattva
python run_api.py --host 127.0.0.1 --port 8000
```
Open `http://127.0.0.1:8000/docs` for interactive Swagger API docs.

---

## 2. Features & Screens Overview

1. **Language, Theme & Accessibility (Sidebar):** Switch anytime between **English**, **తెలుగు (Telugu)**, and **हिन्दी (Hindi)**, toggle **Warm Ivory (Light)** / **Deep Navy (Dark)**, and enable **Large Text** for comfortable reading.
2. **Home & Ask Tattva:** Describe a real-life situation (or click a suggested situation), filter by collection (*All*, *Bhagavad Gita*, *Valmiki Ramayana*, *Mahabharata*, *Pancha Mahakavyas*), choose a response mode (*Detailed*, *Concise*, *Story & Shloka Only*, *Research*), ask follow-up questions, listen via browser Web Speech audio, or download a `.md` summary.
3. **Daily Shloka & Story:** View today's deterministic verified verse and story and download a shareable card (`.txt`) without private query data.
4. **Scripture Libraries & Catalogs:** Browse verified verses across all 4 collections and inspect the structural maps for 18 Gita chapters (700 verses), 7 Ramayana Kandas, 18 Mahabharata Parvas, and 5 Pancha Mahakavyas.
5. **Story & Character Explorers:** Search authentic stories by life theme or character, and view verified character decisions and consequences.
6. **Spiritual Journal & Learning Center:** Record private reflections across 6 categories (*Gratitude*, *Daily Responsibilities*, *Emotional Reflection*, *Nishkama Karma*, *Attachments*, *Next Intentions*), study beginner/philosophical flashcards, and take self-check quizzes.
7. **Voice, Handwriting & Docs:** Upload `.txt`, `.docx`, `.pdf`, or handwritten photos (`PNG`/`JPG`), or record short voice clips (`<= 60s`). Extracted text always appears in an editable box for your review before submitting.
8. **Saved Wisdom & Privacy:** Ephemeral mode is active by default (zero disk writes). Opt in to local SQLite persistence only if desired; export JSON or permanently delete all session data anytime.

