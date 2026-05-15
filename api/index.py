from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core_engine

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/health")
async def health():
    return {"status": "ok", "engine": "running"}

@app.post("/api/analyze/ats")
async def analyze_ats(
    file: UploadFile = File(...)
):
    try:
        text = core_engine.extract_text_from_pdf(file.file)
        if not text:
            return {"error": "Could not read PDF content.", "status": "failed"}

        insights = core_engine.get_gemini_insights(text)
        
        return {
            "gemini_insights": insights,
            "status": "success"
        }
    except Exception as e:
        print(f"API Error: {e}")
        return {"error": str(e), "status": "failed"}

@app.get("/api/market/demand")
async def demand():
    return core_engine.get_market_demand()

@app.post("/api/inquiry")
async def inquiry(name: str = Form(...), email: str = Form(...), focus: str = Form(...), message: str = Form(...)):
    try:
        with open("inquiries.log", "a") as f:
            f.write(f"[{name}] {email} - {focus}: {message}\n")
        return {"status": "success"}
    except:
        return {"status": "error"}

app.mount("/", StaticFiles(directory="public", html=True), name="static")
