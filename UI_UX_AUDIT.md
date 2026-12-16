# ADHI TATTVA — UI/UX Audit Report

**Audit Date:** 2026-12-15  
**Scope:** Streamlit web UI (`streamlit_app/app.py`, `.streamlit/config.toml`) and zero-build decoupled PWA (`frontend/index.html`, `styles.css`, `app.js`, `sw.js`, `manifest.webmanifest`) inspected against Section 7 & Section 8 requirements.

---

## 1. Frontend Architecture Overview

ADHI TATTVA has **two separate user interfaces**:
1. **Primary Web UI — Streamlit App (`streamlit_app/app.py`, 1,304 lines):** Runs at `http://127.0.0.1:8501`, implements 10 sidebar-selected screens, directly calls Python `StoryGuidanceEngine` and `PrivacySessionStore`.
2. **Secondary Decoupled Frontend — Zero-Build PWA (`frontend/*`, 5 files):** Served at `http://127.0.0.1:8000/pwa/` from FastAPI, implements 4 views calling REST endpoints.

---

## 2. Screen-by-Screen Inventory (Section 7)

### A. Streamlit Application (`streamlit_app/app.py`, `main()` L1236–1300)

| Requested Screen (Sec. 7) | Exists? | Source Location | Functionality & Working Controls | Missing / Broken Controls & Gaps |
| --- | --- | --- | --- | --- |
| **Home / Ask AI / Tell Your Problem** | **Merged (1 screen: `"ask"`)** | `_render_ask_page` (`L658–780`), `_render_guidance_response` (`L477–655`) | Daily wisdom expander; 4 quick-pick situation buttons (`L669–674`); Work Filter & Response Mode dropdowns; prompt textarea; `Submit`, `Regenerate`, `Clear Conversation`; Audio TTS player (`audio_tts.py`); Save Story, Save Primary Verse, Download `.md`, Share Markdown expander (`st.code`) | **Feedback gap:** `Helpful & Accurate` and `Submit Correction Report` (`L617–649`) store only in volatile `st.session_state["quality_feedback"]`—never written to SQLite, exported, or sent anywhere. No separate Home vs Ask vs Tell Your Problem screens; no voice/image upload directly on Ask page (moved to Multimodal tab). |
| **Daily Shloka / Daily Story** | **Merged (1 screen: `"daily"`)** | `_render_daily_page` (`L898–915`) | Deterministic daily shloka (`_render_verse_card`), linked story summary & reflection question, `Download Shareable Wisdom Card (.txt)` button | No dedicated Daily audio player on the Daily screen itself (audio is on Ask response only). |
| **Scripture Library (Gita / Ramayana / Mahabharata / Mahakavyas)** | **Merged (1 screen: `"library"`)** | `_render_library_page` (`L782–822`) | Collection filter selectbox, verse expanders, expandable structural JSON metadata viewer (18 chapters, 7 Kandas, 18 Parvas, 5 Mahakavyas, future collections) | Shows only 51 curated verses; structural catalogs show raw JSON via `st.json()`. |
| **Story Explorer & Knowledge Graph** | **Exists (`"stories"`)** | `_render_story_explorer_page` (`L825–895`) | Tab 1: filter stories by theme (`23`) or character (`12`). Tab 2: Knowledge Graph (`141` nodes, `665` edges) node-type & node selector + custom radial SVG (`height=440`) + edge list | SVG layout uses `components.html` fixed iframe height; not a zoomable/draggable canvas. |
| **Character Explorer** | **Exists (`"characters"`)** | `_render_characters_page` (`L918–938`) | Character selector (`12` required characters + extras), work tags, theme badges, conflict/decisions/consequences expanders, cited verses | Works cleanly on curated stories. |
| **Personal Journal** | **Exists (`"journal"`)** | `_render_journal_page` (`L941–968`) | Consent banner, 6-category selector (`gratitude`, `daily_responsibilities`, etc.), text area, `Save Reflection` button, reverse-chronological history | Stored in RAM unless explicit opt-in consent given on Saved/Privacy page; no individual edit/delete per reflection. |
| **Learning & Quizzes** | **Exists (`"learning"`)** | `_render_learning_page` (`L971–1004`) | Study track (`all`, `beginner`, `philosophical`), up to 6 flashcards, EN/TE/HI verified quiz radio buttons, `Check Quiz Answers` primary button saving scores to session | Hard-capped at `cards[:6]` preview; no pagination across all 51 cards. |
| **Voice Assistant + Handwriting OCR + Document Upload** | **Merged (`"multimodal"`)** | `_render_multimodal_page` (`L1007–1099`) | 3 tabs: Voice (`st.audio_input`), OCR (`png`/`jpg`/`jpeg` + Original vs Otsu preprocessed side-by-side), Documents (`.txt`/`.pdf`/`.docx`). Editable `multimodal_draft` confirmation box + `Submit Confirmed Question` | ASR (`faster-whisper`) & OCR (`tesseract`/`cv2`/`TrOCR`) unavailable in host environment (`status="engine_unavailable"`). PDF compressed streams fail without `pypdf`/`fitz`. `Submit` hardcodes `mode="detailed"`. |
| **Saved Wisdom + Privacy Controls** | **Merged (`"saved"`)** | `_render_saved_privacy_page` (`L1102–1173`) | Storage status banner, consent checkbox (`L1113–1120`), truncated session ID, saved stories/verses list, Export Session JSON button, Offline Verified Corpus download button, Clear & Permanently Delete button | Saved stories/verses list has **no individual unbookmark/remove button** (only full session delete). |
| **About & Sources** | **Exists (`"about"`)** | `_render_about_page` (`L1176–1191`) | Corpus validity summary, generation mode, ₹0 cost label, `sources.json` display | Basic metadata view; license matrix is text-dense. |
| **Dedicated Research Mode Screen** | **Partial (Mode only)** | Inside `"ask"` (`L695`) | `"research"` response mode auto-expands Explainability panel | Not a standalone research workspace page. |
| **Admin Dashboard / Settings Screen** | **Missing (Admin)** / **Sidebar Settings** | Sidebar (`L1216–1234`) | Language, Light/Dark radio, Large Text checkbox in sidebar | No Admin/Moderation/Feedback review screen exists. |

---

### B. Zero-Build Decoupled PWA (`frontend/*`)

| Component | Exists? | Actual Status | Verified Bugs / Gaps |
| --- | --- | --- | --- |
| **`Ask Tattva` (`#view-ask`)** | Yes | **BROKEN AGAINST LIVE API** (`app.js:117–143`) | **Bug 1:** `app.js` reads `data.is_crisis_response`, `data.understanding`, `data.story.title`, `data.verses`—none exist in `GuidanceResponse` (`status`, `crisis_detected`, `generated_synthesis`, `primary_story.story.{title[lang],summary[lang]}`, `supporting_verses`), causing broken rendering and missed crisis banners! **Bug 2:** `index.html:72` sends `value="classical_mahakavya"`, whereas backend checks `"Pancha Mahakavyas"`. |
| **`Daily Wisdom` (`#view-daily`)** | Yes | Working (`GET /v1/daily`) | Renders Sanskrit + verse card cleanly. |
| **`Scripture Library` (`#view-library`)** | Yes | Partially working | Calls `GET /v1/verses?limit=25` only (no pagination/work filter on the Library tab). |
| **`Knowledge Graph` (`#view-graph`)** | Yes | Text list only | Calls `GET /v1/graph?limit=40` and renders 15 text edge pills—no visual graph SVG. |
| **Localization (`applyLanguage`)** | Partial | Incomplete | Only translates 5 DOM headings (`brandSubtitle`, `askHeading`, `dailyHeading`, `libraryHeading`, `graphHeading`); buttons, chips, selects, and footer stay English. |
| **Manifest & Service Worker** | Partial | Minimal shell | `manifest.webmanifest` has `"icons": []` (not installable as Chrome PWA); `sw.js` does not clean old caches on `activate`. |

---

## 3. Visual Design, Color Palette & Accessibility Audit

- **Actual Color Palette vs Section 8 Expected Spec:**
  - *Section 8 Intended Hexes:* Deep Navy `#101A29`, Warm Ivory `#FAF5E9`, Gold `#C6A064`, Saffron `#D68B42`, Sage `#426B58`.
  - *Implemented Palette (`streamlit_app/app.py` L98–141 & `frontend/styles.css` L1–30):* None of those 5 hexes are used verbatim; instead the app uses a closely related psychological palette tuned at commits `02f06b6` and `564dc4b`:
    - **Light Mode:** Background `#FAF6EE`, Sidebar/Shloka `#F4EFE4`, Cards/Inputs `#FFFFFF`, Text `#142B4D`, Trust Blue `#1D4B8F`, Gold `#C28F2C`, Saffron CTA `#C8611A` -> `#DF7A28`, Peaceful Sage `#21684B` on `#ECF7F1`, Wise Indigo `#55428A`.
    - **Dark Mode:** Background `#0B172A`, Sidebar `#0F1F38`, Cards `#132642`, Shloka `#183052`, Text `#F5F0E6`, Trust Blue `#4D88D6`, Gold `#E0B450`, Saffron `#E8833A`, Sage `#56C296`.
- **Historical & Fixed Visual Regressions (Observed via User Screenshots):**
  - User Screenshot 1 (`media_1797345931697_db0efa6d.png`) exposed OS dark-theme bleeding into Streamlit secondary buttons (pure charcoal/black `#0E1117`), dark textarea/select boxes, invisible white widget labels, invisible white disabled `Regenerate`, and Streamlit default `#FF4B4B` red CTA. Fixed in commit `02f06b6`.
  - User Screenshot 2 (`media_1797346551737_35c09b42.png`) exposed pure-black background in Streamlit's `⋮` main menu portal popover (`[data-testid="stMainMenuPopover"]`). Fixed in commit `564dc4b` and tested via `test_warm_ivory_light_mode_enforces_psychological_palette_and_contrast`.
- **Typography & Layout:** `'Segoe UI', 'Noto Sans', 'Noto Sans Telugu', 'Noto Sans Devanagari', sans-serif`; `16px` (`19px` Large Text mode); buttons `min-height: 44px`; `overflow-x: hidden`; `overflow-wrap: anywhere`. No dedicated icon library (uses Unicode text/symbols); no animation framework.
- **Responsive Viewport Verification (`320px`, `360px`, `390px`, `768px`, `1024px`, `1440px`):**
  - **Streamlit:** `AppTest` passed headless across all 10 screens, **zero `@media` breakpoints exist in `streamlit_app/app.py`**, and live Chrome DevTools screenshots across `320px–1440px` were **NOT CAPTURED / BLOCKED** because Chrome remote debugging (`DevToolsActivePort`) was unavailable in this session.
  - **PWA (`frontend/styles.css`):** Includes `overflow-x: hidden`, `flex-wrap: wrap`, and 1 breakpoint (`@media (max-width: 480px)`); pixel layouts across `320px–1440px` were **NOT VISUALLY MEASURED** in a live Chromium viewport.

---

## 4. Section 8 Gap Summary (Current UI vs Intended Design)

1. **PWA `/v1/guidance` contract mismatch (`app.js`)**: Primary Ask workflow on the decoupled frontend cannot render backend stories/verses until updated to `GuidanceResponse` fields.
2. **Streamlit screen consolidation**: 20 intended screens are condensed into 10 functional screens (e.g., Home/Ask/Tell Your Problem merged; Voice/OCR/Docs merged; Daily Shloka/Story merged; Research Mode as dropdown mode; no Admin dashboard).
3. **Home page immediate multimodal inputs**: Voice & handwritten image upload live on a separate tab (`multimodal`), not inline inside the main Ask input card (by comparison, Streamlit's Home/Ask tab only has text + chips + dropdowns).
4. **Feedback persistence & unbookmarking**: Ask response feedback is lost on refresh (`session_state` only), and Saved Wisdom lacks per-item remove controls.
5. **Visual hex variance & uncaptured breakpoints**: Palette uses `#142B4D / #FAF6EE / #C28F2C / #C8611A / #21684B` rather than verbatim `#101A29 / #FAF5E9 / #C6A064 / #D68B42 / #426B58`, and live mobile viewport screenshots remain to be captured by the project owner.

