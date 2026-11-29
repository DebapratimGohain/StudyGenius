import os
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from .config import FRONTEND_ORIGIN, MAX_UPLOAD_MB, GEMINI_MODEL, GEMINI_API_KEY
from .extract import extract_file
from . import ai

app=FastAPI(title="StudyGenius AI API",version="1.0.0")
app.add_middleware(CORSMiddleware,allow_origins=[FRONTEND_ORIGIN,"http://127.0.0.1:5173"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])

class TextBody(BaseModel):
    text: str = Field(min_length=20,max_length=120000)
class QuizBody(TextBody):
    count: int = Field(default=10,ge=3,le=20)
    difficulty: str = "Mixed"
class ChatBody(TextBody):
    question: str = Field(min_length=2,max_length=2000)

def run(fn,*args):
    try: return fn(*args)
    except Exception as e: raise HTTPException(status_code=502,detail=str(e))

@app.get("/api/health")
def health(): return {"status":"ok","model":GEMINI_MODEL,"ai_configured":bool(GEMINI_API_KEY)}

@app.post("/api/upload")
async def upload(file: UploadFile=File(...)):
    data=await file.read()
    if len(data)>MAX_UPLOAD_MB*1024*1024: raise HTTPException(413,detail=f"File exceeds {MAX_UPLOAD_MB} MB.")
    try: extracted=extract_file(file.filename or "",data)
    except ValueError as e: raise HTTPException(400,detail=str(e))
    if len(extracted.strip())<30: raise HTTPException(422,detail="Very little text extracted. This may be a scanned PDF; OCR is not included.")
    return {"filename":file.filename,"text":extracted[:120000],"characters":len(extracted)}

@app.post("/api/notes")
def make_notes(body:TextBody): return {"result":run(ai.notes,body.text)}
@app.post("/api/summary")
def make_summary(body:TextBody): return {"result":run(ai.summary,body.text)}
@app.post("/api/quiz")
def make_quiz(body:QuizBody): return run(ai.quiz,body.text,body.count,body.difficulty)
@app.post("/api/flashcards")
def make_flashcards(body:TextBody): return run(ai.flashcards,body.text)
@app.post("/api/chat")
def ask_ai(body:ChatBody): return {"result":run(ai.chat,body.text,body.question)}
