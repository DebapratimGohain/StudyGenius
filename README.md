# StudyGenius AI

A React + FastAPI learning app combining AI notes, lecture summaries, MCQ generation, practice quizzes, flashcards, and a source-grounded study assistant. **AI is powered by Google Gemini through Google AI Studio.**

## Requirements
- Python 3.10+
- Node.js 18+
- Google AI Studio API key

## 1. Create your Gemini API key
1. Open [Google AI Studio](https://aistudio.google.com/app/apikey).
2. Sign in and create an API key.
3. Keep the key private. Never put it in React/frontend code or commit it to GitHub.

## 2. Backend setup (Windows)
```powershell
cd backend
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
copy .env.example .env
```
Edit `backend/.env` and set `GEMINI_API_KEY` to your Google AI Studio key. The default model is `gemini-3.8-flash`; change `GEMINI_MODEL` if your AI Studio account/model availability requires another supported Gemini model.

Start backend:
```powershell
uvicorn app.main:app --reload
```
API docs: http://127.0.0.1:8000/docs

## 3. Frontend setup (new terminal)
```powershell
cd frontend
npm install
npm run dev
```
Open http://localhost:5173.

Upload a PDF, DOCX, or TXT, or paste text. Then choose a tool. For a strong demo: upload a short course PDF -> notes -> summary -> 10-question quiz -> submit -> ask a question.

## Features
- AI Notes Generator
- Lecture Summarizer
- MCQ Generator
- Practice Quiz with scoring and explanations
- Revision Flashcards
- Study Assistant chat grounded in uploaded material

## Notes
- Gemini API usage is subject to Google AI Studio model availability, rate limits, and current pricing/free-tier terms. Check the AI Studio usage dashboard.
- Scanned PDFs need OCR; this starter handles text-based PDFs.
- Long documents are chunked and a bounded selection is sent to Gemini.
- AI can make mistakes; verify important information against the source.
- Source hints are based on extracted page markers and are not guaranteed formal citations.
- This is a hackathon starter, not a production system. It has no authentication or per-user document isolation.
